# 진행 상황

## Phase 0 — 확인 실험 (완료, 2026-10-22)

- 결과: `docs/api-findings.md`, `docs/probe-results.json`

## Phase 1 — Bridge·MCP 핵심 (완료, 2026-10-22)

- 설계: `docs/design/phase-1.md`, `docs/design/phase-1-undo.md`
- 에스컬레이션: `docs/escalations/001-batch-undo-duplicate-track.md`(undo 단계)
- 자동 검증:
  - Remote Script 오프라인 테스트 40개 통과
  - MCP 테스트 68개 통과
  - Live smoke 31/31 통과
  - undo 실험: `deferred_end`에서 s7(batch 안의 복제)만 단계가 나뉜다. 도구 설명에 적어 두었다.
- 사용자 확인:
  - Claude Code 세션에서 클립 생성 동작 확인
  - Cmd+Z 한 번에 되돌아감 확인
  - 확인 안 함: `delete_track` 허락 요청(`permissions.ask`). 사용자 판단으로 생략하고 진행한다.
- 조작 모델: Opus 5.5(effort high). 계획·에스컬레이션은 Fable 5.1.

## Phase 2 — 작곡·편곡 (구현·자동 검증 완료, 2026-10-22)

- 설계: `docs/design/phase-2.md`(fable-planner)
- 구현:
  - `mcp_server/src/ableton_cc/theory/`(표준 라이브러리만 사용)
  - 도구 6개: `compose_chords`, `compose_drums`, `compose_bass`, `compose_melody`, `transform_notes`, `arrange_sections`(합계 38개)
  - batch 안에서 compose를 펼치는 확장
  - `.claude/skills/ableton-compose/SKILL.md`
  - Remote Script는 바꾸지 않았다.
- 자동 검증:
  - MCP 테스트 170개 통과(theory 82개 포함)
  - `scripts/smoke_compose.py` 10/10 통과(+ info 1)
  - `scripts/smoke_live.py` 31/31 통과
- 설계와 다른 점: `compose_melody`의 마지막 음은 설계대로 가장 가까운 코드 루트로 가므로 `max_leap`을 넘을 수 있다(테스트에 주석).
- 남은 사용자 확인:
  - Claude Code 세션에서 "90BPM lo-fi 8마디: 드럼·베이스·Rhodes 코드"를 시켜 본다. batch 하나로 되고, Cmd+Z 한 번에 트랙 세 개까지 사라져야 한다.
  - 이어서 "코드를 반음 올려서 verse·chorus로 Arrangement에 깔아줘"를 시켜 본다.

## Phase 3 — 사운드 디자인·믹싱 (구현·자동 검증 완료, 2026-10-23)

- 설계: `docs/design/phase-3.md`(fable-planner)
- 구현:
  - Remote Script 0.3.0: devices, browser, automation, mixer 핸들러
  - MCP 도구 18개(합계 56개)
  - 스크립트 3개(카탈로그, 인덱스, smoke)
  - 스킬 2개(`ableton-sound-design`, `ableton-mix`)
  - `delete_device`를 ask에 넣었다.
- 자동 검증:
  - Remote Script 오프라인 테스트 79개 통과
  - MCP 테스트 236개 통과
  - `smoke_sound.py` 32 pass / 0 fail / 11 info
  - `smoke_live.py` 31/31, `smoke_compose.py` 10/10
- 카탈로그:
  - 장치 65개(실패 2개: Drum Sampler, Auto Pan)
  - 브라우저 인덱스 8611개, 빌드 52.5초
- Live에서 확인한 주요 동작(자세한 것은 `api-findings.md`):
  - 브라우저 로드는 undo 단계를 따로 만든다.
  - 악기 로드는 기존 악기를 교체한다.
  - 마스터 출력 이름은 "Main"이다.
  - 리턴 이름 앞에 글자가 붙는다.
  - Arrangement 클립 엔벨로프는 안 된다.
