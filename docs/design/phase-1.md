# Phase 1 상세 설계 — Bridge·MCP 핵심

작성: fable-planner. 구현: Opus 5.5(high). 기준: `docs/PLAN.md`, `docs/design/phase-0.md`, `docs/api-findings.md`(Live 12.4.6 probe), `docs/probe-results.json`의 `members`(클래스별 `dir()` 목록. 이 문서의 속성·메서드 이름은 모두 그 목록에 있는 것만 썼다).
산출물: (1) Remote Script에 `lom_path`·범용 lom·batch·도메인 핸들러, (2) `mcp_server/`(stdio MCP 서버), (3) `.mcp.json`·`settings.json`·`CLAUDE.md` 연결, (4) 오프라인 테스트·pytest·`scripts/smoke_live.py`.
보완(2026-10-22): undo 단계 설계는 `docs/design/phase-1-undo.md`가 정한다. 이 문서의 undo 서술은 그에 맞춰 고쳤다.

용어는 Phase 0과 같다(tick, job). "ref" = LOM 객체를 가리키는 JSON `{"path", "type", "name"?}`. 표에서 `?`는 선택 파라미터, `beats`는 Live의 beat 단위(4/4에서 1마디 = 4.0).

## 0. Phase 0 결과를 설계에 반영한 것

- **undo(정정, `phase-1-undo.md`):** Live는 스크립트가 연 undo 단계를 tick 경계에서 닫지 않는다(escalation 001). 그래서 dispatcher가 **쓰기 job마다** `begin_undo_step`을 부르고, `end_undo_step`은 **다음 tick의 `drain` 첫머리**에서 부른다(`undo_mode="deferred_end"`). 감싼 쓰기 job 뒤에는 그 tick의 drain을 끝낸다. 읽기 메서드와 `session.transport`는 `register(..., undo_step=False)`로 감싸지 않는다. `batch`는 job 하나이므로 batch 하나 = undo 한 단계다. 이 사실을 `batch` 도구 설명과 `CLAUDE.md`에 적는다.
- **`display_value`는 float.** 파라미터 payload는 `{"value": raw, "text": str_for_value(value)}` 두 값을 항상 함께 돌려준다.
- 확인된 API만 도메인 도구로 만든다. 확인 안 된 호출은 11절에 모아 두고 smoke 스크립트가 검증한다. 검증 실패 시 Opus는 `api-findings.md` manual notes에 적고 그 도구만 뺀다.
- 핫 리로드는 세트를 새로 열 때만 일어나고 `config.py`는 리로드되지 않는다. 그래서 **메서드별 타임아웃, batch 가능 여부, undo bracket 여부는 `config.py`가 아니라 `dispatcher.register(...)`의 인자로 둔다**(2절).

## 1. 파일 배치

```
remote_script/ClaudeBridge/
  __init__.py          _MODULES에 새 모듈 추가(순서: log, dispatcher, lom_path, serialize, handlers.common,
                       handlers.core, handlers.lom, handlers.session, handlers.tracks, handlers.scenes,
                       handlers.clips, handlers.notes, handlers.batch, handlers.probe, handlers, server, surface)
  dispatcher.py        register(name, handler, timeout=None, batchable=True, undo_step=True); handler(name), is_batchable(name);
                       drain()의 undo bracket(undo_mode, _pending_end) — phase-1-undo.md
  lom_path.py          parse / format / resolve / path_of / ref
  serialize.py         to_json(value), is_lom_object, note_to_dict, enum 처리
  handlers/common.py   파라미터 검증, track/scene/clip 참조 해석, 요약(summary) 함수, dB 변환
  handlers/lom.py      lom.get / lom.set / lom.call / lom.children / lom.describe
  handlers/batch.py    batch
  handlers/session.py  session.overview / session.get / session.set / session.transport
  handlers/tracks.py   tracks.create / get / set / delete / duplicate
  handlers/scenes.py   scenes.create / set / delete / duplicate / fire
  handlers/clips.py    clips.create_session / create_arrangement / get / set / delete / fire / duplicate_to_arrangement
  handlers/notes.py    notes.get / add / modify / remove
remote_script/tests/   fake_live.py(공용 stub), test_lom_path.py, test_handlers_offline.py (+ 기존 test_bridge_offline.py)
mcp_server/            pyproject.toml, src/ableton_cc/{__init__, server, bridge_client, tools/{__init__, _common,
                       session, tracks, scenes, clips, notes, lom, batch}.py}, tests/{conftest, fake_bridge, test_bridge_client, test_tools}.py
scripts/               bridge_rpc.py(BridgeClient·BridgeError를 probe_live.py에서 분리해 공용으로), smoke_live.py, install.sh(uv sync 추가)
.mcp.json  .claude/settings.json(permissions.ask 채움)  CLAUDE.md(작업 규칙 추가)
```

`BRIDGE_VERSION`은 `0.2.0`으로 올린다.

## 2. Remote Script 공통 변경

- `Dispatcher.register(name, handler, timeout=None, batchable=True, undo_step=True)`. 메타는 `self._meta[name] = {"timeout", "batchable", "undo_step"}`. `undo_step=False`는 읽기 메서드와 undo 단계를 스스로 관리하는 메서드(`session.transport`, `probe.*`, `bridge.undo_mode`)에 쓴다. `call()`의 타임아웃 우선순위: `config.METHOD_TIMEOUTS[name]`(테스트 override용) → 등록 timeout → `config.DEFAULT_TIMEOUT`. 타임아웃: `batch` 30s, `session.overview` 10s, `notes.*` 15s, 나머지 기본 10s.
- `handlers/common.py`
  - `require(params, key, kind)` / `opt(params, key, kind, default)`: kind는 `int|float|bool|str|list|dict|number`. 틀리면 `RpcError(INVALID_PARAMS, "<key>: expected float, got str")`. bool은 int로 받지 않는다(`isinstance(v, bool)` 먼저 검사).
  - `resolve_track(song, ref)`: int → `song.tracks[i]`, str → `lom_path.resolve` 후 `type(obj).__name__ == "Track"` 확인. `resolve_scene`, `resolve_clip`, `resolve_slot`도 같은 규칙(scene은 int 허용, clip·slot은 path만). 타입이 다르면 `INVALID_PARAMS "expected Clip at 'live_set tracks 0', got Track"`.
  - `track_index(song, track)`: `song.tracks`·`return_tracks`에서 `==`로 찾아 `("tracks"|"return_tracks"|"master", index)`를 돌려준다. Boost.Python 객체는 접근할 때마다 새 wrapper가 생기므로 `is`가 아니라 `==`로 비교한다.
  - `param_payload(p)` → `{"value": p.value, "text": p.str_for_value(p.value)}`. `param_payload(p, full=True)`는 `min, max, default_value, is_quantized, name` 추가.
  - `db_to_raw(param, db)`: `str_for_value(v)`가 `"-6.0 dB"` 꼴을 돌려주므로, `[param.min, param.max]`에서 24회 이분 탐색으로 표시값이 `db`와 가장 가까운 raw를 찾는다. `"-inf dB"`는 `param.min`으로 취급. 공식 변환식이 없어 이렇게 한다(표시 해상도 0.1 dB 안에서 정확).
  - `track_summary(t, song)`, `clip_summary(c)`, `scene_summary(s)`: 6절의 JSON 모양을 만든다.
