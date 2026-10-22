# Phase 0 상세 설계 — 개발 환경과 API 확인 실험

작성: fable-planner. 구현: Opus 5.5(high). 기준 문서: `docs/PLAN.md`.
Phase 0의 산출물은 (1) 개발 환경 파일, (2) ClaudeBridge Remote Script 뼈대와 probe, (3) `scripts/install.sh`다. 이 문서는 설계만 담는다. 코드는 Opus가 쓴다.

용어: Remote Script = `remote_script/ClaudeBridge/`에 있는 Live 쪽 Python 코드. 호스트 = macOS 쪽 `uv`로 도는 스크립트. tick = Live가 `update_display`를 부르는 주기(약 100ms). job = 메인 스레드에서 실행할 요청 하나.

## 1. 개발 환경 파일

- `.claude/settings.json`: `{"model": "claude-opus-5-5", "effortLevel": "high", "permissions": {"ask": []}}`. `ask`는 빈 배열로 두고 Phase 1에서 파괴적 MCP 도구 이름을 채운다. JSON이라 주석을 넣을 수 없으므로 이 사실은 `CLAUDE.md`에 적는다.
- `.claude/agents/fable-planner.md`: frontmatter `name: fable-planner`, `description`, `model: fable`, `effort: high`, `tools: Read, Glob, Grep, Bash, Write, Edit`. 본문에 "쓰기는 `docs/design/`과 `docs/PLAN.md`에만 한다. 코드 파일은 만들지도 고치지도 않는다"를 적는다. 도구 제한만으로는 경로를 막을 수 없으므로 규칙은 본문으로 건다.
- `.claude/agents/fable-escalation.md`: 같은 model·effort, `tools: Read, Glob, Grep, Edit, Write, Bash`. 본문에 "`docs/escalations/NNN-*.md`에 적힌 문제와 관련된 파일만 고친다. 원인과 수정 내용을 같은 문서에 덧붙인다"를 적는다.
- `scripts/produce.sh`: 레포 루트로 `cd`한 뒤 `exec claude --model claude-fable-5-1 "$@"`. 실행 권한을 준다.
- `CLAUDE.md`(30줄 이내): 프로젝트 한 줄 설명, 모델 역할 표(PLAN의 표 그대로), 에스컬레이션 기준 4가지와 넘기는 방법 4단계, Remote Script 코딩 규칙(표준 라이브러리만, Python 3.11 문법, eval 금지, LOM 호출은 메인 스레드에서만), 검증 명령(6절).
- 확인: 레포에서 `claude`를 열고 `/model`로 Opus 5.5·high가 잡히는지, `/agents`에 두 에이전트가 보이는지 본다. 설정 키 자체는 이미 확인됐으므로 동작 여부만 본다.

## 2. Remote Script 파일 배치

```
remote_script/ClaudeBridge/
  __init__.py      create_instance(c_instance) → ClaudeBridge(c_instance). 예외는 잡아서 로그로 남기고 다시 던진다.
  config.py        HOST="127.0.0.1", PORT=9890, TOKEN_PATH, LOG_DIR, 상수(타임아웃, 큐 한도, 메시지 크기)
  log.py           Logger: Live Log.txt + 파일 로그
  surface.py       class ClaudeBridge(ControlSurface): 시작·tick·종료
  server.py        BridgeServer, ClientSession: 소켓, 줄 단위 프레이밍, auth
  dispatcher.py    Dispatcher, MainThreadQueue, Job: JSON-RPC 검증, 메서드 표, 큐
  handlers/__init__.py   register(dispatcher)로 아래 핸들러를 등록
  handlers/core.py       ping
  handlers/probe.py      probe.capabilities, probe.functional
```

`lom_path.py`와 다른 handlers는 Phase 1에서 추가한다. Phase 0의 `server.py`·`dispatcher.py`는 그대로 Phase 1의 기반이 되므로 아래 설계대로 만든다.

`surface.py`는 `_Framework.ControlSurface.ControlSurface`를 상속한다. 쓰는 것은 `self.song()`, `self.application()`, `self.log_message`, `self.show_message`, `update_display`, `disconnect`, `schedule_message`뿐이다. Live 12.4.6의 `_Framework` pyc에 이 이름들이 모두 있음을 확인했다. `component_guard`는 쓰지 않는다.

## 3. 스레딩 모델

