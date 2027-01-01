# Ableton_CC — Claude Code로 Ableton Live 12를 제어하는 프로젝트 기획

## Context

- **목표:** Claude Code에서 Opus 5.6(`claude-opus-5-6`, effort high)가 Ableton Live를 직접 다룬다. 작곡·편곡과 사운드 디자인·믹싱 작업을 대화로 시킬 수 있어야 한다. 나중에는 Live 안에 채팅 장치를 둬서 같은 일을 Live 화면에서도 하게 한다.
- **환경:**
  - Ableton Live **12 Suite**(12.4.6에서 개발, 2026-10-26에 12.4.7로 업데이트)이고 Max for Live가 들어 있다. Remote Script는 Python 3.11.6에서 돈다.
  - macOS이고 `uv`와 `node`가 있다.
  - 작업 폴더 `/Users/ssojux2/Working/Ableton_CC`는 비어 있다(git 없음).
- **사용자가 정한 것:**
  - 범위는 **공식 API(Live Object Model)로 되는 것만** 한다. 키 입력 같은 UI 자동화는 쓰지 않는다.
  - 기존 오픈소스는 참고만 하고 **새로 설계**한다.
  - Ableton 조작은 **Claude Code와 Live 안 채팅 장치 두 곳**에서 한다. 조작 모델은 **Opus 5.6(effort high)**다(2026-10-22 변경, 처음 기획은 Fable 5.1. 2027-01-01에 Opus 5.6, Sonnet 5.6, Fable 5.2로 올렸다).
  - **개발 모델:** 코드 구현은 **Opus 5.6(effort high)**가 한다. Fable 5.2은 **계획**과 **Opus가 풀지 못한 문제**만 맡는다(아래 "개발 방식" 참고).
- **기존 프로젝트에서 배울 점:**
  - ahujasid/ableton-mcp(도구 37개)와 AbletonOSC는 Arrangement·자동화·브라우저 지원이 약하다.
  - livebridge-ableton-mcp는 "API로 안 되는 것" 목록이 가장 잘 정리돼 있다. 다만 `live_eval_python`이 기본으로 켜져 있어 보안상 위험하다.
  - Live 12에서 새로 쓸 수 있는 API:
    - 12.1.10 `Track.create_midi_clip`: Arrangement에 MIDI 클립 만들기
    - 12.2 take lanes, `DeviceParameter.display_value`
    - 12.3 `Track.insert_device`, `RackDevice.insert_chain`
    - 12.4 `SimplerDevice.replace_sample`
- **API로 안 되는 것(이 프로젝트에서 하지 않음):**
  - 세트 저장, 오디오 익스포트, freeze/flatten, 트랙 그룹 만들기
  - 서드파티 플러그인 파라미터 중 Configure 목록 밖에 있는 것
  - AV 트랙의 `.amxd` 저장·freeze, 카메라 권한, 디스플레이 배치
  - 이런 작업이 필요하면 도구가 "사용자가 직접 할 단계"라고 분명히 알려준다.

## 아키텍처

```
Claude Code (Opus 5.6) ──stdio──┐ 
                                 ├─▶ MCP 서버 (Python, uv) ──TCP JSON-RPC(127.0.0.1, 토큰)──▶ ClaudeBridge Remote Script ──▶ Live Object Model
Live 패널 (M4L, Opus 5.6) ─HTTP─┘         └ theory/ 작곡 헬퍼, 장치 카탈로그, 브라우저 인덱스
```

**1. ClaudeBridge Remote Script** (`remote_script/ClaudeBridge/`, Python 3.11, 표준 라이브러리만)
- `ControlSurface`를 상속하고, 백그라운드 스레드에서 소켓으로 요청을 받는다.
  - LOM 호출은 반드시 메인 스레드에서 해야 한다. 그래서 요청을 큐에 넣고, `update_display`(약 100ms마다)와 `schedule_message` 때 꺼내 실행한다.
- 프로토콜:
  - 줄 단위 JSON-RPC 2.0을 쓰고, `127.0.0.1:9890`만 연다.
  - 접속할 때 `~/.config/ableton-cc/token`에 있는 토큰을 확인한다.
  - 여러 클라이언트가 동시에 붙을 수 있다.
- `batch` 메서드와 undo:
  - 여러 작업을 한 번에 받아 job 하나(같은 tick)에서 실행한다.
  - dispatcher가 모든 쓰기 job을 `begin_undo_step`/`end_undo_step`로 감싼다(end는 다음 tick. Live는 스크립트의 undo 단계를 스스로 닫지 않는다). 그래서 쓰기 요청 하나 = undo 한 단계, batch 하나 = Cmd+Z 한 번이다. 상세: `docs/design/phase-1-undo.md`.
- 범용 LOM 접근:
  - `lom.get / set / call / children / describe`를 둔다.
  - 경로는 Max LOM 문법을 쓴다(예: `live_set tracks 0 devices 1 parameters 3`).
  - 호출할 수 있는 메서드는 허용 목록에 있는 것만이다. `_`로 시작하는 이름은 막고, **eval은 두지 않는다**.
- 이벤트 push:
  - 값을 관찰할 수 있는 속성(재생 상태, 선택된 트랙, 템포)에 listener를 건다.
  - 값이 바뀌면 `notify`로 클라이언트에 알린다.
