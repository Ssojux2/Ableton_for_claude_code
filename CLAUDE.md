# Ableton_CC

Claude Code가 Ableton Live 12 Suite를 제어하게 하는 프로젝트다(12.4.6에서 개발, 12.4.7에서도 확인). 전체 기획은 `docs/PLAN.md`에 있다.

## 구성

- `remote_script/ClaudeBridge/`: Live 안에서 도는 Remote Script(Python 3.11, 표준 라이브러리만 사용). TCP JSON-RPC로 127.0.0.1:9890에서 요청을 받는다.
- `mcp_server/`: Claude Code용 MCP 서버(`ableton`, mcp 2.x, stdio). 도구 56개. `.mcp.json`에 등록돼 있다.
- `scripts/`: 설치(`install.sh`), 확인(`probe_live.py`, `smoke_*.py`), 카탈로그 생성, Ableton 작업 세션 실행(`produce.sh`).
- `.claude/`: 에이전트(`fable-planner`, `fable-escalation`, `session-auditor`), 스킬 7개(`skills/<name>/SKILL.md`), 설정.
- `m4l/`: M4L 장치. AV 트랙(`docs/design/av-1.md`)과 Live 채팅 패널 `ClaudePanel/`(`docs/design/phase-5.md`, 설치·확인은 `docs/panel-setup.md`). 패널의 `Update` 버튼은 레포를 `origin`의 `main`까지 올리고 패널을 다시 시작한다(`docs/design/panel-update.md`). `ClaudeMIDI/`는 장치 파라미터를 MIDI 메시지(CC, Program Change, Pitch Bend, Pressure)로 내보내는 MIDI 이펙트다(`docs/design/phase-7.md` 3.2절). `m4l/gen/build.py`가 `m4l/spec/*.py`, `js/*.js`, `params.json`으로 `.amxd`를 생성한다. 생성된 `.amxd`를 Max에서 저장하지 않는다. 설치·확인은 `docs/av-setup.md`.
- `catalog/`: 장치 카탈로그(`devices.json`. 이름 목록은 Live의 브라우저에서 얻는다)와 공개용 브라우저 인덱스(`browser_index.json`. User Library는 이 프로젝트가 설치하는 장치만 있고 플러그인 목록은 없다). Live에서 생성한다. 거르지 않은 인덱스는 레포 밖 `~/.config/ableton-cc/browser_index.json`에 쓰고, 있으면 그것이 먼저 읽힌다.
- `docs/`: 기획(`PLAN.md`), Phase별 설계(`design/`), API 확인 결과(`api-findings.md`), 에스컬레이션(`escalations/`).
- `.claude-plugin/`, `agents/`, `hooks/`, `skills/setup/`, `README.md`(영어), `README.ko.md`, `README.ja.md`: 이 레포를 Claude Code 플러그인 `ableton-cc`로 쓰기 위한 파일(`docs/design/plugin.md`). `agents/session-auditor.md`는 `.claude/agents/session-auditor.md`의 사본이므로 직접 고치지 않는다.

## 모델 역할

- **구현:** 이 폴더의 기본 모델은 Opus 5.6, effort high다. 코드 작성, 테스트, 디버깅을 맡는다.
- **계획:** 각 Phase는 시작할 때 `fable-planner`가 `docs/design/phase-N.md`를 쓰고, 그 설계대로 구현한다. 설계와 실제 API 동작이 다르면 `docs/api-findings.md`에 적는다. 설계 자체를 바꿔야 하면 planner에게 돌려보낸다.
- **에스컬레이션:** 아래 중 하나에 해당하면 혼자 더 시도하지 말고, `docs/escalations/NNN-제목.md`(증상, 재현 방법, 시도한 수정과 결과, 로그와 관련 파일)를 쓴 뒤 `fable-escalation`에게 넘긴다.
  - 근거를 갖고 3번 고쳐 봤는데도 실패할 때
  - Live가 멈추거나 크래시하는데 원인을 모를 때
  - 문서와 실제 API 동작이 다를 때
  - 여러 층에 걸친 설계를 바꿔야 할 때