- 스레드 세 종류: Live 메인 스레드, accept 스레드 1개, 클라이언트마다 reader 스레드 1개. accept·reader는 모두 `daemon=True`.
- accept 스레드: `socket(AF_INET, SOCK_STREAM)`, `SO_REUSEADDR`, `bind((HOST, PORT))`, `listen(8)`, `settimeout(0.5)`. 루프마다 `_stop` 이벤트를 확인한다. 연결이 오면 `ClientSession`을 만들고 reader 스레드를 시작한다.
- reader 스레드: `conn.settimeout(1.0)`으로 읽으며 `_stop`을 확인한다. 바이트 버퍼에서 `\n` 단위로 자른다. 한 줄이 1 MiB를 넘으면 `-32600`을 보내고 연결을 닫는다. 요청은 한 연결 안에서 순서대로 처리한다. 즉 job 하나가 끝나야 다음 줄을 처리한다. 파이프라이닝은 Phase 1 과제다.
- LOM 호출은 메인 스레드에서만 한다. reader 스레드는 `Dispatcher.submit(method, params)`로 `Job`을 만들어 `queue.Queue`에 넣고 `job.done.wait(timeout)`으로 기다린다. `Job`은 `method, params, done: threading.Event, result, error, abandoned: bool, created_at`을 가진다.
- `update_display`: `super().update_display()`를 부른 뒤 큐를 비운다. 한 tick에 최대 32개 job을 실행하고, 누적 실행 시간이 40ms를 넘으면 다음 tick으로 미룬다. probe job 하나는 수 초가 걸릴 수 있는데 Phase 0에서는 허용한다. job 실행은 `try: job.resolve(handler(params)) except Exception as e: job.reject(-32003, data={type, message, traceback})`.
- 타임아웃: 메서드별 표 `METHOD_TIMEOUTS = {"ping": 5, "probe.capabilities": 15, "probe.functional": 120}`, 기본 10초. reader가 기다리다 시간이 지나면 `-32001`을 응답하고 `job.abandoned = True`로 표시한다. 나중에 메인 스레드가 그 job을 꺼내면 실행하지 않고 버린다.
- 응답 쓰기는 그 연결의 reader 스레드가 한다. 연결마다 `write_lock`을 둬서 Phase 1의 notify가 다른 스레드에서 써도 섞이지 않게 한다.
- 큐 한도 64. 넘치면 `-32004 busy`를 바로 돌려준다.
- `disconnect()` 순서: `_stop.set()` → 큐에 남은 job 전부 `-32002`로 reject → listening 소켓 `close()` → 모든 클라이언트 소켓 `shutdown(SHUT_RDWR)` 후 `close()` → accept·reader 스레드 `join(timeout=2.0)` → 로그 파일 닫기 → `super().disconnect()`. 이렇게 해야 Live를 다시 켜거나 Control Surface를 바꿀 때 9890 포트가 남지 않는다. `bind` 실패(`OSError`)는 로그에 남기고 스크립트는 죽지 않게 한다.

## 4. 와이어 프로토콜

- 전송: TCP `127.0.0.1:9890`, UTF-8, 줄 단위 JSON. 한 줄에 JSON-RPC 2.0 객체 하나. 배열 batch는 받지 않는다. `id`가 없는 notification은 Phase 0에서 무시한다.
- 첫 메시지는 `auth`여야 한다. 예: `{"jsonrpc":"2.0","id":1,"method":"auth","params":{"token":"<hex>"}}`. 성공 응답 `result`는 `{"ok": true, "bridge_version": "0.1.0", "live_version": "12.4.6", "python": "3.11.6"}`. 토큰은 요청마다 `~/.config/ableton-cc/token`을 읽어 `strip()`한 값과 `hmac.compare_digest`로 비교한다. 파일이 없거나 틀리면 `-32000`을 보내고 연결을 닫는다. 접속 후 5초 안에 `auth`가 오지 않아도 닫는다. `auth`는 LOM을 쓰지 않으므로 reader 스레드에서 바로 처리한다.
- 에러 코드: `-32700` parse error, `-32600` invalid request, `-32601` method not found, `-32602` invalid params, `-32603` internal error, `-32000` unauthorized, `-32001` timeout, `-32002` shutting down, `-32003` live error(핸들러 안에서 난 예외. `data`에 `type, message, traceback`), `-32004` busy. `-32700`·`-32600`·`-32601`·`-32602`는 reader 스레드에서 큐에 넣기 전에 판정한다.
- 메서드: `auth`, `ping`, `probe.capabilities`, `probe.functional`. 이름에 `_`로 시작하는 것은 등록 자체를 막는다.
- `ping` result: `{"pong": true, "tick": <update_display 호출 횟수>, "tracks": <len(song.tracks)>, "python": sys.version, "live_version": "major.minor.bugfix", "time": time.time()}`. `tracks`는 호스트가 실험 전후 트랙 수를 비교하는 데 쓴다.