- 설치: `scripts/install.sh`가 `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`에 symlink를 건다. 그다음 Live 환경설정의 Control Surface에서 ClaudeBridge를 고른다.

**2. MCP 서버** (`mcp_server/`, uv + 공식 `mcp` Python SDK의 FastMCP)
- 전송 방식은 두 가지다. Claude Code용 stdio(`.mcp.json`에 등록)와 패널용 streamable HTTP(`127.0.0.1:8765`)다. 플러그인으로 쓸 때는 `.claude-plugin/plugin.json`이 같은 stdio 서버를 `${CLAUDE_PLUGIN_ROOT}` 경로로 등록한다.
- 도구는 도메인별로 묶는다.
  - **session**
    - `get_session_overview`: 압축한 스냅샷. 템포, 박자, 스케일, 트랙·장치·씬·클립 요약이 들어간다.
    - `get_track_detail`
    - transport, 템포·박자·스케일 설정, undo/redo
  - **tracks/scenes**: 트랙 생성·삭제·복제(MIDI/Audio/Return), 이름·색, arm/solo/mute, 씬 생성·실행
  - **clips**
    - MIDI 클립 생성: Session 슬롯이나 Arrangement(`create_midi_clip`)
    - 노트 읽기·쓰기: `get_notes_extended`, `add_new_notes`, `apply_note_modifications`
    - 노트 변형: transpose, quantize, humanize, velocity curve
    - `duplicate_clip_to_arrangement`, 루프·마커 설정
    - 파일로 오디오 클립 만들기, warp marker
  - **compose**: `theory/` 모듈을 쓰는 작곡 헬퍼
    - 코드 진행을 노트로 바꾸고(로마 숫자와 보이싱 지정), 그리드 문자열로 드럼 패턴을, 코드를 따라가는 베이스라인을 만든다. 스케일 안에서 멜로디도 만든다.
    - 결과는 미리보기로 먼저 돌려주고, `commit=true`일 때만 클립에 쓴다.
  - **devices**
    - 브라우저: 검색(캐시한 인덱스 사용), 항목 로드(먼저 `view.selected_track`을 맞춘 뒤 `load_item`)
    - `insert_device`(Live 내장 장치만)
    - 파라미터: `display_value`와 범위를 포함해 읽고, 이름으로 쓴다(퍼지 매칭).
    - Rack: chain 조회, `insert_chain`, 드럼 패드
    - Simpler `replace_sample`, 장치 on/off·삭제
  - **mixer**: 볼륨, 팬, 센드, 입출력 라우팅, Return/Master, 미터값(`output_meter_*`), 믹서 스냅샷
  - **automation**
    - clip envelope: 생성, `insert_step`, clear
    - Arrangement 자동화는 실험 기능이다. automation record를 켜고 재생하면서 파라미터를 바꿔 녹음하는 방식이다.
  - **lom**: 위 도구로 안 되는 것을 위한 범용 get/set/call/describe. 전체 API를 쓸 수 있는 탈출구다.
- 장치 카탈로그:
  - `scripts/dump_device_catalog.py`가 임시 트랙에 내장 장치를 하나씩 `insert_device`해서 파라미터 이름·범위·표시값을 덤프한다.
  - 결과는 `catalog/devices.json`에 저장한다. 서버가 이름을 파라미터로 바꿀 때와 스킬이 참조할 때 쓴다.
- 쓰기 도구는 실행 후 값을 다시 읽어서 그 결과를 돌려준다. 그래서 모델이 바로 검증할 수 있다.

**3. Claude Code 층** (`.claude/`, `CLAUDE.md`)
- `.claude/settings.json`:
  - 이 폴더의 기본 모델은 개발용 **`claude-opus-5-6`, effort `high`**로 둔다(설정 키 이름은 Phase 0에서 확인).
  - Ableton을 조작하는 작업 세션도 Opus 5.6(effort high)로 연다. `scripts/produce.sh`(`claude --model claude-opus-5-6 --effort high`)로 시작한다.
  - 파괴적인 도구(트랙·장치 삭제, 노트 전체 삭제)는 `permissions.ask`에 넣는다.
- `CLAUDE.md` 작업 규칙:
  - 먼저 overview를 본다.
  - 여러 작업은 batch로 묶는다.
  - 시간 단위는 beat로 쓴다.
  - 쓴 뒤에는 읽어서 검증한다.
  - API로 안 되는 일은 사용자에게 넘긴다.
- 스킬:
  - `ableton-compose`: 화성, 장르별 템플릿, 곡 구조와 편곡 폼
  - `ableton-sound-design`: 카탈로그를 바탕으로 한 장치 레시피
  - `ableton-mix`: 게인 스테이징, 버스 구조, EQ·컴프 가이드, 미터 확인 순서
  - `ableton-lom-reference`: 범용 LOM 도구용 경로 치트시트
- 서브에이전트:
  - `session-auditor`: 읽기 전용이고 Sonnet 5.6로 돌린다. 세트를 분석해서 요약한다.
  - 판단이 필요한 작곡·믹싱 결정은 메인 세션(Opus 5.6)이 맡는다.
  - 개발용 `fable-planner`, `fable-escalation`은 아래 "개발 방식"에 정리했다.
