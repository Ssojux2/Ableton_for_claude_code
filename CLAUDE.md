# Ableton_CC

Claude Code가 Ableton Live 12.4.6 Suite를 제어하게 하는 프로젝트다. 전체 기획은 `docs/PLAN.md`에 있다.

## 구성

- `remote_script/ClaudeBridge/`: Live 안에서 도는 Remote Script(Python 3.11, 표준 라이브러리만 사용). TCP JSON-RPC로 127.0.0.1:9890에서 요청을 받는다.
- `mcp_server/`: Claude Code용 MCP 서버(`ableton`, mcp 2.x, stdio). 도구 56개. `.mcp.json`에 등록돼 있다.
- `scripts/`: 설치(`install.sh`), 확인(`probe_live.py`, `smoke_live.py`), Ableton 작업 세션 실행(`produce.sh`).
- `docs/`: 기획(`PLAN.md`), Phase별 설계(`design/`), API 확인 결과(`api-findings.md`), 에스컬레이션(`escalations/`).

## 모델 역할

- **구현:** 이 폴더의 기본 모델은 Opus 5.5, effort high다. 코드 작성, 테스트, 디버깅을 맡는다.
- **계획:** 각 Phase는 시작할 때 `fable-planner`가 `docs/design/phase-N.md`를 쓰고, 그 설계대로 구현한다. 설계와 실제 API 동작이 다르면 `docs/api-findings.md`에 적는다. 설계 자체를 바꿔야 하면 planner에게 돌려보낸다.
- **에스컬레이션:** 아래 중 하나에 해당하면 혼자 더 시도하지 말고, `docs/escalations/NNN-제목.md`(증상, 재현 방법, 시도한 수정과 결과, 로그와 관련 파일)를 쓴 뒤 `fable-escalation`에게 넘긴다.
  - 근거를 갖고 3번 고쳐 봤는데도 실패할 때
  - Live가 멈추거나 크래시하는데 원인을 모를 때
  - 문서와 실제 API 동작이 다를 때
  - 여러 층에 걸친 설계를 바꿔야 할 때
- **Ableton 조작:** Ableton을 실제로 조작하는 작업 세션도 Opus 5.5(effort high)로 한다. `scripts/produce.sh`로 연다.

## 규칙

- 범위는 공식 Live API(Live Object Model)로 되는 것만이다. UI 자동화(키 입력, 클릭)와 `.als` 파일 직접 편집은 하지 않는다.
- Remote Script에는 eval처럼 임의 코드를 실행하는 기능을 넣지 않는다. 접속은 127.0.0.1에서만 받고 토큰으로 인증한다.
- LOM 호출은 Live 메인 스레드에서만 한다.
- Live 안에서 확인해야 하는 단계(Live 재시작, Control Surface 선택, 소리 확인)는 사용자가 직접 한다. 끝냈다고 하기 전에 무엇을 확인하지 못했는지 밝힌다.
- Live 로그는 `~/Library/Preferences/Ableton/Live 12.4.6/Log.txt`에 있다.

## Ableton 조작 규칙 (MCP 도구 `mcp__ableton__*`)

1. 세트를 건드리기 전에 `get_session_overview`를 한 번 본다. 자세한 값은 `get_track`/`get_clip`으로 본다.
2. 연관된 변경 여러 개는 `batch` 하나로 보낸다. 쓰기 요청 하나(batch 포함)가 undo 한 단계다. `transport undo`는 직전 쓰기 요청 하나를 되돌린다. 사용자가 그 사이에 Live에서 편집했으면 그 편집이 먼저 되돌아가므로, undo는 사용자가 원할 때만 쓴다.
3. 시간·길이는 beats(4/4에서 1마디 = 4.0)다. 볼륨은 `volume_db`, 팬은 -1~1로 쓴다. MIDI 60 = C3.
4. 쓰기 도구는 바뀐 뒤의 값을 돌려준다. 그 값을 확인하고 다음으로 간다. 의심스러우면 `get_*`로 다시 읽는다.
5. 전용 도구가 없으면 `lom_describe`로 확인한 뒤 `lom_get/lom_set/lom_call`을 쓴다. API로 안 되는 일(저장, 익스포트, freeze, 그룹 만들기)은 사용자에게 넘긴다.
6. 트랙·씬·클립·노트 삭제는 사용자가 허락한 것만 한다(`permissions.ask`로 묻게 돼 있다).
7. 작곡은 `compose_*`로 생성한다(preview → commit). 코드·드럼·베이스를 한 번에 만들 때는 batch 하나에 `create_track`/`create_session_clip`/`compose_*`를 넣는다. 절차와 장르 템플릿은 `.claude/skills/ableton-compose/SKILL.md`에 있다.
8. 악기·이펙트는 `browser_search` → `load_browser_item`(프리셋·킷)이나 `insert_device`(내장 장치 이름)로 싣고, 파라미터는 `set_device`로 이름을 써서 바꾼다. 장치·파라미터 이름은 `device_catalog`에서 먼저 본다. 레시피는 `.claude/skills/ableton-sound-design/SKILL.md`에 있다.
9. 믹스는 `get_mixer_snapshot` → `set_track`(volume_db, pan, sends_db) → 재생 중 `get_meters` 순서로 확인한다. 절차는 `.claude/skills/ableton-mix/SKILL.md`에 있다. Arrangement 자동화 녹음은 하지 않는다(clip envelope만 쓴다).

## 검증 명령

- 오프라인 테스트(Live 없이): `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v`
- 설치: `bash scripts/install.sh` (Remote Script symlink와 `~/.config/ableton-cc/token` 생성)
- MCP 서버 테스트: `cd mcp_server && uv run pytest`
- Live 연결 확인: `uv run --python 3.11 scripts/probe_live.py` → `docs/api-findings.md`, `docs/probe-results.json`
- Live smoke(빈 세트에서): `uv run --python 3.11 scripts/smoke_live.py`, `scripts/smoke_compose.py`, `scripts/smoke_sound.py`
- 카탈로그 생성(Live 열린 상태): `uv run --python 3.11 scripts/dump_device_catalog.py`, `scripts/build_browser_index.py` → `catalog/`
- Remote Script 코드를 바꾼 뒤에는 Live에서 새 세트를 열면 다시 읽힌다(`config.py`는 Live 재시작 필요).