- `log.py`·`server.py`는 바꾸지 않는다. notification(`id` 없는 요청)은 계속 무시한다.

## 3. `lom_path.py`와 `serialize.py`

### 3.1 경로 문법

- 공백으로 나눈 토큰. 첫 토큰은 `live_set`(Song) 또는 `live_app`(Application). 토큰 최대 16개.
- 이름 토큰: `^[a-z][a-z0-9_]*$`, `_`로 시작 금지, `_listener`·`_has_listener`로 끝나는 이름 금지. 인덱스 토큰 `^-?\d+$`은 바로 앞 이름 토큰이 시퀀스일 때만 허용(음수는 Python 인덱스처럼 끝에서 센다).
- 예: `live_set tracks 0 devices 1 parameters 3`, `live_set view selected_track`, `live_set scenes 2`, `live_set tracks 0 clip_slots 1 clip`, `live_set master_track mixer_device volume`, `live_set return_tracks 0`, `live_set tracks 1 arrangement_clips 0`, `live_set tracks 0 devices 2 chains 0 devices 0`, `live_app view`.
- `parse(path) -> list[("attr", name) | ("index", n)]`, `format(segments) -> str`. 문법 오류는 `ValueError`(핸들러가 `INVALID_PARAMS`로 바꾼다).
- `resolve(song, app, path) -> object`: 세그먼트마다 `getattr`; 시퀀스 판정은 `hasattr(v, "__len__") and hasattr(v, "__getitem__") and not isinstance(v, str)`. 실패 메시지: `"no attribute 'foo' on Track"`, `"index 9 out of range (tracks has 4)"`, `"'tempo' is not indexable"`. 중간 값이 `None`이면(`clip_slots 1 clip`이 빈 슬롯) `"'clip' is empty at live_set tracks 0 clip_slots 1"`.

### 3.2 객체 → 정규 경로 `path_of(obj, song)`

- `canonical_parent`를 따라 Song까지 올라가며, 각 부모에서 자식을 담고 있는 속성을 아래 표에서 찾아 `==`로 위치를 정한다. 표에 없는 부모 타입이면 `None`을 돌려주고 ref에는 `type`만 넣는다.

| 부모 타입 | 자식을 찾는 속성(순서대로) |
|---|---|
| Song | `tracks`, `return_tracks`, `master_track`(단일), `scenes`, `view`(단일) |
| Track | `devices`, `clip_slots`, `arrangement_clips`, `take_lanes`, `mixer_device`(단일), `view`(단일) |
| ClipSlot | `clip`(단일) |
| Scene | `clip_slots` |
| Device·RackDevice·SimplerDevice 등 Device 계열 | `parameters`, `chains`, `return_chains`, `drum_pads`, `view`(단일) |
| Chain | `devices`, `mixer_device`(단일) |
| DrumPad | `chains` |
| MixerDevice | `volume`, `panning`, `sends`, `track_activator`, `crossfader`, `cue_volume`(단일 또는 시퀀스) |

- Device 계열 판정은 `hasattr(obj, "class_name") and hasattr(obj, "parameters")`.
- Song 자체는 `live_set`, Application은 `live_app`. 깊이 제한 12.
- [미검증] Session 클립의 `canonical_parent`가 ClipSlot인지 Track인지. 두 경우를 모두 처리한다(Track이면 `clip_slots`를 돌며 `slot.clip == obj`를 찾는다. Arrangement 클립은 `is_arrangement_clip`으로 먼저 가른다). smoke 3단계에서 `clips.create_session` 결과의 `path`가 `live_set tracks N clip_slots 0 clip`인지 본다.
- `ref(obj, song)` → `{"path": path_of(...) or None, "type": type(obj).__name__, "name": obj.name}`(`name`은 있을 때만).

### 3.3 직렬화 `to_json(value, song, depth=0)`

- `None/bool/int/float/str` 그대로. float은 `round(v, 6)`.
- LOM 객체(`type(v).__module__.startswith("Live")`이고 시퀀스가 아님) → `ref`.
- Boost enum(`int`의 서브클래스이고 `name` 속성이 있음) → `v.name` 문자열. [미검증] `name` 속성 존재. 없으면 `int(v)`.
- `MidiNote`(`note_id` 속성이 있음) → 6.5절의 note dict.
- 시퀀스(Live 벡터, list, tuple) → 원소마다 재귀. 512개 넘으면 앞 512개만 넣고 부모 dict에 `"truncated": true`를 붙인다(최상위면 `{"items": [...], "truncated": true}`).
- 그 밖의 타입 → `str(v)`. 깊이 4를 넘으면 `str(v)`.

## 4. 범용 LOM 핸들러 (`handlers/lom.py`)

안전 모델(결정과 근거): `_`로 시작하는 이름은 경로·속성·메서드 어디서도 거부한다. **속성 읽기·쓰기는 공개 속성이면 허용**(listener 계열 제외. 쓰기 실패는 Live가 예외로 막는다). **메서드 호출은 클래스별 허용 목록만** 쓴다. 허용 목록이 denylist보다 나은 이유는 두 가지다. 호출은 인자 변환 규칙(어느 자리가 경로이고 어느 자리가 노트 목록인지)이 필요한데 그 규칙 자체가 목록이다. 그리고 `add_*_listener`처럼 메인 스레드 밖 콜백을 만드는 메서드나 다이얼로그 버튼을 누르는 메서드를 빠뜨림 없이 막을 수 있다. eval·exec·`getattr`로 임의 이름을 호출하는 경로는 없다.

| 메서드 | params | result |
|---|---|---|
| `lom.get` | `path`, `props?: [str]` | `{"path", "type", "props": {name: value}}`. `props` 없으면 타입별 `SUMMARY_PROPS`(아래). 없는 속성은 `INVALID_PARAMS`. |
| `lom.set` | `path`, `prop`, `value` | `{"path", "prop", "value": 다시 읽은 값}`. 현재 값이 LOM 객체면 `value`는 경로 문자열이어야 하고 객체로 바꿔 넣는다(예: `live_set view selected_track`). bool 속성에 int를 주면 거부. float 속성에 int는 허용. `value`가 `null`이면 거부. |
| `lom.call` | `path`, `method`, `args?: []` | `{"result": to_json(반환값)}`. 허용 목록에 없으면 `INVALID_PARAMS "method not allowed: Song.add_tempo_listener"`. |
| `lom.children` | `path`, `prop?`, `offset?=0`, `limit?=128` | `prop` 없음: `{"children": {prop: count}}`(3.2 표의 시퀀스 속성 중 존재하는 것). `prop` 있음: `{"items": [ref...], "total": n}`. |
| `lom.describe` | `path` | `{"path", "type", "props": [{"name", "kind": "bool|int|float|str|enum|object|list|other", "value"(스칼라만), "settable"}], "methods": [허용 목록에 있는 이름], "children": {prop: count}}`. `settable`은 `getattr(type(obj), name)`이 `property`이고 `fset is not None`일 때 true. [미검증] Boost.Python property의 `fset` 반영 여부. smoke가 `live_set`에서 `tempo.settable == true`, `is_playing.settable == false`를 확인한다. 틀리면 `settable`을 빼고 `api-findings`에 적는다. |