- 플러그인 `ableton-cc` — 상세: `docs/design/plugin.md`
  - 레포 루트가 플러그인이다. 다른 폴더에서 연 세션에서도 같은 MCP 서버, 스킬, `session-auditor`를 쓴다. `.claude/`와 `.mcp.json`은 프로젝트 설정으로 그대로 둔다.
  - 플러그인에서 도구 이름은 `mcp__plugin_ableton-cc_ableton__<tool>`이다. 그래서 `session-auditor`는 접두사만 바꾼 사본(`agents/session-auditor.md`)을 싣는다.
  - 플러그인은 `permissions`를 실을 수 없다. 삭제 확인은 `hooks/hooks.json`의 `PreToolUse` hook이 맡는다. 목록은 `permissions.ask`와 같다(테스트로 묶음).
  - Remote Script 설치는 사용자가 `/ableton-cc:setup`으로 실행한다(`scripts/install.sh`를 그대로 부른다).
  - 개발용 에이전트, 모델 설정, `CLAUDE.md`는 플러그인에 실리지 않는다. 조작 규칙은 MCP 서버의 `INSTRUCTIONS`와 스킬로 전달된다.

**4. Live 패널** (`m4l/ClaudePanel/`, Max for Live) — 상세: `docs/design/phase-5.md`
- 구성:
  - 장치 `Claude Panel`(오디오 이펙트, 아무 트랙)은 AV 트랙과 같은 파이프라인으로 만든다(`m4l/spec/claude_panel.py` → `m4l/gen/build.py`가 `.amxd` 생성, Max에서 저장하지 않음). Live 파라미터는 없다.
  - `node.script`가 TypeScript 에이전트를 실행한다. esbuild가 SDK·UI HTML·스킬까지 `dist/agent.js` 한 파일로 번들하므로 장치 폴더에 `node_modules`가 없다.
  - 채팅 UI는 HTML 한 파일이다. node.script가 127.0.0.1 임시 포트로 서빙하고 `jweb`(subpatcher 플로팅 창, 안 되면 기본 브라우저)이 연다. jweb ↔ node.script는 WebSocket(URL nonce)으로 통신하고, Max 메시지로는 URL·상태·비용 숫자만 오간다.
  - `@anthropic-ai/sdk`와 `@modelcontextprotocol/sdk` 클라이언트를 쓴다. MCP 서버에 HTTP(127.0.0.1:8765, bridge 토큰을 Bearer로)로 붙어서 MCP 도구를 Claude 도구 정의로 바꾼다. 그래서 도구는 MCP 서버 한 곳에서만 정의한다. HTTP 서버는 패널이 없으면 띄우고(`--exit-with-stdin`) 장치가 사라지면 함께 끝난다.
- 모델 API 규칙(구현할 때 claude-api 스킬의 `typescript/` 문서를 읽고 맞춘다. 기본 모델 Opus 5.6는 effort 기본값이 `medium`이므로 `high`를 명시한다):
  - `thinking`은 보내지 않는다(끌 수 없다). 깊이는 `output_config.effort`로만 조절한다(기본 `high`, `ABLETON_CC_EFFORT`).
  - 응답은 streaming으로 받고 `finalMessage()`로 마무리한다.
  - 강제 `tool_choice`는 쓰면 400이 난다. `auto`만 쓴다(`strict`는 pydantic 스키마와 맞는지 확인 전까지 쓰지 않는다).
  - `stop_reason`(`refusal`, `max_tokens`, `pause_turn`)을 내용보다 먼저 본다. 기본으로 `fallbacks: "default"`와 `server-side-fallback-2026-07-01` 베타 헤더를 넣는다.
  - 대화 기록은 덧붙이기만 한다(preserved thinking 때문에 앞의 기록을 고치지 않고 thinking 블록을 그대로 돌려보낸다). 병렬 tool_use 결과는 user 메시지 하나에 넣고 실패는 `is_error`로 보낸다.
  - 프롬프트 캐시를 위해 tools와 system은 고정한다(도구 목록은 정렬, 마지막에 `cache_control`). 세션 스냅샷은 사용자 메시지 쪽에 붙인다.
  - 사용량은 모델 단가(Opus 5.6: 입력 $4, 출력 $20, 캐시 읽기 $0.20 / 1M 토큰)로 계산해 턴·세션 비용을 화면에 보여준다.
- 패널이 쓰는 모델은 설정값(`ABLETON_CC_MODEL`)으로 둔다. 기본은 `claude-opus-5-6`(effort high)다.
- API 키는 패널만 쓴다. Live 밖에서 Claude Code로 쓸 때는 API 키가 필요 없다. 패널은 선택 사항이다.
- 패널은 키를 환경 변수 `ANTHROPIC_API_KEY`, macOS Keychain(`security find-generic-password -s ableton-cc -w`), `~/.config/ableton-cc/env` 순서로 읽는다. 사용자는 키를 채팅 창의 키 설정에서 넣을 수 있고, 이때 키는 Keychain에 저장된다. 키는 장치를 다시 올리지 않고 바꿀 수 있다. 키는 `.amxd` 파일·Live 세트·레포·로그·대화 기록에 넣지 않는다. 채팅 창은 키를 받기만 하고 돌려받지 않는다(출처와 저장 여부만 본다). 상세는 `docs/design/phase-5.md` 10절이다.
- 안전은 `.claude/settings.json`을 따른다: 읽기 전용은 자유, 파괴 도구와 `lom_set`/`lom_call`(`m4l/ClaudePanel/policy.json`, 테스트로 settings `ask`와 묶음)은 패널의 확인 버튼을 눌러야 실행된다. 턴당 도구 반복 30회, Stop 버튼, 요청·도구 타임아웃.