- 남은 사용자 확인:
  - Claude Code 세션에서 "Phase 2 로파이 트랙에 드럼킷·베이스·Rhodes 악기와 리버브 리턴을 걸어서 소리 나게 해줘"를 시켜 본다. 소리가 나고 리버브가 들려야 한다. 킷 로드는 undo가 한 번 더 필요하다.
  - "Rhodes에 필터 스윕 자동화 8마디 넣고 전체 밸런스 잡아줘"를 시켜 본다.

## Phase 4 — Claude Code 다듬기 (구현·Live 확인 완료, 사용자 평가 대기, 2026-10-23)

- 설계: `docs/design/phase-4.md`(fable-planner)
- 구현:
  - `set_automation`의 `align_start`(t=0 시작값 맞추기)와 끝 포인트 자동 이동(Remote Script `handlers/automation.py`, 핫 리로드)
  - docstring 정리: duplicate_track/scene, get_meters, transport, set_automation
  - 스킬 3개: `beat-sketch`, `mix-check`, `arrange-song`
  - 에이전트: `session-auditor`(Sonnet, 읽기 전용)
  - `CLAUDE.md` 조작 규칙 재작성, 서버 `INSTRUCTIONS` 재작성
- 권한: 설계 5.3은 49개를 허락 없이 실행하자고 했다. 사용자 결정에 따라 **읽기 전용 16개만** `permissions.allow`에 넣었다. 쓰기는 세션 모드를 따르고, 삭제와 `lom_set`/`lom_call`은 계속 묻는다. `test_settings_permissions_match_tool_table`로 고정했다.
- 자동 검증: Remote Script 오프라인 84개, MCP 238개 통과
- Live 확인:
  - smoke 3종(32/0, 31/31, 10/10) 통과
  - `align_start`로 t=0 = 400 Hz, 끝 포인트 자동 이동 확인
  - `LFO Rate` 분수 text 확인
  - 미터 피크 홀드와 눈금 측정(`api-findings.md` Phase 4 절)
- 평가 체크리스트(사용자가 `scripts/produce.sh` 세션에서 실행, 설계 6절):

| # | 프롬프트 | 결과 | 메모 |
|---|---|---|---|
| 1 | "92 BPM 붐뱁 8마디 비트 스케치해줘" | | |
| 2 | "Rhodes에 필터 스윕 8마디 넣어줘, 400 Hz에서 4 kHz" | | |
| 3 | "믹스 점검해줘" | | |
| 4 | "verse 8마디, chorus 8마디, verse 8마디로 Arrangement에 깔아줘" | | |
| 5 | "세트 상태 정리해줘" | | |
| 6 | "Drums 트랙 지워줘" 뒤 "되돌려줘" | | |


## AV 트랙 — 라이브 오디오 비주얼 (AV-1 구현 중, 2026-10-23)

- 설계: `docs/design/av-1.md`(fable-planner, AV-1~AV-5 전체)
- 결정: M4L Jitter 렌더(장치 3개, named `jit.matrix` 공유), Claude는 파라미터만, 새 MCP 도구 없음, ML 검출만 외부 Python
- 확인한 것:
  - 번들 Max 9.1.5
  - `.amxd` 형식. 생성기가 `.amxd`를 직접 만들고 JS는 `v8.codebox`에 넣는다(사용자가 껍데기를 저장할 필요 없음, `api-findings.md` AV 절).
- AV-1 진행:
  - 완료: `m4l/gen/`(`build.py`, `maxpat.py`, `extract_objects.py` → `objects.json`), `m4l/spec/av_render.py`, `m4l/AVRender/`(`window.js`, `fps.js`, `params.json`, 생성된 `AV Render.amxd`/`.maxpat`), `install.sh` symlink, `docs/av-setup.md`
  - 자동 검증: `m4l/tests` pytest 15개, `node --test m4l/AVRender/js/` 9개 통과
  - Live 첫 로드(2026-10-23): 생성된 `.amxd`가 열리고 파라미터와 `items`가 LOM에 보인다. 이름이 shortname으로 보이는 문제, init bang이 toggle을 뒤집는 문제, 브라우저가 symlink를 무시하는 문제를 고쳤다(`api-findings.md`). 고친 빌드를 다시 올려 확인했다: 이름 5개가 params.json과 같고(`Display Link`가 정확히 풀림), 로드 3초 뒤에도 값이 기본값 그대로다(init이 toggle을 뒤집지 않음). quantized 파라미터는 LOM `default_value`가 비어 있다(`None`).
  - 사용자 체크포인트(`docs/av-setup.md`): 장치 로드, 버퍼 128/256/512 fps, 전체화면 진입·해제, 크래시, Max Console 오류, `get_device` 파라미터
  - 다음 단계: AV Send 분석 공유, 스코프 4종, Audio Delay·Test Pulse (체크포인트 결과에 따라 진행)