- `SUMMARY_PROPS`: Song `tempo signature_numerator signature_denominator is_playing current_song_time loop loop_start loop_length metronome record_mode session_record root_note scale_name scale_mode can_undo can_redo`; Track `name color_index mute solo arm has_midi_input has_audio_input is_foldable is_grouped playing_slot_index fired_slot_index`; Clip `name color_index is_midi_clip is_audio_clip is_arrangement_clip length looping loop_start loop_end start_marker end_marker start_time end_time muted is_playing is_triggered signature_numerator signature_denominator launch_mode launch_quantization`; ClipSlot `has_clip is_playing is_triggered is_group_slot has_stop_button`; Scene `name color_index is_empty is_triggered tempo tempo_enabled time_signature_numerator time_signature_denominator time_signature_enabled`; Device 계열 `name class_name class_display_name type is_active can_have_chains can_have_drum_pads`; DeviceParameter `name original_name value min max default_value is_quantized is_enabled display_value state automation_state` + `text`(= `str_for_value(value)`) + `value_items`(quantized일 때); View(Song) `selected_track selected_scene detail_clip highlighted_clip_slot selected_parameter`. 모르는 타입은 `dir()`에서 공개·비listener·비callable 속성 중 스칼라 값인 것 최대 64개.
- `describe`·`get` 결과에서 `add_*_listener`, `remove_*_listener`, `*_has_listener`는 항상 숨긴다.
- **허용 목록 `CALL_ALLOWLIST`**(클래스 이름 → 메서드 → 인자 스펙). 스펙 타입: `int float bool str obj(경로→객체) notes(note dict 목록→MidiNoteSpecification 튜플) ids(int 목록→튜플) any`. 인자 수가 스펙과 다르면 `INVALID_PARAMS`. Phase 1 목록:
  - `Song`: `create_midi_track(int) create_audio_track(int) create_return_track() create_scene(int) delete_track(int) delete_return_track(int) delete_scene(int) duplicate_track(int) duplicate_scene(int) start_playing() stop_playing() continue_playing() stop_all_clips() tap_tempo() jump_by(float) capture_and_insert_scene() move_device(obj,obj,int) get_current_beats_song_time() trigger_session_record() re_enable_automation()`
  - `View`(Song.View): `select_device(obj)`
  - `Track`: `insert_device(str,int) delete_device(int) create_midi_clip(float,float) create_audio_clip(str,float) create_take_lane() delete_clip(obj) duplicate_clip_slot(int) duplicate_clip_to_arrangement(obj,float) stop_all_clips() duplicate_device(int)`
  - `ClipSlot`: `create_clip(float) delete_clip() fire() stop() duplicate_clip_to(obj)`
  - `Clip`: `fire() stop() get_all_notes_extended() get_notes_extended(int,int,float,float) get_notes_by_id(ids) add_new_notes(notes) remove_notes_extended(int,int,float,float) remove_notes_by_id(ids) duplicate_notes_by_id(ids,float,int) quantize(int,float) quantize_pitch(int,int,float) duplicate_loop() duplicate_region(float,float,float,int,float,int) crop() select_all_notes() deselect_all_notes() clear_all_envelopes() clear_envelope(obj) note_number_to_name(int)`
  - `Scene`: `fire() fire_as_selected()`
  - `Device` 계열(Device, RackDevice, SimplerDevice 등 Device 판정이 참인 모든 타입): `store_chosen_bank(int,int)`; `RackDevice`: `insert_chain(int)`; `SimplerDevice`: `replace_sample(str) crop() reverse()`
  - `DeviceParameter`: `str_for_value(float) re_enable_automation()`
  - `Application`: `get_version_string()`, `show_message(str)`
  - `apply_note_modifications`는 `lom.call`로 열지 않는다(`notes.modify`가 담당). `Song.undo/redo/begin_undo_step/end_undo_step`도 열지 않는다(`lom.call`은 undo bracket 안에서 돌므로. undo/redo는 `session.transport`). `Browser`는 Phase 3.
- `notes` 스펙 변환: `Live.Clip.MidiNoteSpecification(pitch=, start_time=, duration=, velocity=, mute=)`(Phase 0 확인). `probability`, `velocity_deviation`, `release_velocity`는 dict에 있을 때만 kwargs로 넘긴다([미검증] 이 세 kwargs. smoke가 `probability=0.5`로 한 번 쓰고 읽는다).

## 5. `batch` (`handlers/batch.py`)

- params: `{"ops": [{"method": str, "params": {}}...], "stop_on_error": true}`. `ops` 1~64개. 각 `method`는 등록돼 있고 `batchable`이어야 한다(`batch`, `probe.*`, `auth`, `session.transport`의 `undo/redo`, `tracks.delete`, `scenes.delete`, `clips.delete`, `notes.remove`, `lom.set`, `lom.call`은 batchable=False). 검사는 실행 전에 전부 한다. 하나라도 틀리면 아무것도 실행하지 않고 `INVALID_PARAMS`.
- **결과 참조:** `params` 안의 문자열 값이 `^\$(\d+)(\.[A-Za-z_][A-Za-z0-9_]*)*$`이면 앞선 op 결과의 그 필드로 바꾼다(dict·list 안쪽까지 재귀). 예: `{"method":"clips.create_session","params":{"track":"$0.path","slot":0,"length_beats":16}}`. 참조한 op가 실패했거나 아직 안 돌았으면 그 op는 `INVALID_PARAMS`로 실패 처리.
- 실행: `batch` 핸들러 자신이 한 job이므로 모든 op가 같은 tick에서 돈다. op마다 `try/except`로 감싸고 실패는 `{"ok": false, "error": {code, message, data}}`. `stop_on_error`가 true면 남은 op는 `{"ok": false, "skipped": true}`.
- result: `{"results": [{"ok": true, "result": ...} | {"ok": false, "error": ...} | {"ok": false, "skipped": true}], "completed": n, "failed_at": i|null}`.
- undo 의미: 성공한 op는 실패해도 되돌리지 않는다(Live가 자동 롤백하지 않음). batch는 job 하나이고 dispatcher가 쓰기 job을 `begin_undo_step`/`end_undo_step`(다음 tick)로 감싸므로 **batch 하나 = undo 한 단계 = Cmd+Z 한 번(또는 `transport undo`)**이다. 도구 설명 문장은 `phase-1-undo.md` 7절의 것을 그대로 쓴다. [미검증] batch 안의 `tracks.duplicate`/`scenes.duplicate`는 단계를 나눌 수 있다(`phase-1-undo.md` 4절).
- 한 batch의 실행 시간은 tick 예산(40ms) 검사 대상이 아니다. 그래서 op 64개, `notes.add` 노트 4096개 한도를 둔다.

## 6. 도메인 핸들러

공통: 쓰기 메서드는 실행 후 같은 객체를 다시 읽어 돌려준다(모델이 바로 검증). 모든 시간·길이는 beats. `track`/`scene` 파라미터는 int(인덱스) 또는 path, `clip`/`slot`은 path. 색은 `color_index`(0~69)로 쓰고, 읽을 때는 `color_index`와 `color`(`"#RRGGBB"`, `track.color` int를 16진수로)를 함께 준다.

### 6.1 `session.*`

- `session.overview {include_clips?=true, max_scenes?=32}` — 토큰 절약이 목적. 정확한 모양:

```json
{"tempo":120.0,"sig":"4/4","playing":false,"time":0.0,
 "scale":{"root":"C","name":"Minor","on":true},"loop":null,
 "selected":{"track":0,"scene":1},
 "tracks":[{"i":0,"name":"1-MIDI","kind":"midi","color":13,
            "vol":"0.0 dB","pan":"C","devices":["Simpler","Utility"],
            "clips":[[0,"Intro",16.0],[3,"",8.0]],"arr":2}],
 "returns":[{"i":0,"name":"A-Reverb","vol":"0.0 dB","devices":["Reverb"]}],
 "master":{"vol":"0.0 dB","devices":[]},
 "scenes":[{"i":0,"name":"1"},{"i":1,"name":"Verse","tempo":90.0}],
 "counts":{"tracks":8,"returns":2,"scenes":16,"slots_scanned":16}}
```
  - 규칙: `mute/solo/arm`은 true일 때만 키를 넣는다. `kind`는 `group`(`is_foldable`) → `midi`(`has_midi_input`) → `audio`. `clips`는 `has_clip`인 슬롯만 `[slot_index, name, length]`. 슬롯은 앞에서 `max_scenes`개만 본다. `arr`는 `len(arrangement_clips)`(수만). `loop`는 `song.loop`가 true일 때 `[loop_start, loop_length]`, 아니면 `null`. `scale.root`는 `root_note`를 `C C# D D# E F F# G G# A A# B`로, `on`은 `scale_mode`. `scenes`는 64개까지 이름만(`tempo_enabled`면 `tempo`, `time_signature_enabled`면 `sig` 추가), 넘으면 생략하고 `counts.scenes`만. `tracks`가 64개를 넘으면 앞 64개와 `"truncated": true`. `devices`는 `d.name`. `vol`·`pan`은 `str_for_value`. 8트랙 세트 기준 2KB 이내가 목표다.
- `session.get {}` → `{"tempo","signature":[n,d],"is_playing","time","loop":{"on","start","length"},"metronome","record_mode","session_record","scale":{"root","root_name","name","mode"},"can_undo","can_redo","selected":{"track": ref,"scene": ref,"clip": ref|null(detail_clip)}}`.
- `session.set {tempo?, signature_numerator?, signature_denominator?, metronome?, loop?, loop_start?, loop_length?, record_mode?, root_note?, scale_name?, position?, selected_track?, selected_scene?}` → 준 키만 쓰고 `session.get` 결과를 돌려준다. 범위 검사: tempo 20~999, root_note 0~11, loop_length > 0. `position`은 `song.current_song_time`. `selected_*`는 int 또는 path. [미검증] `metronome`·`record_mode`·`loop*`·`scale_name`·`current_song_time`·`selected_scene` 쓰기(Phase 0은 `root_note`만 확인). smoke 12단계에서 각각 바꾸고 읽고 복원한다. `scale_name`은 Live의 스케일 이름 문자열(`"Minor"`, `"Dorian"` 등)이며 잘못된 이름은 Live 예외(-32003)로 그대로 전달한다.
- `session.transport {action, position?}` — `action ∈ play|stop|continue|stop_all_clips|undo|redo|tap_tempo`. `play`에 `position`이 있으면 먼저 `current_song_time`을 맞춘다. `undo/redo`는 `can_undo/can_redo`가 false면 `{"changed": false}`. 결과는 `session.get`. `session.transport`는 `batchable=False, undo_step=False`로 등록한다: bridge가 감싸지 않으며, `undo`는 마지막으로 닫힌 단계(직전 쓰기 요청 하나 또는 batch 하나. 사용자가 그 사이에 Live에서 편집했으면 그 편집)를 되돌린다. 감싼 쓰기 job 뒤에 drain이 끝나므로 undo가 열린 단계 안에서 도는 일은 없다.

### 6.2 `tracks.*`

| 메서드 | params | 동작 / result |
|---|---|---|
| `tracks.create` | `kind: midi\|audio\|return`, `index?=-1`, `name?`, `color_index?` | `create_midi_track(index)`·`create_audio_track(index)`(반환 Track 확인됨). `return`은 `create_return_track()`([미검증] 인자 없음·반환값. 생성 전후 `len(return_tracks)`로 새 트랙을 찾는다). result: `tracks.get`과 같음. |
| `tracks.get` | `track` | `{"path","name","kind","index","color_index","color","mute","solo","arm","can_be_armed","is_foldable","group": ref\|null,"volume": payload,"pan": payload,"sends":[{"i","name"(return 트랙 이름),"value","text"}],"devices":[{"path","name","class_name","is_active"}],"clips":[{"slot","path","name","length","is_playing"}](has_clip만),"arrangement_clips":[clip_summary...](최대 64),"playing_slot_index","fired_slot_index","has_midi_input","has_audio_input"}`. master·return 트랙도 받는다(`arm`·`clips`는 없으면 생략). |
| `tracks.set` | `track`, `name?`, `color_index?`, `mute?`, `solo?`, `arm?`, `volume?`(raw 0~1), `volume_db?`, `pan?`(-1~1), `send_index?`+`send_value?` | 준 것만 쓴다. `volume`과 `volume_db`를 같이 주면 거부. `arm`은 `can_be_armed`가 false면 `INVALID_PARAMS`. result: `tracks.get`. |
| `tracks.delete` | `track` | `song.delete_track(i)` 또는 `delete_return_track(i)`. master는 거부. result `{"deleted": name, "tracks": n, "return_tracks": n}`. batchable=False. |
| `tracks.duplicate` | `track` | `song.duplicate_track(i)` [미검증 반환값]. 결과는 반환값을 쓰지 않고 `song.tracks[i+1]`의 `tracks.get`. smoke가 트랙 수 +1과 `i+1`의 이름이 원본 이름으로 시작하는지 본다. return 트랙은 거부. |

### 6.3 `scenes.*`

| 메서드 | params | 동작 / result |
|---|---|---|
| `scenes.create` | `index?=-1`, `name?` | `song.create_scene(index)` [미검증 반환값]. 생성 후 `song.scenes[index]`(−1이면 마지막)를 쓴다. result `scene_summary` = `{"path","index","name","color_index","is_empty","tempo"?,"clips":[[track_index, name, length]...]}`. |
| `scenes.set` | `scene`, `name?`, `color_index?`, `tempo?`, `tempo_enabled?` | result `scene_summary`. |
| `scenes.delete` | `scene` | `song.delete_scene(i)`. `{"deleted": name, "scenes": n}`. batchable=False. |
| `scenes.duplicate` | `scene` | `song.duplicate_scene(i)` [미검증 반환값] → `song.scenes[i+1]`의 summary. |
| `scenes.fire` | `scene` | `scene.fire()` [미검증: 스크립트에서 fire가 transport를 시작하는지]. result `{"fired": true, "is_playing": song.is_playing}`. |

### 6.4 `clips.*`

- `clip_summary(c)` = `{"path","name","length","is_midi","is_arrangement","start_time"(arrangement만),"looping","loop":[loop_start, loop_end],"markers":[start_marker,end_marker],"muted","color_index","is_playing","is_triggered","signature":"4/4"}`.