## 레포 구조

```
Ableton_CC/
  remote_script/ClaudeBridge/{__init__.py, surface.py, server.py, dispatcher.py, lom_path.py, handlers/*.py}
  mcp_server/{pyproject.toml, src/ableton_cc/{server.py, bridge_client.py, tools/*.py, theory/*.py}, tests/}
  m4l/{gen/, spec/*.py, ClaudePanel/{Claude Panel.amxd, policy.json, ui/index.html, agent/{src/*.ts, test/}, dist/agent.js}, AVRender/, tests/}
  catalog/{devices.json, browser_index.json}
  scripts/{install.sh, produce.sh, dump_device_catalog.py, build_browser_index.py, smoke_live.py, smoke_compose.py, smoke_sound.py}
  .claude/{settings.json, skills/*, agents/{session-auditor, fable-planner, fable-escalation}.md}
  .claude-plugin/{plugin.json, marketplace.json}
  agents/session-auditor.md  hooks/hooks.json  skills/setup/SKILL.md
  docs/{PLAN.md, api-findings.md, design/{phase-N, av-1, plugin}.md, escalations/NNN-*.md}
  .mcp.json  CLAUDE.md  README.md
```

`.claude-plugin/`, 루트의 `agents/`·`hooks/`·`skills/`는 플러그인으로 쓸 때만 읽힌다. `agents/session-auditor.md`는 `.claude/agents/session-auditor.md`의 사본이다.

## 개발 방식 (모델 배치)

| 역할 | 모델 | 하는 일 |
|---|---|---|
| 구현 | **Opus 5.6, effort high** (메인 세션) | 코드 작성, 테스트, 디버깅, 리팩터링, 문서 갱신 |
| 계획 | **Fable 5.2** (`fable-planner` 서브에이전트) | 전체 기획(이 문서), 각 Phase 시작 때 상세 설계 |
| 에스컬레이션 | **Fable 5.2** (`fable-escalation` 서브에이전트) | Opus가 풀지 못한 문제의 원인 분석과 수정 |
| 단순 확인 | Sonnet 5.6 (`session-auditor` 등) | 읽기 전용 분석, 반복 검증 |

**Phase 진행 순서**
1. `fable-planner`가 그 Phase의 상세 설계를 `docs/design/phase-N.md`에 쓴다. 도구 목록, 인터페이스, 테스트 기준이 들어간다. 이 에이전트는 코드를 수정하지 않는다.
2. Opus 5.6(high)가 설계대로 구현하고 테스트를 통과시킨다.
3. 설계와 실제 API 동작이 다르면 Opus가 `docs/api-findings.md`에 기록하고 진행한다. 다만 설계 자체를 바꿔야 하면 1단계로 돌아간다.

**에스컬레이션 기준.** 아래 중 하나라도 해당하면 Opus는 혼자 더 시도하지 않고 Fable에게 넘긴다.
- 같은 문제를 근거를 갖고 **3번** 고쳐 봤는데도 실패한다.
- Live가 멈추거나 크래시하는데 원인을 모른다.
- 문서와 실제 API 동작이 어긋나서 우회 방법을 정해야 한다.
- 여러 층(Remote Script, MCP 서버, 패널)에 걸친 설계를 바꿔야 한다.

**넘기는 방법**
1. Opus가 `docs/escalations/NNN-제목.md`를 쓴다. 증상, 재현 방법, 시도한 수정과 결과, 관련 로그와 파일을 적는다.
2. `fable-escalation`을 부른다. 이 에이전트는 그 문제에 해당하는 파일만 고칠 수 있다.
3. Fable이 원인과 수정 내용을 같은 문서에 덧붙이고 테스트로 확인한다.
4. Opus가 결과를 검토하고 이어서 구현한다.

**에이전트 정의** (`.claude/agents/*.md` frontmatter)
- `fable-planner`: `model: fable`, `effort: high`. 읽기 도구와 `docs/design/`, `docs/PLAN.md` 쓰기만 허용한다.
- `fable-escalation`: `model: fable`, `effort: high`. 읽기·편집·Bash 도구를 쓸 수 있다. 프롬프트에 "에스컬레이션 문서에 적힌 문제만 고친다"는 범위를 적는다.
- frontmatter의 `model`/`effort` 키가 실제로 동작하는지는 Phase 0에서 확인한다.

## 단계별 계획

각 Phase는 위 "개발 방식"대로 진행한다. Fable 5.2이 설계하고, Opus 5.6(high)가 구현하고, 막히면 Fable에게 넘긴다.

**Phase 0. 확인 실험 (1–2일)**
개발 환경을 먼저 갖춘다.
- `.claude/settings.json`(Opus 5.6 high)
- `fable-planner`·`fable-escalation` 에이전트
- `scripts/produce.sh`
- 모델·effort 설정 키가 실제로 동작하는지 확인


12.4.6에서 다음이 실제로 되는지 확인하는 최소 Remote Script를 만든다.
- Python 3.11 동작
- `begin_undo_step`
- `insert_device`, `create_midi_clip`
- 브라우저 `load_item`
- `Song.move_device`
- clip `automation_envelope`/`insert_step`(Python 쪽에서만 있다고 알려진 API)