- **Ableton 조작:** Ableton을 실제로 조작하는 작업 세션도 Opus 5.6(effort high)로 한다. `scripts/produce.sh`로 연다.
- **세트 점검:** `session-auditor`(Sonnet 5.6, 읽기 전용 도구만)가 세트 상태를 정리해 보고한다.

## 규칙

- 범위는 공식 Live API(Live Object Model)로 되는 것만이다. UI 자동화(키 입력, 클릭)와 `.als` 파일 직접 편집은 하지 않는다.
- Remote Script에는 eval처럼 임의 코드를 실행하는 기능을 넣지 않는다. 접속은 127.0.0.1에서만 받고 토큰으로 인증한다.
- LOM 호출은 Live 메인 스레드에서만 한다.
- Live 안에서 확인해야 하는 단계(Live 재시작, Control Surface 선택, 소리 확인)는 사용자가 직접 한다. 끝냈다고 하기 전에 무엇을 확인하지 못했는지 밝힌다.
- Live 로그는 버전마다 폴더가 다르다(`~/Library/Preferences/Ableton/Live 12.x.y/Log.txt`). 최신 경로는 `bash scripts/live_log.sh`가 알려준다. Live를 업데이트하면 Control Surface 선택을 다시 확인한다.
- 레포는 공개다. Live의 브라우저에서 읽은 User Library 항목, 플러그인 목록, 사용자의 파일 이름을 레포의 파일(카탈로그, 문서, 테스트)과 커밋 메시지에 쓰지 않는다.
- 패널의 `Update` 버튼은 사용자의 클릭으로만 시작한다. 도구, `live.*` 파라미터, `receive` 상자, 채팅 창 메시지로 시작하는 길을 만들지 않는다. 버튼은 고정된 명령만 셸 없이 실행하고, `reset`·`stash`·브랜치 전환을 하지 않는다.

## Ableton 조작 규칙 (MCP 도구 `mcp__ableton__*`)

1. 먼저 `get_session_overview`를 본다. 세트 정리·전후 비교는 `session-auditor`에 맡기고, 작은 세트는 직접 본다.
2. 연관 변경은 `batch` 하나로 보낸다. 쓰기 요청 하나(batch 포함)가 undo 한 단계다. **예외:** `load_browser_item`, `duplicate_track`, `duplicate_scene`은 batch 안에서도 단계를 따로 만든다. 끝 보고에 "Cmd+Z n번"을 적는다. `transport undo`는 사용자가 원할 때만 쓴다.
3. 단위는 beats(1마디 = 4.0), `volume_db`, pan −1~1, MIDI 60 = C3이다. 미터는 raw 0~1이고 dB가 아니다.
4. 쓰기 도구는 바뀐 값을 돌려준다. 확인하고 다음으로 간다. 의심되면 `get_*`로 다시 읽는다.
5. 전용 도구가 없으면 `lom_describe` → `lom_get/set/call` 순서로 쓴다. 저장·익스포트·freeze·그룹·드럼 패드에 샘플 넣기는 사용자에게 넘긴다.
6. 삭제(`delete_*`, `remove_notes`)는 허락받은 것만 한다(`permissions.ask`).
7. 자동화는 Session 클립 엔벨로프만 쓴다(Arrangement 클립 엔벨로프와 자동화 녹음은 안 한다). `set_automation`은 t=0을 첫 포인트 값에 맞춘다(`align_start`). 마지막 포인트는 클립 길이보다 앞에 둔다(길이와 같으면 0.25박 앞으로 옮겨진다).
8. 레벨을 바꾼 뒤에는 2초 기다려 `get_meters samples=10 interval_ms=300`으로 다시 재고 `avg`를 비교한다.
9. 스킬 색인(경로는 `.claude/skills/<name>/SKILL.md`):
   - 절차: `beat-sketch`(아이디어→루프), `mix-check`(미터→조정→재측정), `arrange-song`(Session→Arrangement)
   - 지식: `ableton-compose`(템플릿·이론), `ableton-sound-design`(레시피·`set_device` 형식), `ableton-instruments`(장치별 파라미터 문서: 악기, 오디오 이펙트, MIDI 이펙트), `ableton-mix`(게인·EQ·컴프 가이드)