| 메서드 | params | 동작 / result |
|---|---|---|
| `clips.create_session` | `track`, `slot: int`, `length_beats`, `name?`, `replace?=false` | MIDI 트랙만(`has_midi_input`, 아니면 `INVALID_PARAMS "audio session clips need a file; Phase 3"`). 슬롯에 클립이 있으면 `replace`가 아니면 거부, 맞으면 `slot.delete_clip()` 후 `slot.create_clip(length)`(확인됨). result `clip_summary`. |
| `clips.create_arrangement` | `track`, `start_beats`, `length_beats`, `name?` | `track.create_midi_clip(start, length)`(확인됨). result `clip_summary`. |
| `clips.get` | `clip` | `clip_summary` + `"note_count": len(get_all_notes_extended())`(MIDI만). |
| `clips.set` | `clip`, `name?`, `color_index?`, `looping?`, `loop_start?`, `loop_end?`, `start_marker?`, `end_marker?`, `muted?` | [미검증] loop·marker setter와 순서 제약. 규칙: 새 `loop_end`가 현재 `loop_start`보다 크면 end→start 순서로, 아니면 start→end 순서로 쓴다. marker도 같은 규칙. `loop_end <= loop_start`면 미리 `INVALID_PARAMS`. result `clip_summary`. |
| `clips.delete` | `clip` | session: `slot.delete_clip()`. arrangement: `track.delete_clip(clip)` [미검증]. `{"deleted": name}`. batchable=False. |
| `clips.fire` | `slot`(ClipSlot 경로 또는 Clip 경로. Clip 경로면 끝의 ` clip`을 떼어 슬롯으로 해석), `action: fire\|stop` | `slot.fire()`/`slot.stop()`. arrangement 클립은 거부. result `{"slot": path, "has_clip", "is_triggered", "is_playing", "song_playing"}`. |
| `clips.duplicate_to_arrangement` | `clip`, `start_beats` | `track.duplicate_clip_to_arrangement(clip, start)` [미검증 반환값]. 결과는 반환값이 Clip이면 그것, 아니면 `arrangement_clips`에서 `start_time == start`인 클립의 `clip_summary`. |

### 6.5 `notes.*`

- note dict(읽기): `{"id","pitch","start","duration","velocity","mute","probability","velocity_deviation","release_velocity"}`. 토큰 절약을 위해 기본값은 생략한다: `mute=false`, `probability=1.0`, `velocity_deviation=0.0`, `release_velocity=64.0`. 쓰기 입력: `pitch`(0~127)·`start`(≥0)·`duration`(>0) 필수, `velocity`(1~127, 기본 100), 나머지 선택. 한 번에 최대 4096개.

| 메서드 | params | 동작 / result |
|---|---|---|
| `notes.get` | `clip`, `pitch_from?=0`, `pitch_to?=127`, `start?`, `end?`, `limit?=2000` | `start`·`end` 둘 다 없으면 `get_all_notes_extended()`, 있으면 `get_notes_extended(pitch_from, pitch_to-pitch_from+1, start, end-start)`(확인됨). result `{"clip","count","notes":[...],"truncated"}`. `start`로 정렬. |
| `notes.add` | `clip`, `notes`, `replace?: none\|all\|range` | `all`: `get_all_notes_extended()`의 id를 `remove_notes_by_id(tuple)`로 지운 뒤 추가 [미검증 `remove_notes_by_id`]. `range`: 새 노트들의 `[min start, max end)`와 `[min pitch, max pitch]` 범위를 `remove_notes_extended`로 지운 뒤 추가. 그다음 `add_new_notes(tuple(MidiNoteSpecification...))`(확인됨, id 벡터 반환). result `{"added": n, "ids": [...], "removed": n, "note_count": n}`. MIDI 클립이 아니면 거부. |
| `notes.modify` | `clip`, `notes: [{"id", 그 밖의 필드?}]` | `clip.get_notes_by_id(ids)` → 각 노트에 준 필드만 대입 → `apply_note_modifications(vector)` [미검증: `get_notes_by_id` 결과를 수정해 적용 가능한지. 안 되면 `get_all_notes_extended()`에서 id로 골라 같은 방식으로 한다]. result `{"modified": n, "notes": [수정 후 dict...]}`. |
| `notes.remove` | `clip`, `ids?`, `pitch_from?=0`, `pitch_to?=127`, `start?`, `end?` | `ids`가 있으면 `remove_notes_by_id`, 없으면 `start`·`end` 필수이고 `remove_notes_extended`. result `{"removed": before-after, "note_count"}`. batchable=False. |

- transpose·quantize·humanize는 Phase 2(`theory/`와 compose 도구)로 미룬다. 당장은 모델이 `notes.get`→`notes.modify`로 하거나 `lom_call`의 `Clip.quantize`를 쓴다.

## 7. 알림·파이프라이닝·타임아웃 결정

- **알림(listener push)은 Phase 1에서 하지 않는다.** stdio MCP 도구 모델에서는 쓸 곳이 없고 패널(Phase 5)이 첫 소비자다. `server.py`의 `write_lock`은 그대로 둔다.
- **파이프라이닝 없음.** 연결 하나는 요청을 순서대로 처리한다. MCP 서버는 연결 하나를 lock으로 직렬화해서 쓴다. Claude Code는 도구를 순서대로 부르므로 충분하다.
- 타임아웃은 2절 표대로. MCP 쪽 소켓 타임아웃은 bridge 타임아웃 + 5초.

## 8. MCP 서버 (`mcp_server/`)

### 8.1 프로젝트

- `pyproject.toml`: `name = "ableton-cc-mcp"`, `version = "0.1.0"`, `requires-python = ">=3.11"`, `dependencies = ["mcp>=2.3,<3", "pydantic>=2.12"]`, `[project.scripts] ableton-cc-mcp = "ableton_cc.server:main"`, `[build-system] hatchling`, `[tool.hatch.build.targets.wheel] packages = ["src/ableton_cc"]`, `[dependency-groups] dev = ["pytest>=9,<10", "anyio>=4.9"]`. `[tool.pytest.ini_options] testpaths = ["tests"]`.
- SDK는 **mcp 2.x**(2026-10 기준 2.3.0). 1.x의 `from mcp.server.fastmcp import FastMCP`는 2.x에 없다. 쓰는 API: `from mcp.server import MCPServer`, `from mcp.server.mcpserver import Context`, `from mcp.server.mcpserver.exceptions import ToolError`, `from mcp.types import ToolAnnotations`, `@mcp.tool(annotations=ToolAnnotations(read_only_hint=..., destructive_hint=...))`, lifespan(`@asynccontextmanager`, `MCPServer(name, lifespan=...)`, 핸들러에서 `ctx.request_context.lifespan_context`), `mcp.run()`(기본 stdio. HTTP는 Phase 5에서 `mcp.run(transport="streamable-http", port=8765)`로 같은 객체를 쓴다), 테스트는 `from mcp import Client; async with Client(mcp) as c: r = await c.call_tool(name, args); r.structured_content / r.is_error`.
- 모든 도구는 **동기 `def`**로 쓴다. SDK가 worker 스레드에서 돌리므로 blocking 소켓이 이벤트 루프를 막지 않는다. 반환 타입은 `dict[str, Any]`(structured_content + JSON 텍스트가 자동으로 만들어진다). 실패는 `ToolError`를 raise한다(문자열 반환 금지).
- `server.py`: `create_server(port=None, token_path=None) -> MCPServer`(테스트가 fake bridge 포트로 만든다), 모듈 전역 `mcp = create_server()`, `main()`은 `mcp.run()`. 설정은 env `ABLETON_CC_PORT`(기본 9890), `ABLETON_CC_TOKEN_PATH`(기본 `~/.config/ableton-cc/token`). `MCPServer("ableton", instructions=...)`의 instructions는 9.3절의 작업 규칙 요약 5줄. 로그는 `logging`으로 stderr에만(stdout은 전송선이다).