결과는 `docs/api-findings.md`에 기록한다. 안 되는 기능은 도구 목록에서 뺀다.

**Phase 1. Bridge·MCP 핵심 (≈1주)**
- 다음을 만든다.
  - 소켓, 메인 스레드 큐, 토큰, batch/undo, 범용 lom 도구
  - session·transport·tracks·scenes·clips·notes 도구
  - `.mcp.json`과 `install.sh`
- 완료 조건: Claude Code에서 "4마디 MIDI 클립에 C 마이너 코드 넣어줘"가 실제로 동작한다.

**Phase 2. 작곡·편곡 (≈1주)** — 상세: `docs/design/phase-2.md`
- `theory/` 모듈(MCP 서버, 순수 Python): 스케일, 코드·로마 숫자, 보이싱, 리듬 그리드, 베이스·멜로디 생성, humanize·transpose·quantize
- compose 도구 6개: `compose_chords/drums/bass/melody`(preview/commit, batch 안에서 `notes.add`로 펼침), `transform_notes`, `arrange_sections`. Remote Script는 바꾸지 않는다
- Session→Arrangement 배치(`duplicate_clip_to_arrangement` 기반). take lane은 `lom_call create_take_lane`로 충분해 전용 도구를 두지 않는다
- `ableton-compose` 스킬

**Phase 3. 사운드 디자인·믹싱 (≈1–1.5주)** — 상세: `docs/design/phase-3.md`
- Remote Script를 바꾼다(bridge 0.3.0): `devices.*`(get/set/insert/delete/move/insert_chain/set_chain/simpler_sample/dump), `browser.*`(list/find/load), `automation.*`(get/set/clear), `tracks.routing/set_routing/meters`, `session.mixer`
- 브라우저 인덱스는 `catalog/browser_index.json`(`scripts/build_browser_index.py`가 `browser.list`를 반복 호출). `browser_search`는 인덱스를 쓰고 없으면 `browser.find`로 Live에서 찾는다. 로드는 `selected_track`을 바꿨다가 되돌리고 `device_index`로 위치를 맞춘다
- 파라미터는 Remote Script가 이름으로 푼다(퍼지 매칭, 값은 raw·`text`·`db`·`norm`·`item`). `catalog/devices.json`(`scripts/dump_device_catalog.py`)은 모델·스킬이 이름을 미리 알기 위한 것
- MCP 도구 18개 추가(합계 56): browser 2, devices 9(`device_catalog` 포함), mixer 4, automation 3. `delete_device`만 `permissions.ask`에 추가
- 비목표: Arrangement 자동화 녹음, 드럼 패드에 샘플 넣기(hotswap). 드럼은 `drums` 루트의 킷 프리셋을 로드한다
- `ableton-sound-design`, `ableton-mix` 스킬; `scripts/smoke_sound.py`가 미검증 API마다 단계를 둔다(소리 확인 = 미터 > 0)
- 완료 조건: "Phase 2 로파이 트랙에 드럼킷·베이스·Rhodes 악기와 리버브 리턴을 걸어서 소리 나게 해줘"가 batch 하나로 되고 소리가 난다

**Phase 4. Claude Code 다듬기 (≈3일)** — 상세: `docs/design/phase-4.md`
- 새 도구는 없다(56개 유지). Remote Script 변경은 `handlers/automation.py` 하나(핫 리로드, `config.py` 변경 없음): `set_automation`이 새 엔벨로프를 만들기 전에 파라미터를 첫 포인트 값으로 맞추고(`align_start`, t=0 읽기 오류 해결), 클립 길이와 같은 마지막 포인트는 0.25 beat 앞으로 옮긴다(`warnings`). 미터 피크 홀드는 코드가 아니라 docstring·스킬·평가 측정으로 다룬다
- `session-auditor`(Sonnet 5.6, 읽기 전용 도구 16개만, 재생 안 함, 고정 보고 5절·600 토큰 이내). 메인 세션은 세트 정리 요청과 큰 작업 전후 비교에만 부른다
- 절차 스킬 3개: `beat-sketch`(아이디어→템포·키→작곡 batch→악기 batch→재생·미터→보고), `mix-check`(스냅샷→재생→미터→batch 조정→2초 뒤 재측정·`avg` 비교), `arrange-song`(Session→구조 표→`arrange_sections`→확인). 지식은 기존 `ableton-compose/sound-design/mix` 스킬을 참조한다
- `CLAUDE.md` 조작 규칙 9개(undo 분리 예외: `load_browser_item`·`duplicate_track/scene`, 스킬 색인), MCP `INSTRUCTIONS` 6줄, `settings.json`: 읽기 전용 도구 16개만 `permissions.allow`(사용자 결정, 설계의 49개 대신), 파괴 5개와 `lom_set/lom_call`을 `ask`(테스트로 고정)
- 평가: 사용자가 `produce.sh` 세션에서 프롬프트 6개(비트 스케치, 필터 스윕, 믹스 점검, Arrangement 배치, 세트 정리, 삭제·undo)를 돌리고 기대 도구 흐름·통과 기준으로 채점한다. 완료 조건: 5개 이상 pass, auditor가 쓰기 도구를 안 부름