## 5. probe 설계

### 5.1 `probe.capabilities` (부작용 없음)

`hasattr`과 `dir`만 쓴다. 인스턴스 대신 `Live` 모듈의 클래스에 묻는다. 그래야 임시 트랙 없이 확인할 수 있다. result는 `{"version": {...}, "checks": {key: {"exists": bool, "kind": "method|property|other|missing"}}, "members": {class_name: [public names]}}`.

확인 목록(key = 결과 표의 행 이름):
- `Live.Song.Song`: `begin_undo_step`, `end_undo_step`, `undo`, `can_undo`, `move_device`, `create_midi_track`, `create_audio_track`, `delete_track`, `scale_name`, `root_note`, `scale_mode`, `scale_intervals`, `tuning_system`
- `Live.Track.Track`: `insert_device`, `delete_device`, `create_midi_clip`, `create_audio_clip`, `take_lanes`, `create_take_lane`, `arrangement_clips`, `duplicate_clip_to_arrangement`
- `Live.Clip.Clip`: `get_notes_extended`, `add_new_notes`, `apply_note_modifications`, `remove_notes_extended`, `automation_envelope`, `create_automation_envelope`, `clear_envelope`, `is_arrangement_clip`
- `Live.Clip.AutomationEnvelope`: `insert_step`, `value_at_time`
- `Live.DeviceParameter.DeviceParameter`: `display_value`, `str_for_value`
- `Live.SimplerDevice.SimplerDevice`: `replace_sample`, `sample`
- `Live.RackDevice.RackDevice`: `insert_chain`, `chains`, `can_have_chains`
- `Live.Browser.Browser`: `load_item`, `audio_effects`, `instruments`, `drums`, `sounds`, `user_library`; `Live.Application.Application`: `browser`
- 클래스 자체가 없으면(`AttributeError`) 그 클래스의 행은 모두 `missing`으로 적는다.

`members`에는 위 클래스와 `Live.Song.Song.View`, `Live.Application.Application.View`, `Live.ClipSlot.ClipSlot`, `Live.Device.Device`, `Live.Browser.BrowserItem`, `Live.Scene.Scene`의 `dir()` 중 `_`로 시작하지 않는 이름을 넣는다. Phase 1 설계 때 참고 자료로 쓴다.

### 5.2 `probe.functional` (부작용 있음, 단계형)

params: `{"stage": "main" | "recheck" | "undo_prepare" | "undo_apply" | "undo_verify" | "cleanup", "audio_file": "<절대 경로>"}`. 단계를 나눈 이유는 두 가지다. undo 검증과 브라우저 로드 확인은 다음 tick에서 봐야 하고, 호스트가 단계 사이에 잠깐 기다리면 된다.

result: `{"stage": ..., "tracks_before": n, "tracks_after": n, "checks": [{"name", "status": "pass|fail|skip|error", "detail": {...}, "exc_type", "exc_msg", "ms"}]}`.

안전 규칙:
- 기존 트랙은 읽기만 한다. 임시 트랙 이름은 `CC_PROBE_MIDI`, `CC_PROBE_AUDIO`, `CC_PROBE_UNDO`이고 항상 맨 끝(`index=-1`)에 만든다. 트랙은 객체가 아니라 이름으로 다시 찾는다(`_find_track(name)`).
- 모든 단계는 시작할 때 `_cleanup_leftovers()`로 `CC_PROBE_`로 시작하는 트랙을 지운다. `main`은 예외가 나면 `finally`에서 임시 트랙을 지운다. 정상이면 `recheck`가 지운다. `cleanup`은 지우기만 하고 트랙 수를 돌려준다.
- check 하나는 `@check("name", needs=["..."])`로 등록한 함수다. 러너가 `try/except Exception`으로 감싸 하나가 실패해도 다음으로 간다. `needs`의 선행 check가 pass가 아니면 `skip`으로 적는다. 예외는 `type(e).__name__`과 `str(e)`를 남긴다. Boost.Python의 `TypeError` 메시지에는 실제 시그니처가 찍히므로 그대로 보존한다.
- `main` 단계의 공통 상태 `ctx`: `song`, `app`, `tm`(임시 MIDI 트랙), `ta`(임시 오디오 트랙, 필요할 때만), `clip`(세션 클립), `simpler`, `audio_file`, `prev_selected`.