### 8.2 `bridge_client.py`

- `class BridgeClient(host, port, token_path, connect_timeout=3.0)`: `call(method, params=None, timeout=None) -> Any`, `close()`. 내부 `threading.Lock`으로 호출을 직렬화한다.
- 연결은 **지연**한다(첫 `call`에서 connect+`auth`). Claude Code가 Live보다 먼저 떠 있어도 서버 시작이 실패하지 않는다. lifespan은 클라이언트 객체만 만들고 종료 때 `close()`.
- 타임아웃: 메서드별 표 `TIMEOUTS = {"batch": 35, "session.overview": 15, "notes.*": 20}` 기본 15초(= bridge 값 + 5). `socket.settimeout`으로 건다.
- 재연결: 보내기(`sendall`)에서 `OSError`가 나면 한 번 재연결(+auth)하고 다시 보낸다. 응답을 기다리다 끊기거나 타임아웃이면 **재시도하지 않고**(이미 실행됐을 수 있다) 소켓을 버리고 `BridgeUnavailable`/`BridgeTimeout`을 던진다. 다음 호출이 새로 연결한다.
- 예외: `BridgeError(code, message, data)`(JSON-RPC error), `BridgeUnavailable`(연결 실패. 메시지: `"ClaudeBridge not reachable at 127.0.0.1:9890. Is Live running with the ClaudeBridge control surface selected? (bash scripts/install.sh)"`), `BridgeTimeout`.
- 도구 쪽 변환(`tools/_common.py`의 `forward(ctx, method, params)`): `BridgeError` → `ToolError(f"[{code}] {message}")`에 `-32003`이면 `data.type: data.message` 첫 줄을 덧붙인다(traceback은 stderr 로그로만). `BridgeUnavailable`·`BridgeTimeout` → 그 메시지 그대로 `ToolError`. `params`에서 `None` 값은 빼고 보낸다(bridge의 "준 키만 쓴다" 규칙과 맞춘다).

### 8.3 도구 목록

규칙: **MCP 도구의 파라미터 이름 = bridge 메서드의 파라미터 이름**(1:1). 그래서 `forward`는 kwargs를 그대로 보내고, `batch`는 도구 이름을 메서드 이름으로만 바꾸면 된다. `tools/__init__.py`에 `TOOLS: dict[str, ToolSpec(method, destructive, batchable)]`를 두고 테스트가 이 표를 돈다. `Path = Annotated[str, Field(description="LOM path, e.g. 'live_set tracks 0 clip_slots 1 clip'")]`, `TrackRef = int | str`.

| 도구 | bridge 메서드 | 비고(annotations) |
|---|---|---|
| `bridge_status()` | `ping` | read_only |
| `get_session_overview(include_clips=True, max_scenes=32)` | `session.overview` | read_only. 설명에 `clips=[[slot,name,len]]` 범례 |
| `get_session_state()` | `session.get` | read_only |
| `set_session_state(tempo?, signature_numerator?, …, scale_name?, position?, selected_track?, selected_scene?)` | `session.set` | |
| `transport(action: Literal[...], position?: float)` | `session.transport` | `undo/redo`는 batch 불가 |
| `create_track(kind: Literal["midi","audio","return"], index=-1, name?, color_index?)` | `tracks.create` | |
| `get_track(track)` | `tracks.get` | read_only |
| `set_track(track, name?, color_index?, mute?, solo?, arm?, volume?, volume_db?, pan?, send_index?, send_value?)` | `tracks.set` | |
| `delete_track(track)` | `tracks.delete` | destructive, batch 불가 |
| `duplicate_track(track)` | `tracks.duplicate` | |
| `create_scene(index=-1, name?)` / `set_scene(scene, name?, color_index?, tempo?, tempo_enabled?)` / `delete_scene(scene)` / `duplicate_scene(scene)` / `fire_scene(scene)` | `scenes.*` | `delete_scene` destructive·batch 불가 |
| `create_session_clip(track, slot, length_beats, name?, replace=False)` | `clips.create_session` | |
| `create_arrangement_clip(track, start_beats, length_beats, name?)` | `clips.create_arrangement` | |
| `get_clip(clip)` / `set_clip(clip, name?, color_index?, looping?, loop_start?, loop_end?, start_marker?, end_marker?, muted?)` | `clips.get` / `clips.set` | |
| `delete_clip(clip)` | `clips.delete` | destructive, batch 불가 |
| `fire_clip(slot, action: Literal["fire","stop"]="fire")` | `clips.fire` | |
| `duplicate_clip_to_arrangement(clip, start_beats)` | `clips.duplicate_to_arrangement` | |
| `get_notes(clip, pitch_from=0, pitch_to=127, start?, end?, limit=2000)` | `notes.get` | read_only |
| `add_notes(clip, notes: list[Note], replace: Literal["none","all","range"]="none")` | `notes.add` | `Note`는 pydantic 모델(범위 검증은 서버에서 먼저). `model_dump(exclude_none=True)`로 보낸다 |
| `modify_notes(clip, notes: list[NoteMod])` | `notes.modify` | |
| `remove_notes(clip, ids?, pitch_from=0, pitch_to=127, start?, end?)` | `notes.remove` | destructive, batch 불가 |
| `lom_get(path, props?)` / `lom_describe(path)` / `lom_children(path, prop?, offset=0, limit=128)` | `lom.get/describe/children` | read_only |
| `lom_set(path, prop, value: bool\|int\|float\|str)` / `lom_call(path, method, args: list=[])` | `lom.set` / `lom.call` | batch 불가. 설명에 "먼저 lom_describe로 확인" |
| `batch(ops: list[BatchOp], stop_on_error=True)` | `batch` | `BatchOp = {"tool": str, "params": dict}`. 서버가 `tool`을 `TOOLS[tool].method`로 바꾸고 `batchable`이 아니면 보내기 전에 `ToolError`. 결과의 `results[i]`도 도구 이름 기준 |

도구 33개. 설명(docstring) 규칙: 3줄 이내. 첫 줄은 동작, 둘째 줄은 단위·범위(beats, raw 0~1, dB, color_index 0~69), 셋째 줄은 되돌리기·부작용("Returns the object re-read after the change", "Destructive: …", "One request = one undo step; use `batch` to make several changes undoable at once"). `batch` 설명에는 5절의 두 문장과 `$N.field` 참조 예시를 넣는다.

## 9. Claude Code 연결

### 9.1 `.mcp.json`

```json
{"mcpServers": {"ableton": {"type": "stdio", "command": "uv",
  "args": ["run", "--directory", "mcp_server", "ableton-cc-mcp"]}}}
```
Claude Code는 프로젝트 루트를 cwd로 서버를 띄우므로 상대 경로로 충분하다. 다른 cwd에서 쓰려면 절대 경로로 바꾼다고 `CLAUDE.md`에 적는다. 서버 이름이 `ableton`이므로 도구 이름은 `mcp__ableton__<tool>`이다.

### 9.2 `.claude/settings.json` `permissions.ask`

`mcp__ableton__delete_track`, `mcp__ableton__delete_scene`, `mcp__ableton__delete_clip`, `mcp__ableton__remove_notes`, `mcp__ableton__lom_set`, `mcp__ableton__lom_call`. `batch`는 넣지 않는다. 대신 서버가 위 도구들을 batch에서 거부하므로 ask를 우회할 수 없다. `add_notes(replace="all")`는 클립 안의 내용 교체이고 undo 한 번으로 돌아가므로 ask에 넣지 않는다.