**Phase 5. Live 패널 (≈1–1.5주)** — 상세: `docs/design/phase-5.md`
- MCP 서버 HTTP 모드: `ableton-cc-mcp --http`(127.0.0.1:8765 `/mcp`, 같은 `create_server()`, `~/.config/ableton-cc/token`을 Bearer로 요구, `/health`, `--exit-with-stdin`). stdio·`.mcp.json`은 불변. Remote Script 변경 없음, 새 도구 없음(56 유지)
- 장치 `Claude Panel`: `m4l/spec/claude_panel.py`로 생성(AV 파이프라인 재사용, 파라미터 0개). 장치 뷰는 상태·비용·버튼 5개, 채팅은 `[p claude_chat]`의 `jweb`(미검증, 대안 기본 브라우저). 공유 파일은 추가만: `install.sh`의 `M4L_DEVICES` 2줄·env 블록, `extract_objects.py` NAMES, `maxpat.py`에 `ui()`·`subpatcher()`, `test_build.py` 한 줄
- 에이전트(`m4l/ClaudePanel/agent/`, TypeScript, esbuild 단일 번들 `dist/agent.js`): MCP 클라이언트 → Claude 도구 변환(정렬·cache_control), 로컬 도구 `read_skill`, 절차 스킬 3개를 system에 내장, 세션 스냅샷은 user 턴, 루프 상한 30, 확인 카드(`policy.json` = settings `ask`), Stop, 턴·세션 비용. HTTP 서버가 없으면 `ABLETON_CC_UV`/`ABLETON_CC_ROOT`(install.sh가 env 파일에 기록)로 spawn
- 키: 환경 변수 → Keychain → `~/.config/ableton-cc/env`. 로그는 `~/Library/Logs/ableton-cc/{panel,mcp-http}.log`
- 키 입력(2026-12-31 개정, 설계 10절): 채팅 창의 키 설정에서 키를 넣고 지운다. WebSocket으로만 보내고 Keychain에 저장한다(`security -i`의 표준 입력). 실행 중에 키를 바꾼다. `.amxd`, `install.sh`, MCP 서버, Remote Script는 바뀌지 않는다. Live 체크리스트에 9~14번이 더해진다
- 패널 Update 버튼(`docs/design/panel-update.md`): 장치의 버튼이 레포를 `origin/main`까지 fast-forward하고 에이전트를 다시 빌드·설치·재시작한다. 모델의 도구가 아니다
- 테스트: `test_http_mode.py`(401·tools 56·CLI·stdin), `agent/test`(가짜 Anthropic·MCP: 요청 형식, append-only, 확인, stop_reason, abort, 비용), `test_panel_build.py`. Live 체크리스트 8개는 사용자(`docs/panel-setup.md`). 완료 조건: 테스트 전부 통과, "템포 100으로 바꿔줘"가 패널에서 되고, 삭제는 확인 카드를 거치며, 장치 제거 시 HTTP 서버가 끝나고, 키가 Keychain과 사용자의 env 파일 밖에는 남지 않는다(레포·`.amxd`·Live 세트·로그에 없다)

**플러그인 배포** — 상세: `docs/design/plugin.md`
- 추가하는 파일: `.claude-plugin/plugin.json`·`marketplace.json`, `agents/session-auditor.md`, `hooks/hooks.json`, `skills/setup/SKILL.md`, `README.md`(영어)·`README.ko.md`·`README.ja.md`, `LICENSE`, `mcp_server/tests/test_plugin.py`. MCP 서버, Remote Script, `install.sh`, `.claude/`, `.mcp.json`은 바꾸지 않는다. 도구는 56개 그대로다
- 설치 경로는 두 가지다. 권장은 레포를 받아 로컬 경로로 추가하는 것이다(`git clone` → `claude plugin marketplace add ./Ableton_for_claude_code` → `claude plugin install ableton-cc@ableton-cc`, 또는 `claude --plugin-dir`). 이때 플러그인은 받은 폴더에서 읽힌다(캐시에 사본이 생기지만 쓰이지 않는다). 빠른 설치는 `claude plugin marketplace add Ssojux2/Ableton_for_claude_code`다. 이때 레포가 플러그인 캐시에 복사되고 Remote Script도 복사로 설치된다. Live 패널은 권장 경로에서만 쓴다
- 빠른 설치에서 `install.sh`가 `ABLETON_CC_ROOT`에 캐시 경로를 적는 문제는 README로 안내하고, `install.sh` 변경은 따로 설계한다(`plugin.md` 11절)
- 버전은 `plugin.json`과 `mcp_server/pyproject.toml`을 같게 둔다(테스트로 고정)
- 완료 조건: `test_plugin.py` 통과, `claude plugin validate .` 종료 코드 0(`--strict` 없이), 다른 폴더에서 `--plugin-dir`로 서버 하나가 보인다. 실제 세션 동작과 hook의 확인 창은 사용자가 확인한다
- 정하지 않은 것: 아이콘, 공개 마켓플레이스 등록. 라이선스는 MIT이고 레포는 GitHub에 공개돼 있다(`https://github.com/Ssojux2/Ableton_for_claude_code`, 2026-12-30). 플러그인 id와 마켓플레이스 이름은 `ableton-cc` 그대로다