`main` 단계 check 목록과 판정 기준:

1. `create_midi_track`: `tm = song.create_midi_track(-1)`; `tm.name = "CC_PROBE_MIDI"`. pass: 반환값이 Track이고 `tm.has_midi_input`. 실패하면 나머지 전부 skip.
2. `insert_device_simpler`: `simpler = tm.insert_device("Simpler", 0)`. pass: `len(tm.devices)`가 1 늘고 `tm.devices[0].class_name == "OriginalSimpler"`. detail에 `class_name`, `type(ret).__name__`. 시그니처가 다르면 에러 메시지로 알 수 있다.
3. `insert_device_utility`: `tm.insert_device("Utility", len(tm.devices))`. pass: 장치 수 +1, `class_name == "Utility"`.
4. `move_device`: needs 2·3. `song.move_device(tm.devices[-1], tm, 0)`. pass: `tm.devices[0].class_name == "Utility"`.
5. `create_midi_clip_arrangement`: `c = tm.create_midi_clip(0.0, 4.0)`. pass: `c.is_arrangement_clip`이고 `len(tm.arrangement_clips) == 1`.
6. `notes_api`: `clip = tm.clip_slots[0].create_clip(4.0)`; `clip.add_new_notes((Live.Clip.MidiNoteSpecification(pitch=60, start_time=0.0, duration=1.0, velocity=100, mute=False),))`; `notes = clip.get_notes_extended(0, 128, 0.0, 4.0)`; pitch 60 확인; `notes[0].pitch = 62`; `clip.apply_note_modifications(notes)`; 다시 읽어 62. pass: 두 읽기가 모두 기대값.
7. `clip_envelope`: needs 6. `p = tm.mixer_device.volume`; `clip.automation_envelope(p)`가 `None`임을 기록; `env = clip.create_automation_envelope(p)`; `env.insert_step(0.0, 1.0, 0.5)`; pass: `abs(env.value_at_time(0.5) - 0.5) < 1e-3`이고 `clip.automation_envelope(p) is not None`. 믹서 볼륨을 쓰는 이유는 장치 삽입이 실패해도 돌릴 수 있기 때문이다.
8. `display_value`: `p = tm.mixer_device.volume`; pass: `isinstance(p.display_value, str)`이고 비어 있지 않음. detail에 `display_value`, `p.str_for_value(p.value)`.
9. `scale_props`: `scale_name, root_note, scale_mode, scale_intervals` 읽기; `old = song.root_note; song.root_note = (old + 1) % 12`; 읽어서 확인; `finally`에서 `song.root_note = old`. `tuning_system`은 읽어서 `repr`만 기록한다. pass: 쓰기·복원이 모두 반영.
10. `take_lanes`: `n = len(tm.take_lanes)`; `tm.create_take_lane()`; pass: `len(tm.take_lanes) == n + 1`.
11. `browser_load_item`: `browser = app.browser`; `item = _find_browser_item(browser.audio_effects, "Utility", max_depth=3, max_visits=500)`. 탐색은 `children`을 너비 우선으로 돌며 `item.is_loadable and item.name == "Utility"`를 찾고, 없으면 첫 loadable 항목을 쓴다. `ctx.prev_selected = song.view.selected_track`; `song.view.selected_track = tm`; `n = len(tm.devices)`; `browser.load_item(item)`; `finally`에서 `song.view.selected_track = ctx.prev_selected`. pass: 장치 수가 바로 `n + 1`. 바로 안 늘면 `status: "fail"`에 `detail.deferred = true`로 적고 `recheck`에서 다시 본다. detail에 `item.name`, `item.uri`, `prev_selected.name`.
12. `rack_insert_chain`: `rack = tm.insert_device("Audio Effect Rack", len(tm.devices))`; `n = len(rack.chains)`; `rack.insert_chain(n)`. pass: `len(rack.chains) == n + 1`. `can_have_chains`가 False면 fail.
13. `create_audio_clip`: `audio_file`이 없거나 `os.path.exists`가 False면 skip. `ta = song.create_audio_track(-1)`; `ta.name = "CC_PROBE_AUDIO"`; `c = ta.create_audio_clip(audio_file, 0.0)`. pass: 반환값이 Clip이고 `len(ta.arrangement_clips) == 1`. 바로 안 보이면 `deferred`.
14. `simpler_replace_sample`: needs 2, `audio_file` 필요. `simpler.replace_sample(audio_file)`. pass: `simpler.sample is not None`이고 `simpler.sample.file_path`가 `audio_file`의 basename으로 끝남. 아니면 `deferred`.