10. 장치(악기, 오디오 이펙트, MIDI 이펙트)의 파라미터를 쓰기 전에 그 장치의 문서가 있는지 본다(`device_catalog`의 `guides`, 또는 장치 결과의 `guide`·`chain_guides`). Live의 브라우저에 있는 내장 악기와 이펙트에는 문서가 있다. 있으면 `device_catalog guide="<이름>"`으로 읽고 나서 쓴다. 같은 세션에서 이미 읽은 장치는 다시 읽지 않는다. 장치를 싣고 바로 `set_device`를 하는 `batch`도 문서를 먼저 읽고 보낸다. 문서가 없는 장치(문서가 없는 플러그인, 사용자의 M4L 장치, 옛 장치)는 `device_catalog device="<이름>"`이나 `get_device`에 나온 이름을 쓴다. 문서의 `싣기` 줄이 `load_browser_item`인 장치(Max for Live 장치 등)는 `insert_device`로 싣지 않는다. 플러그인은 문서의 Configure 목록에 있는 이름이 `get_device`에 없으면 쓰지 않고 사용자에게 Configure를 부탁한다.
11. Session 클립이나 씬을 실행한 트랙은 그 뒤 Arrangement를 재생하지 않는다(Live의 Back to Arrangement 버튼이 켜진 상태다. 결과의 `arrangement_overridden`이 true다). Arrangement를 들려주기 전에 `set_session_state back_to_arrangement=true`를 부르고 결과의 `arrangement_overridden`이 false인지 본다. 이 호출은 재생 중인 Session 클립을 멈춘다. 사용자가 Session을 듣고 있으면 먼저 묻는다. 화면도 바꾸려면 `view="arrangement"`를 함께 준다. `view`가 오류를 내면 `back_to_arrangement=true`만 다시 보낸다. `lom_set`으로 하지 않는다.

## 검증 명령

- 오프라인 테스트(Live 없이): `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v`
- 설치: `bash scripts/install.sh` (Remote Script symlink와 `~/.config/ableton-cc/token` 생성)
- MCP 서버 테스트: `cd mcp_server && uv run pytest`
- M4L 장치: `uv run --python 3.11 m4l/gen/build.py` → `uv run --python 3.11 --with pytest pytest m4l/tests`, `node --test m4l/AVRender/js/ m4l/AVSend/js/ m4l/ClaudePanel/js/ m4l/ClaudeMIDI/js/`
- 패널 에이전트: `npm --prefix m4l/ClaudePanel/agent run build`, `npm --prefix m4l/ClaudePanel/agent test`. MCP HTTP 모드는 `bash scripts/panel_server.sh`(127.0.0.1:8765, bridge 토큰 인증)
- Live 연결 확인: `uv run --python 3.11 scripts/probe_live.py` → `docs/api-findings.md`, `docs/probe-results.json`
- Live smoke(빈 세트에서): `uv run --python 3.11 scripts/smoke_live.py`, `scripts/smoke_compose.py`, `scripts/smoke_sound.py`
- Phase 7 확인(빈 세트에서): `uv run --python 3.11 scripts/smoke_ext.py --yes`(bridge를 직접 부른다), `uv run --project mcp_server python scripts/smoke_mcp.py --yes`(MCP 도구로 부른다)
- 카탈로그 생성(Live 열린 상태): `uv run --python 3.11 scripts/dump_device_catalog.py --yes` → `catalog/devices.json`. `scripts/build_browser_index.py`는 로컬 인덱스(`~/.config/ableton-cc/browser_index.json`)를 만든다. 레포의 `catalog/browser_index.json`은 `--public`으로만 만든다(개인 항목을 거른다).
- 장치 문서 확인(빈 세트에서): `uv run --python 3.11 scripts/smoke_guides.py --yes`
- Remote Script 코드를 바꾼 뒤에는 Live에서 새 세트를 열면 다시 읽힌다(`config.py`는 Live 재시작 필요).
- 플러그인: `claude plugin validate .`(`--strict`는 쓰지 않는다. 루트 `CLAUDE.md` 경고 때문에 실패한다), `cd mcp_server && uv run pytest tests/test_plugin.py`