**Phase 6. 선택 확장**
- 공식 **Extensions SDK** 실험:
  - Suite 12.4.5 이상과 Centercode 베타 등록이 필요하다.
  - 공식 API로 오디오 렌더와 샘플 임포트가 된다고 알려져 있어 "API만" 원칙에도 맞는다.
- M4L 분석 장치: LUFS와 스펙트럼을 MCP 서버로 보내 믹싱 피드백에 쓴다.

**Phase 7. 악기 문서, 외장 악기, Arrangement 자동화, Max 메시지 (7a ~ 7c)** — 상세: `docs/design/phase-7.md`
- 사용자 결정(2026-12-31): 악기 문서는 Live 내장 악기와 VSTi/AU 플러그인부터 만들고 전부 레포에 둔다. 매뉴얼은 요약만 싣고 PDF는 넣지 않는다. 외장 악기에는 CC, Program Change, Bank Select, Pitch Bend, Aftertouch를 즉시 보내거나 타임라인에 그린다(NRPN과 SysEx는 하지 않는다). Arrangement 자동화는 엔벨로프를 쓴 Session 클립을 복제해서 놓는다(자동화 녹음, 마스터·리턴 트랙은 하지 않는다). Max는 M4L 장치의 파라미터와 장치 안의 메시지까지다
- Remote Script는 바꾸지 않는다. 7a와 7b는 MCP 도구를 늘리지 않고, 7c에서 `max_send` 하나를 더한다(56 → 57)
- 7a 악기 스킬: `.claude/skills/ableton-instruments/`(`SKILL.md`의 색인, `instruments/<slug>.md` 11개: Operator, Wavetable, Drift, Analog, Meld, Electric, Collision, Tension, Sampler, Simpler, Serum 2). 문서의 "기능 → 파라미터" 표는 형식이 고정이고 테스트가 이름을 `catalog/devices.json`과 `catalog/plugins/<slug>.json`에 대조한다. 문서는 `device_catalog guide="<이름>"`으로 읽는다. `get_device`, `insert_device`, `load_browser_item`, `get_track` 결과와 `batch` 안의 같은 결과에 MCP 서버가 `guide`를 붙인다(Instrument Rack은 `chain_guides`). 플러그인은 문서의 Configure 목록과 `get_device`가 다르면 쓰지 않고 사용자에게 넘긴다. Operator 문서로 형식을 먼저 굳히고 사용자가 승인한 뒤 나머지를 쓴다
- 7a 확장(사용자 요청 2027-01-01, 상세: `docs/design/phase-7-device-guides.md`): 브라우저의 악기·오디오 이펙트·MIDI 이펙트 분류에 있는 내장 장치 85개(네이티브 67, Max for Live 18) 모두에 문서를 둔다(새 문서 75개, 폴더 `instruments/`, `audio-effects/`, `midi-effects/`). 색인은 `INDEX.md`로 옮기고, 카탈로그의 이름 목록은 Live의 브라우저에서 얻어 12.4.17에서 다시 만든다. 테스트가 "카탈로그의 모든 장치가 문서나 제외 표에 있다"와 "새 문서는 파라미터를 전부 다룬다"를 지키고, `scripts/smoke_guides.py`가 레시피를 Live에 써 본다. 스킬 이름, 스킬 수, 도구 수, Remote Script는 그대로다. 버전은 `main`에 들어갈 때 patch를 하나 올린다(7b, 7c의 번호가 그만큼 밀릴 수 있다)
- 7b 외장 악기: M4L MIDI 이펙트 `Claude MIDI`(`m4l/spec/claude_midi.py`, 파라미터 41개: Program, Bank, Pitch Bend, Pressure, CC 슬롯 16개, `Resend`, `Send On Load`). 포트와 채널은 트랙 출력 라우팅이 정한다. 즉시 전송은 `set_device`, 타임라인은 `set_automation`이다. `scripts/smoke_ext.py`로 먼저 확인한다(복제한 Arrangement 클립의 엔벨로프가 재생되는지, 덮어쓴 자동화가 `re_enable_automation`으로 돌아오는지, 생성한 MIDI 이펙트가 실리는지 등). Arrangement 자동화 절차는 그 결과가 통과일 때만 스킬 `ableton-external`과 `CLAUDE.md` 규칙 7에 넣는다
- 7b probe 뒤의 사용자 결정(2027-01-01, Live 12.4.17): Arrangement 자동화는 통과했다. MCP 서버의 기존 도구 셋을 고친다(설계 3.5절). `transport`는 `play` 다음에 위치를 쓰고 `batch`에 넣을 수 없다. `set_automation`과 `set_device`에 `re_enable` 인자를 더해 꺼진 자동화를 허락 없이 다시 켠다. Remote Script, 도구 수, 허락 목록은 그대로다. Arrangement 자동화는 읽을 수 없고 골라서 지울 수 없다. 놓은 직후에는 undo, 값을 묶는 것은 평평한 엔벨로프, 자동화 자체를 지우는 것은 사용자가 한다. 범위를 옮기거나 줄여 다시 복제하지 않는다. `Claude MIDI` 트랙은 재생 확인을 기본으로 하지 않는다
- 7c Max 메시지: M4L 장치 `Claude Hub`(`node.script`, 127.0.0.1만, 포트는 `~/.config/ableton-cc/hub.json`, bridge 토큰의 HMAC 증명을 확인한 뒤에만 보낸다)가 `forward`로 사용자의 `[receive claude.<이름>]`에 메시지를 넘긴다. 도구 `max_send(target, message)`는 `claude.` 접두사만 받고, 한 방향이며, undo 단계가 아니다. ask 목록 세 곳(`.claude/settings.json`, `hooks/hooks.json`, `m4l/ClaudePanel/policy.json`)에 넣는다. "공식 Live API만"이라는 범위의 예외로 `CLAUDE.md`에 적는다
- 버전: 7a 0.3.0, 7b 0.3.1, 7c 0.3.2(`plugin.json` = `mcp_server/pyproject.toml`)
- 완료 조건: 오프라인 테스트 전부 통과, `claude plugin validate .` 통과, `smoke_ext.py`의 필수 단계 통과, 사용자가 Live에서 하는 확인(Serum 2의 Configure, MIDI Monitor, `[r claude.test]`)이 끝났거나 `docs/progress.md`에 남아 있다
- 정하지 않은 것(설계 10절): 오디오 트랙의 빈 자동화 클립(Remote Script의 허용 목록 한 줄이 필요하다), `max_send` 문자열에 공백을 허용할지, 하드웨어 CC 문서, `set_track`에도 `re_enable`을 둘지, 0박 재생을 줄이려고 Remote Script의 `transport`를 고칠지