`recheck` 단계: `main`에서 `deferred`였던 11·13·14를 같은 기준으로 다시 판정해 `checks`에 `*_recheck`로 넣는다. 그다음 `finally`에서 임시 트랙 두 개를 지운다. `tracks_after`를 돌려준다.

undo 단계 (각각 다른 tick):
- `undo_prepare`: `n0 = len(song.tracks)` 기록; `song.begin_undo_step()`; `t = song.create_midi_track(-1)`; `t.name = "CC_PROBE_UNDO"`; `t.clip_slots[0].create_clip(4.0)`; `t.mixer_device.volume.value = 0.5`; `song.end_undo_step()`. pass: `len(song.tracks) == n0 + 1`. `n0`는 핸들러의 `self._undo_state`에 저장.
- `undo_apply`: `song.can_undo` 기록; `song.undo()` 한 번. 판정은 하지 않는다.
- `undo_verify`: pass: `len(song.tracks) == n0`이고 `_find_track("CC_PROBE_UNDO") is None`. 트랙이 남아 있으면 fail로 적고 `finally`에서 지운다. 이 결과가 "undo 묶음 하나 = Cmd+Z 한 번"의 근거가 된다.

### 5.3 호스트 스크립트 `scripts/probe_live.py`

- 실행: `uv run --python 3.11 scripts/probe_live.py [--port 9890] [--skip-functional] [--skip NAME,...]`. PEP 723 인라인 메타데이터로 `requires-python = ">=3.11"`을 적고 의존성은 없다.
- `BridgeClient`: `connect(timeout=5)`, `call(method, params=None, timeout=10)`. `id`는 1부터 증가. 응답 줄을 읽어 `id`가 맞는 것을 돌려준다. 에러 응답은 `BridgeError(code, message, data)`로 던진다.
- 순서: 토큰 읽기 → WAV 생성 → `auth` → `ping`(트랙 수 `n_start`) → `probe.capabilities` → `probe.functional` `main` → 0.5초 대기 → `recheck` → `undo_prepare` → 0.5초 → `undo_apply` → 0.5초 → `undo_verify` → `ping`(트랙 수 `n_end`). `finally`에서 `cleanup`을 한 번 더 부른다. `n_start != n_end`면 결과 문서 맨 위에 경고를 적는다.
- WAV: `~/.config/ableton-cc/probe/probe_tone.wav`. 표준 라이브러리 `wave`와 `array`로 44100Hz, 16bit, mono, 1.0초, 440Hz 사인파, 진폭 0.25. 없을 때만 만든다. 경로는 절대 경로로 `audio_file`에 넣는다.
- 출력 1 `docs/probe-results.json`: `{"generated_at", "live_version", "python", "capabilities", "functional": {stage: result}, "tracks": {"start", "end"}}` 원본 그대로.
- 출력 2 `docs/api-findings.md`: 머리말(Live·Python 버전, 생성 시각, "자동 생성. 아래 표는 손으로 고치지 않는다"), 표 `| API | exists | works | notes |`. 행은 스크립트 안의 `API_ROWS = [(label, capability_key, functional_check_name), ...]`로 고정한다. `works`는 pass → `yes`, fail → `no`, skip → `-`, error → `error`. `notes`에는 `detail` 요약과 `exc_type: exc_msg`를 넣는다. 표 아래 `## Raw errors`에 error·fail의 전체 메시지를 나열한다. 파일 끝의 `<!-- manual notes -->` 마커 아래는 사람이 쓰는 구역이고, 다시 생성할 때 그 아래 내용은 보존한다. Opus가 Phase 1 이후 적는 메모는 이 구역에 둔다.
- 종료 코드: 접속·auth 실패 2, 나머지는 0. check 실패는 문서로 보고할 뿐 종료 코드에 반영하지 않는다.

## 6. 로깅