### 9.3 `CLAUDE.md` 추가(Ableton 조작 규칙, 10줄 이내)

1. 세트를 건드리기 전에 `get_session_overview`를 한 번 본다. 자세한 값은 `get_track`/`get_clip`으로.
2. 연관된 변경 여러 개는 `batch` 하나로 보낸다. 쓰기 요청 하나(batch 포함)가 undo 한 단계다. `transport undo`는 직전 쓰기 요청 하나를 되돌린다. 사용자가 그 사이에 Live에서 편집했으면 그 편집이 먼저 되돌아가므로, undo는 사용자가 원할 때만 쓴다.
3. 시간·길이는 beats(4/4에서 1마디 = 4.0). 볼륨은 `volume_db`, 팬은 -1~1.
4. 쓰기 도구는 바뀐 뒤 값을 돌려준다. 그 값을 확인하고 다음으로 간다. 의심스러우면 `get_*`로 다시 읽는다.
5. 전용 도구가 없으면 `lom_describe`로 확인한 뒤 `lom_get/lom_set/lom_call`을 쓴다. 안 되는 일(저장, 익스포트, freeze, 그룹 만들기)은 사용자에게 넘긴다.
6. 트랙·씬·클립·노트 삭제는 사용자가 허락한 것만 한다.
검증 명령에 `cd mcp_server && uv run pytest`, `uv run --python 3.11 scripts/smoke_live.py`를 추가한다. `install.sh` 끝에 `(cd "$ROOT/mcp_server" && uv sync)`를 넣어 첫 실행을 빠르게 한다.

## 10. 테스트

### 10.1 오프라인(`remote_script/tests/`, unittest, Live 없음)

- `fake_live.py`: 기존 테스트의 stub을 옮겨 확장한다. `FakeSong(tracks, return_tracks, master_track, scenes, view, tempo, …, create_midi_track/create_audio_track/create_scene/delete_*/duplicate_*/undo)`, `FakeTrack(name, clip_slots, arrangement_clips, devices, mixer_device, has_midi_input, canonical_parent)`, `FakeClipSlot(create_clip/delete_clip/fire)`, `FakeClip(notes 저장. get_all_notes_extended/get_notes_extended/add_new_notes(id 발급)/get_notes_by_id/apply_note_modifications/remove_notes_by_id/remove_notes_extended, loop_*)`, `FakeMidiNote(note_id, pitch, start_time, duration, velocity, mute, probability, velocity_deviation, release_velocity)`, `FakeDeviceParameter(value, min, max, str_for_value → "%.1f dB")`, `FakeMixerDevice(volume, panning, sends)`, `FakeScene`, `FakeDevice(class_name, parameters)`. 클래스의 `__module__`을 `"Live.Fake"`로 바꿔 `is_lom_object`가 참이 되게 한다. `Live.Clip.MidiNoteSpecification`은 kwargs를 속성으로 저장하는 클래스. 읽기 전용 속성은 `property`로 만들어 `settable` 판정을 테스트한다.
- `test_lom_path.py`(소켓 없이 직접 호출): parse/format 왕복, 잘못된 토큰(`_x`, `tracks a`, `tempo 0`, `add_tempo_listener`) 거부, `resolve`의 오류 메시지 3종, `path_of` 왕복(track, return track, master, scene, slot, session clip, arrangement clip, device, parameter, mixer volume), `to_json`의 벡터 512 절단·enum·note dict.
- `test_handlers_offline.py`(기존 테스트처럼 실제 소켓·큐로): `session.overview` 모양과 키 생략 규칙, `tracks.create`→`tracks.set volume_db=-6`→text `"-6.0 dB"`, `clips.create_session`+`notes.add`(replace all 포함)+`notes.get` 정렬·기본값 생략, `notes.modify`, `notes.remove`, `clips.set` loop 순서 규칙(FakeClip이 `loop_end <= loop_start` 대입 시 예외를 던지게 해 순서를 검증), `batch`의 `$0.path` 참조·`stop_on_error`·non-batchable 거부·중첩 batch 거부, `lom.call` 허용 목록 거부(`_private`, `add_tempo_listener`, 인자 수 불일치) 및 `obj`/`notes` 인자 변환, `lom.set`에 경로 문자열로 객체 대입, `lom.describe`의 `settable`, 타임아웃 메타가 `register`로 들어가는지(`METHOD_TIMEOUTS` override 우선), dispatcher의 undo bracket(`phase-1-undo.md` 5절 (a)~(h): 쓰기 job은 begin → 다음 drain 첫머리 end, 읽기 job은 호출 없음, 쓰기 job 뒤 drain 종료, `close()`가 pending end를 닫음).
- 기존 `test_bridge_offline.py`는 import만 `fake_live`로 바꾸고 통과를 유지한다.

### 10.2 MCP 서버(`mcp_server/tests/`, pytest + anyio)

- `fake_bridge.py`: 스레드에서 도는 줄 단위 JSON-RPC TCP 서버. `auth` 검사, `handler(method, params)`를 호출해 결과 또는 `BridgeError`를 응답, 받은 요청을 `requests` 목록에 기록, `stop()`/`restart()`.
- `conftest.py`: 임시 토큰 파일, 빈 포트, `fake_bridge`, `create_server(port, token_path)`로 만든 서버와 `Client(server)` fixture.
- `test_bridge_client.py`: 지연 연결·auth 순서, 보내기 실패 시 1회 재연결, 응답 대기 중 끊김은 재시도 없이 예외, 타임아웃 예외, 에러 코드 매핑.
- `test_tools.py`: `TOOLS` 표를 돌며 도구마다 샘플 인자로 호출해 fake가 받은 `method`와 `params`가 표·인자와 같은지(None 제거 포함), `add_notes`의 pitch 128이 bridge에 가기 전에 `is_error`, `batch`가 `delete_track`을 거부, `batch`의 `tool`→`method` 변환, bridge 에러가 `is_error`와 `[code]` 텍스트로 보이는지, bridge가 꺼져 있을 때 메시지에 "Live"가 들어가는지, `list_tools`의 도구 수 33과 destructive 주석.

### 10.3 Live smoke `scripts/smoke_live.py`

PEP 723(의존성 없음), `scripts/bridge_rpc.py` 사용. 임시 이름은 모두 `CC_SMOKE_*`. 실패해도 `finally`에서 정리한다. 각 단계는 `[pass|fail|skip] 이름 — 근거`를 출력하고, 실패가 하나라도 있으면 종료 코드 1. **각 단계는 별도 요청(별도 tick)**으로 보낸다.