**AV 트랙. 라이브 오디오 비주얼 (AV-1 ~ AV-5)** — 상세: `docs/design/av-1.md`
- 라이브 오디오 비주얼은 M4L 장치 세 개로 만든다: `m4l/AVRender`(마스터, Jitter `jit.world` 창), `m4l/AVSend`(트랙, 분석), `m4l/AVNotes`(MIDI 트랙). 장치끼리는 named `jit.matrix`를 공유한다. 출력은 두 번째 화면이나 프로젝터에 전체화면으로 띄운다.
- Claude는 장치 파라미터만 LOM(`set_device`)으로 바꾸고 실시간 렌더 경로에는 끼지 않는다. 새 MCP 도구는 없다. Remote Script와 MCP 서버를 바꾸지 않으므로 Phase 5와 병행할 수 있다.
- 장치 소스는 텍스트다. `m4l/gen/build.py`가 `.maxpat`을 생성하고, 로직은 `.js`, 셰이더는 `.jxs`, 파라미터 표는 `params.json`에 둔다. `.amxd`는 사용자가 Max 에디터에서 한 번 저장하는 bpatcher 껍데기다.
- 외부 프로세스는 사람·물체 검출 하나뿐이다. `scripts/av_detect.py`가 OSC로 박스를 보낸다.
- 단계: AV-1 기반(생성기, 전체화면, 분석 공유, 스코프 4종, 지연 측정), AV-2 곡선·HUD, AV-3 필드·입자, AV-4 bounding box(음악 데이터·카메라·ML), AV-5 Claude 통합(스킬, 평가).
- 지연 목표는 오디오→화면 60 ms 이하다. AV-1에서 M4L 안 Jitter fps가 버퍼 256 기준 45 미만으로 나오면 외부 Max 런타임 렌더로 설계를 다시 한다.

## 위험과 대응

- **응답 지연:** 메인 스레드 tick이 약 100ms라서 호출이 느릴 수 있다. batch를 기본으로 쓰고 overview를 압축한다.
- **잘못된 LOM 호출로 인한 오류·크래시:** 허용 목록, 타입 검증, undo 묶음으로 막는다. 로그는 Live `Log.txt`와 `~/Library/Logs/ableton-cc/`에 남긴다.
- **브라우저 로드가 선택된 트랙에 의존함:** 로드하기 전에 선택 트랙을 맞추고, 끝나면 원래 선택으로 되돌린다.
- **Live 업데이트로 API가 바뀜:** Phase 0 확인 스크립트를 회귀 테스트로 다시 쓴다.

## 검증

1. **단위 테스트(pytest):**
   - `theory/` 출력이 정해진 값과 같은지 본다.
   - 가짜 bridge로 MCP 도구가 맞는 JSON-RPC 요청을 만드는지 본다.
   - `lom_path` 파싱과 직렬화는 `Live` 모듈을 stub으로 바꿔 Live 없이 테스트한다.
2. **Live 통합 테스트:** `uv run scripts/smoke_live.py`를 빈 세트에서 실행한다.
   - 트랙·클립·노트를 만들고, 장치를 넣고, 파라미터를 바꾸고, 다시 읽어서 확인한다.
   - batch 뒤 undo 한 번이 그 batch만 정확히 되돌리는지(트랙 이름 목록 전체 비교) 본다. `scripts/undo_experiments.py`로 undo 단계 분리를 따로 검증한다.
3. **Claude Code 시나리오:**
   - 예: "90BPM lo-fi 8마디: 드럼·베이스·Rhodes 코드, 리버브 센드".
   - 끝난 뒤 `get_session_overview`로 결과 구조를 확인한다.
   - 사람이 귀로 듣고 확인한다.
4. **패널:** Live 안에서 같은 시나리오를 돌린다.
   - 토큰 사용량이 표시되는지 본다.
   - `usage.cache_read_input_tokens`가 0보다 큰지 본다(캐시가 실제로 쓰이는지).
   - 파괴적인 작업 앞에서 확인을 묻는지 본다.