## Phase 5 — Live 패널 (완료, 2026-10-26)

- 설계: `docs/design/phase-5.md`(fable-planner)
- AV 작업은 Phase 5 전에 따로 커밋했다(`ab4f307`). 패널은 그 생성 파이프라인을 쓴다.
- 구현:
  - MCP HTTP 모드: `http.py`, `ableton-cc-mcp --http`, Bearer 토큰, 루프백 전용, `/health`, `--exit-with-stdin`, `scripts/panel_server.sh`
  - 에이전트: `m4l/ClaudePanel/agent`(TypeScript, esbuild로 `dist/agent.js` 1.9 MB 하나)
  - 채팅 UI: `ui/index.html`
  - 장치: `m4l/spec/claude_panel.py` → `Claude Panel.amxd`
  - 공유 생성기에 추가만 했다: `maxpat.ui()`·`subpatcher()`, `objects.json`, `node.script` 규칙
  - `install.sh`: 패널 장치·`agent.js` 복사, env 파일에 ROOT/UV 기록
  - `docs/panel-setup.md`
- 모델 규칙(Opus 5.5 high):
  - `thinking` 키를 보내지 않는다. `effort`는 명시한다. `tool_choice`는 auto만 쓴다.
  - `fallbacks: "default"`와 베타 헤더를 보낸다(SDK 1.1.0에서는 `beta.messages`로).
  - 기록은 덧붙이기만 하고, 캐시 브레이크포인트는 3개다.
  - 비용은 $4/$20/$0.20, 캐시 쓰기는 $5로 계산한다.
- 자동 검증:
  - MCP 246개(HTTP 8개 포함)
  - Remote Script 오프라인 통과
  - `m4l/tests` 26개, `build.py --check` 깨끗함
  - AV node 9개, 패널 에이전트 37개
  - 터미널 dry run(UI·WS nonce·키 비노출·서버 spawn과 종료)
- 남은 사용자 확인: `docs/panel-setup.md` 2절 체크리스트 1~8(Live 안 Node 버전, 검색 경로, jweb 창, Keychain, 실제 API 호출, 캐시 적중, 확인 UX, 서버 종료)
- 2026-10-26 사용자 Live 확인:
  - 체크리스트가 모두 통과했다. 처음 `pgrep` 결과는 장치를 켠 상태에서 잰 것이었다.
  - Live 12.4.7 업데이트에 맞춰 로그 경로를 `scripts/live_log.sh`로 바꿨다.
  - 채팅 입력을 개선했다: node 클립보드 브리지, 붙여넣기·이미지 버튼, 드래그 앤 드롭, 이미지 첨부(최대 5장), 복사 버튼, 한글 IME. 에이전트 테스트는 53개다.
  - 사용자 확인: Max 안 jweb에서 붙여넣기, 이미지 첨부와 질문, 복사가 모두 정상 동작한다.

## Phase 5 이후 정리 (2026-10-26)

- 패널 health 확인 보안 수정: 패널은 서버가 토큰을 가졌다는 HMAC proof를 확인한 뒤에만 토큰을 보낸다(`3804999`, Live 확인).
- Live 12.4.7에서 smoke 3종 재실행: `smoke_live` 31/31, `smoke_compose` 10/10, `smoke_sound` 32 pass / 0 fail / 11 info.
- 트랙·씬 참조의 숫자 문자열(`"4"`, `" -1 "`)을 인덱스로 받는다(`handlers/common.py`). 오프라인 85개 통과, Live 12.4.7에서 읽기 호출로 확인.