- `log.py`의 `Logger`: `info/warn/error/exception`. 메시지 앞에 `ClaudeBridge:`를 붙인다.
- 메인 스레드에서는 `c_instance.log_message`(Log.txt에 `RemoteScriptMessage`로 찍힘)와 파일에 모두 쓴다. 다른 스레드에서는 파일에만 쓴다. 판별은 init 때 저장한 `threading.main_thread()`와 비교한다.
- 파일: `~/Library/Logs/ableton-cc/bridge.log`. 디렉터리가 없으면 만든다. 5MB를 넘으면 `bridge.log.1`로 한 번 돌린다. 쓰기는 `threading.Lock`으로 감싼다. 파일을 못 열어도 스크립트는 계속 돈다.
- 남겨야 할 로그: 시작(버전, 포트, pid), bind 실패, 연결 수락·종료(주소), auth 실패, job 타임아웃, 핸들러 예외(traceback), disconnect 각 단계.

## 7. `scripts/install.sh`

- `set -euo pipefail`. 레포 루트를 스크립트 위치에서 계산한다.
- 대상 `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`. 상위 디렉터리는 현재 없으므로 `mkdir -p`. 대상이 우리 디렉터리를 가리키는 symlink면 그대로 둔다. 다른 것이 있으면 멈추고 옮기라고 안내한다. 없으면 `ln -s "$REPO/remote_script/ClaudeBridge" "$TARGET"`.
- 토큰: `~/.config/ableton-cc/`를 `mkdir -p` 후 `chmod 700`. `token`이 없으면 `umask 077; python3 -c 'import secrets; print(secrets.token_hex(32))' > token`, `chmod 600`. 있으면 건드리지 않는다. 토큰 값은 출력하지 않는다.
- `--uninstall`은 symlink만 지운다. 끝에 다음 할 일(Live 재시작, Control Surface 선택, 확인 명령)을 출력한다.

## 8. 사용자가 직접 할 일과 검증 명령

1. `bash scripts/install.sh`
2. Live가 켜져 있으면 완전히 종료하고 다시 연다. Settings > Link, Tempo & MIDI > Control Surface 한 슬롯에 `ClaudeBridge`를 고른다. Input·Output은 None.
3. 새 Live Set을 연다(File > New Live Set). 기본 세트의 트랙 4개는 probe가 건드리지 않는다.
4. 시작 로그 확인: `grep -n "ClaudeBridge" "$HOME/Library/Preferences/Ableton/Live 12.4.6/Log.txt" | tail -5`. `listening on 127.0.0.1:9890`이 있고 `RemoteScriptError`가 없어야 한다.
5. 수동 ping: `printf '{"jsonrpc":"2.0","id":1,"method":"auth","params":{"token":"%s"}}\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n' "$(cat ~/.config/ableton-cc/token)" | nc -w 3 127.0.0.1 9890`
6. probe 실행: `uv run --python 3.11 scripts/probe_live.py`. 끝나면 `docs/api-findings.md`와 `docs/probe-results.json`을 연다. Live 화면에서 트랙 수가 그대로인지 본다.
7. 재시작 검증: Live를 종료하고 다시 열어 4번을 반복한다. `Address already in use`가 없어야 한다.

Opus는 2·3번을 자동화하지 않는다. 그 지점에서 사용자에게 요청하고 기다린다.

## 9. Phase 0 완료 기준

- 1절의 파일 5개가 있고 `/model`이 Opus 5.5·high, `/agents`에 두 에이전트가 보인다.
- `install.sh`를 두 번 실행해도 결과가 같다. 토큰 파일 권한이 600이다.
- Log.txt에 ClaudeBridge 시작 로그가 있고 `RemoteScriptError`가 없다. 수동 ping이 `pong`을 돌려준다.
- `probe_live.py`가 끝까지 돌고 두 출력 파일이 생긴다. `api-findings.md`에 연구 목록의 API마다 행이 있다. 실패한 API는 에러 메시지가 함께 적혀 있다.
- probe 전후 트랙 수가 같다. `undo_verify`가 pass이거나, fail이면 원인이 `api-findings.md`에 적혀 있다.
- Live를 재시작해도 포트가 다시 열린다.
- 결과를 보고 안 되는 API는 Phase 1 설계에서 도구 목록에서 뺀다. 설계 자체를 바꿔야 하면 PLAN의 절차대로 fable-planner에게 돌아온다.