1. `ping` → `n_tracks0`, `session.get` → `n_scenes0`(`session.overview.counts`), tempo·scale 원값 저장. `bridge.undo_mode`가 `deferred_end`인지 확인(아니면 fail).
2. `tracks.create midi name=CC_SMOKE_MIDI` → `tracks.get`: `kind == "midi"`, `name` 일치, `path`가 `live_set tracks N`.
3. `tracks.set mute=true volume_db=-6 pan=-0.25 color_index=5` → `volume.text == "-6.0 dB"`, `mute`, `color_index`; `mute=false`로 복원.
4. `clips.create_session slot=0 length_beats=16 name=CC_SMOKE_CLIP` → `path == "live_set tracks N clip_slots 0 clip"`(3.2 미검증 확인). `notes.add` C minor 4마디(마디마다 C3·E♭3·G3 = 48·51·55, duration 4.0, 12개; 하나는 `probability=0.5`) → `added == 12`; `notes.get` → `count == 12`, probability 반영.
5. `notes.modify` 첫 id `pitch+12` → 읽어서 확인; `notes.remove ids=[그 id]` → `count == 11`.
6. `clips.set looping=true loop_start=4 loop_end=8` → `loop == [4, 8]`; `loop_start=0 loop_end=16`으로 복원 (11절 loop setter 검증).
7. `clips.create_arrangement start_beats=0 length_beats=8` → `is_arrangement`; `clips.duplicate_to_arrangement`(세션 클립, `start_beats=16`) → `tracks.get.arrangement_clips` 2개, 하나의 `start_time == 16`; `clips.delete`로 arrangement 클립 하나 삭제 → 1개 (`Track.delete_clip` 검증).
8. `clips.fire slot=... fire` → 0.3초 뒤 `clips.get`의 `is_playing or is_triggered`; `clips.fire stop`; `session.transport stop`.
9. `scenes.create name=CC_SMOKE_SCENE` → scenes +1; `scenes.duplicate` → +2, `i+1` 이름 확인; `scenes.fire` → `is_playing` 기록 후 `transport stop`; 둘 다 `scenes.delete`.
10. `tracks.duplicate` → tracks +1, `N+1` 이름이 `CC_SMOKE_MIDI`로 시작; `tracks.delete N+1`.
11. `batch`: batch 전 트랙 이름 목록 전체를 `before`로 저장. `[tracks.create audio name=CC_SMOKE_AUDIO, tracks.set track="$0.path" name=CC_SMOKE_AUDIO2 volume_db=-6, tracks.set track="live_set tracks 999" mute=true]` → `results[0..1].ok == true`, `results[2].ok == false`, `failed_at == 2`, 이름 목록이 `before + [CC_SMOKE_AUDIO2]`(`$0.path` 참조와 stop-on-error 확인). **그다음 요청으로 `session.transport undo` 한 번 → 이름 목록이 `before`와 같음**(batch 하나 = undo 한 단계. 덜 되돌아가도, 10단계 복제본이 돌아오는 등 더 되돌아가도 fail). `CC_SMOKE_AUDIO2`가 남아 있으면 그 볼륨을 근거에 찍고 정리에서 지운다.
12. `session.set tempo=+1` → 읽고 복원; `root_note`, `scale_name="Minor"` → 복원; `metronome`, `loop`, `loop_start=0 loop_length=8`, `record_mode` 각각 토글 → 읽고 복원(실패는 개별 fail).
13. `lom.describe live_set` → `tempo.settable`, `is_playing.settable`; `lom.get live_set tracks N props=[name,mute]`; `lom.set live_set view selected_track value="live_set tracks N"` → `session.get.selected.track.path`; `lom.call live_set tracks N clip_slots 1 create_clip [4.0]` → 슬롯에 클립; `lom.call` 거부 2종(`_private`, `add_tempo_listener`) → `-32602`.
14. `tracks.create return name=CC_SMOKE_RET` → `return_tracks` +1 → `tracks.delete`.
15. 정리: `CC_SMOKE_`로 시작하는 트랙·return 트랙·씬 삭제, tempo·scale·selected 복원. 마지막 `ping`·overview로 `n_tracks0`, `n_scenes0`과 같은지 확인(다르면 fail).

## 11. 미검증 API와 검증 방법

| 항목 | 쓰는 곳 | 검증 | 실패 시 |
|---|---|---|---|
| `create_return_track()` 인자·반환 | `tracks.create return` | smoke 14 | 반환값 대신 `return_tracks[-1]` 사용(이미 그렇게 설계) |
| `duplicate_track/duplicate_scene/create_scene` 반환값 | `tracks.duplicate`, `scenes.*` | smoke 9·10 | 인덱스로 찾음(이미 그렇게 설계) |
| Clip `loop_start/loop_end/start_marker/end_marker/looping` setter와 순서 | `clips.set` | smoke 6 | 순서 규칙 조정, 안 되면 `clips.set`에서 제외하고 `lom_set` 안내 |
| `Track.delete_clip(clip)` | `clips.delete`(arrangement) | smoke 7 | arrangement 삭제를 `lom_call` 전용으로 |
| `duplicate_clip_to_arrangement` 반환·`start_time` | `clips.duplicate_to_arrangement` | smoke 7 | `arrangement_clips` 검색 fallback |
| `metronome/record_mode/loop/loop_start/loop_length/current_song_time/selected_scene/scale_name` 쓰기 | `session.set` | smoke 12·13 | 안 되는 키 제거 |
| `remove_notes_by_id`, `get_notes_by_id`+`apply_note_modifications`, `MidiNoteSpecification`의 `probability` 등 kwargs | `notes.*` | smoke 4·5 | `get_all_notes_extended` 기반 fallback |
| `Scene.fire`, `ClipSlot.fire`가 스크립트에서 transport 시작 | `scenes.fire`, `clips.fire` | smoke 8·9 | 결과에 `song_playing`만 보고하고 설명에 적음 |
| Session Clip의 `canonical_parent` | `path_of` | smoke 4 | 3.2의 두 경우 처리 |
| Boost property `fset`로 settable 판정, enum `.name` | `lom.describe`, `to_json` | smoke 13 | `settable` 제거 / `int(v)` |
| `color_index` 쓰기, `name` 쓰기(scene·clip) | `tracks.set`, `scenes.set`, `clips.set` | smoke 3·9 | — |
| undo bracket 안의 `duplicate_track`(자기 단계를 만듦), 연결 둘의 같은 tick 쓰기, 사용자 GUI 편집과의 분리 | dispatcher `drain` | `scripts/undo_experiments.py` s6~s8, 수동 확인 | `phase-1-undo.md` 4절 |

## 12. Phase 1 완료 기준

1. `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v` 전부 통과(기존 + 신규).
2. `cd mcp_server && uv run pytest` 전부 통과. `uv run mcp dev src/ableton_cc/server.py`에서 도구 33개가 보인다.
3. `uv run --python 3.11 scripts/smoke_live.py`가 빈 세트에서 fail 0으로 끝나고 전후 트랙·씬 수가 같다. `uv run --python 3.11 scripts/undo_experiments.py`의 `deferred_end` 시나리오가 전부 `ok_bracketed: true`다. 11절 항목 중 실패한 것은 `api-findings.md` manual notes에 적고 해당 도구를 뺐다.
4. `claude mcp list`에서 `ableton`이 connected이고, Claude Code 세션(`scripts/produce.sh`)에서 **"4마디 MIDI 클립에 C 마이너 코드 넣어줘"**가 end-to-end로 된다. 기대 흐름: `get_session_overview` → `batch([create_track midi, create_session_clip "$0.path" slot 0 length 16, add_notes "$1.path" 12개])` → 결과 확인. Live에서 Cmd+Z 한 번에 트랙까지 사라진다(사용자가 확인).
5. `delete_track`을 부르면 Claude Code가 허락을 묻는다(`permissions.ask` 동작 확인).
6. Live를 재시작하고 세트를 새로 열어도 핫 리로드 후 `bridge_status`가 `0.2.0`을 돌려준다.
