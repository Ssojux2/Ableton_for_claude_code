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
  - fps 게이트 통과(2026-10-26, 사용자): 120 fps, worst 10 ms, 소리 반응 확인
  - 구현(2026-10-26): AV Send 장치(`m4l/spec/av_send.py`, `send.js` 슬롯 Auto), 공용 분석 체인(`m4l/gen/av_common.py`: rms·peak·대역 3개·onset·beat·heartbeat·파형 링·`fft~` 스펙트럼을 `jit.poke~`로 공유 행렬에 기록), AV Render 파라미터 14개(Main 스코프 Waveform·Spectrum·Lissajous·Torus, Spectrogram 배경 `jit.gl.pix`, Tracks 막대, Hue·Intensity, Audio Delay, Test Pulse), `scene.js`
  - 자동 검증: `m4l/tests` 49개, node 22개(AVRender 16, AVSend 6) 통과
  - 비주얼 업그레이드(2026-10-26, 사용자 요청): 캡처 노드 + 후처리 `jit.gl.pix`(잔상·글로우·색 회전·킥 반응), `Radial` 모드, 미러 파형·스펙트럼, 파라미터 `Decay`·`Glow`·`Spin`·`Color Drift`(합계 18). 테스트 m4l 50개, node 24개 통과
  - 사용자 확인 대기: `docs/av-setup.md` "AV-1 나머지" 표(1~9, 4a~4d), Test Pulse 지연 중앙값, Max Console 오류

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


## 전체 점검과 수정 (2026-12-29)

- 방법: 영역 셋(Remote Script, MCP 서버, 패널·스크립트)을 따로 검토해 재현된 결함만 골랐다. 구현은 Opus(effort high)가 했다. 고친 항목마다 수정 전 코드에서 실패하는 테스트를 먼저 넣었다.
- Remote Script:
  - `tracks.set`·`tracks.create`·`clips.set`·`clips.create_*`·`session.set`·`scenes.set`·`scenes.create`는 모든 값을 검증한 뒤에 쓴다. 전에는 오류를 내고도 앞쪽 값이 이미 바뀌어 있었다.
  - NaN과 Infinity를 거부한다(`common._check`, `devices.set`, `lom.set`).
  - 타임아웃 오류가 요청이 실행 전인지 실행 중인지 구분한다. 실행 중이면 `data.started = true`와 함께 상태를 다시 읽으라고 알린다. `begin_undo_step`이 실패해도 요청이 바로 오류로 끝난다.
  - `notes.modify`는 같은 id가 두 번 오면 합치고, `notes.add`와 같은 범위를 검사한다.
  - 기본 `lom.get`은 읽을 수 없는 속성을 건너뛴다(마스터·리턴 트랙의 `arm` 등).
  - `tracks.duplicate`는 트랙이 둘 이상 늘어도 성공으로 본다(그룹 트랙).
  - `control_surfaces`를 경로와 속성에서 막았다.
  - 깊게 중첩된 JSON, 깨진 토큰 문자열, 예상 밖 예외에도 연결 스레드가 응답을 보낸다(`INTERNAL_ERROR`).
- MCP 서버:
  - 도구에 없는 인자를 거부한다. 스키마에 `additionalProperties: false`가 나가고, batch 안의 op도 인자 이름을 검사한다.
  - batch 안에서 키를 바꾼 뒤 `key` 없는 `compose_*`가 오면 거부한다. 노트가 batch를 보내기 전에 만들어져 옛 키로 써지기 때문이다.
  - `browser.*` 타임아웃을 25초로 올리고, 모든 메서드에서 클라이언트 타임아웃이 bridge 타임아웃 + 5초 이상인지 테스트로 고정했다.
  - 1 MiB를 넘는 요청은 보내기 전에 거부하고 나눠 보내라고 알린다.
  - `transform_notes`는 바뀐 필드만 보낸다.
  - 분수 길이 코드에서 여분의 베이스 노트가 생기지 않고, 히트가 코드 끝을 넘지 않는다(swing 적용 전 기준).
  - dim7의 7음을 9로 본다(`phase-2.md` 2.3절 한 줄 반영).
  - `ableton-compose` 스킬의 마이너 진행 두 개를 `i VII VI V7`, `i VI III VII`로 고치고 b/# 규칙을 적었다. 전 표기는 A minor에서 F#·E·B 코드를 냈다.
  - HTTP 모드의 포트 확인에 `SO_REUSEADDR`를 켰다. 종료 직후 약 30초 동안 다시 띄울 수 없던 문제다.
- 패널·스크립트:
  - 확인 카드가 `실행` 버튼에 포커스를 주지 않는다. 입력 중에 Space나 Enter로 삭제가 승인되던 문제다.
  - 연결이 끊긴 도구 호출은 실행되지 않은 것이 확실하거나 읽기 전용일 때만 다시 보낸다. 그 밖에는 모델에게 상태를 다시 읽으라고 알린다. 재연결은 호출들이 하나를 공유한다.
  - `GET //` 요청에 에이전트가 죽지 않는다.
  - fallback 뒤에 기록에서 빠진 `tool_use`는 실행하지 않는다.
  - API가 400·413으로 거부한 첫 요청의 사용자 메시지를 기록에서 뺀다.
  - 시그널로 죽은 MCP 서버를 다시 띄운다.
  - `install.sh`: env 파일 끝에 줄바꿈이 없어도 API 키 줄에 설정이 붙지 않는다. `--uninstall`은 Remote Script가 폴더여도 장치를 지운다.
  - `live_log.sh`: Live 폴더가 없으면 안내를 낸다.
- 자동 검증: Remote Script 오프라인 111개, MCP 392개(skip 9), `m4l/tests` 51개, node 29개, 패널 에이전트 91개, `scripts/tests/test_shell_scripts.sh` 22개 통과. `build.py --check` 깨끗함.
- Live에서 확인하지 않은 것:
  - smoke 3종. Remote Script가 바뀌었으므로 빈 세트에서 다시 돌린다.
  - 마스터·리턴 트랙에서 실제로 오류를 내는 속성 목록, 그룹 트랙 복제 위치, `clips.set`에서 `looping`을 바꿀 때 루프 경계 검사
  - 패널: `bash scripts/install.sh` 뒤 장치를 다시 올리고 `docs/panel-setup.md` 체크리스트 4a를 본다.
- 손대지 않고 남긴 것:
  - swing의 코드별 위상·겹침. 설계 변경이라 planner 몫이다.
  - 기존 세션에서 요청마다 HMAC proof를 확인하는 것, 가격을 모르는 모델의 비용 표시($0.00), None인 객체 속성에 대한 `lom.set`, `tracks.set_routing`의 부분 쓰기, 포트가 잡혀 있을 때 bridge가 다시 시도하지 않는 것

- 로마 숫자 b/# 규칙 변경(같은 날, 사용자 결정):
  - 설계: `docs/design/phase-2.md` 2.3.1절과 12절(fable-planner). 구현은 Opus가 했다.
  - 규칙: 숫자만 쓰면 키 스케일의 도수다. b는 스케일이 메이저보다 이미 내린 도수에는 다시 적용하지 않는다. #은 스케일이 이미 올린 도수에는 다시 적용하지 않는다(단3도 키는 자연단조 기준, 그 밖은 메이저 기준).
  - 결과: A minor에서 `bVII` = G, `bVI` = F, `bIII` = C, `bII` = Bb, `#vii°` = G#dim이다. 메이저 키는 그대로다(C major의 `bVII` = Bb).
  - 바꾼 곳: `theory/chords.py`(`_roman_interval`), `compose_chords` 설명, `ableton-compose` 스킬 4절. 스킬의 진행 표기 `i VII VI V7`, `i VI III VII`은 그대로 둔다.
  - 자동 검증: MCP 507개 통과(skip 9), 패널 에이전트 91개 통과. 2.3.1절 표의 모든 칸이 공식과 맞았다.
  - 반영: 열려 있는 MCP 서버와 패널 서버는 재시작해야 한다. 패널 장치는 `bash scripts/install.sh` 뒤 다시 올린다.


## Claude Code 플러그인 `ableton-cc` (2026-12-30)

- 설계: `docs/design/plugin.md`(fable-planner). 구현은 Opus가 했다. 레포 루트가 플러그인이다.
- 추가한 것:
  - `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`
  - `agents/session-auditor.md`: `.claude/agents/session-auditor.md`에서 도구 접두사만 바꾼 사본
  - `hooks/hooks.json`: 삭제 도구 5개와 `lom_set`, `lom_call`을 실행하기 전에 확인을 묻는다.
  - `skills/setup/SKILL.md`: 설치 스킬 `/ableton-cc:setup`
  - `README.md`, `mcp_server/tests/test_plugin.py`(테스트 12개)
- 자동 검증: MCP 519개 통과(skip 9), Remote Script 오프라인 111개 통과, 패널 에이전트 91개 통과. 새 테스트 12개는 레포 사본에서 지키는 대상을 망가뜨려 모두 실패하는 것을 확인했다.
- CLI 확인(2.1.358):
  - `claude plugin validate .`는 종료 코드 0이다. 스킬 7개와 에이전트 1개가 보인다. 경고는 루트 `CLAUDE.md` 하나다. `onFailure`는 오류로 나오지 않았다.
  - 다른 폴더에서 `claude --plugin-dir <레포> mcp list`를 실행하면 `plugin:ableton-cc:ableton`이 레포의 `mcp_server` 경로로 보인다. 신뢰하지 않은 폴더라서 서버 연결은 검사되지 않았다.
- 실제 세션에서 확인하지 않은 것(방법은 설계 11절):
  - MCP 서버가 뜨고 도구 56개가 보이는지
  - `/ableton-cc:setup`에서 `${CLAUDE_PLUGIN_ROOT}`가 경로로 바뀌는지
  - hook이 확인 창을 띄우는지, 그 도구를 `allow`에 넣었을 때와 권한 건너뛰기 모드에서도 묻는지, hook이 실패하면 호출이 막히는지
  - 플러그인 에이전트가 플러그인 접두사로 된 도구 이름을 받아들이는지
  - 레포 안에서 프로젝트와 플러그인이 함께 읽힐 때 서버와 스킬이 두 벌이 되는지, `--scope local`로 꺼지는지
  - 로컬 마켓플레이스로 설치하면 레포에서 바로 읽히는지. `claude plugin marketplace add`와 `claude plugin install`은 사용자 설정에 쓰므로 실행하지 않았다.
- 정해지지 않은 것: 아이콘, 공개 마켓플레이스 등록
- 라이선스(2026-12-30): MIT로 정했다. `LICENSE`를 넣고 `plugin.json`과 패널 에이전트 `package.json`의 `license`를 `MIT`로 맞췄다.
- GitHub 공개(2026-12-30): 레포를 공개 저장소 `Ssojux2/Ableton_CC`로 올렸다. README의 설치는 `git clone` 뒤 로컬 경로로 추가하는 방식이다. GitHub 주소를 `claude plugin marketplace add`에 바로 넣는 설치는 설계 범위 밖이라 다루지 않는다(`docs/design/plugin.md` 11절, 캐시 경로 문제). `test_readme`의 `github.com` 금지는 이 레포 주소만 허용하도록 바꿨다.
- 배포 정리(2026-12-30):
  - GitHub 저장소 이름을 `Ssojux2/Ableton_for_claude_code`로 바꿨다. 플러그인과 마켓플레이스 이름은 `ableton-cc` 그대로다. 로컬 작업 폴더 이름도 그대로다.
  - README를 세 파일로 나눴다: `README.md`(영어), `README.ko.md`, `README.ja.md`. 코드 블록(명령과 허용 설정)은 세 파일이 같다(`test_readme_translations`). 일본어는 원어민 검토를 받지 않았다.
  - 설치 방법은 둘이다. A는 `git clone` 뒤 로컬 경로로 추가한다(권장). B는 GitHub 주소로 바로 추가한다. 차이, 업데이트, 제거, 문제 해결, 카탈로그 다시 만들기를 README에 적었다.
  - 버전은 0.1.0 그대로다(문서와 테스트만 바뀜). `plugin.json`에는 `repository`를 넣지 않는다(설계 2절).
  - 설치 확인은 `docs/api-findings.md`의 "플러그인 설치 확인" 절에 있다. 실제 세션과 Live에서 확인하지 않은 것은 위 목록 그대로다.
  - 남은 문제: B로 설치하면 `install.sh`가 `ABLETON_CC_ROOT`에 캐시 경로를 적는다. 패널만 이 값을 쓴다. README에 B에서 A로 옮기는 네 단계를 적었고 `install.sh`는 바꾸지 않았다(설계 11절).
  - B로 설치한 사용자는 `plugin.json`의 버전이 올라야 새 커밋을 받는다. 그래서 플러그인에 실리는 것이 바뀌면 버전을 올린다(설계 12절).
- 버전 0.2.0(2026-12-30): `plugin.json`, `mcp_server/pyproject.toml`, `uv.lock`을 함께 올렸다. GitHub 주소로 설치한 사용자가 0.1.0 뒤의 커밋을 받게 하기 위해서다.
- 후원 절(2026-12-30): README 세 파일의 라이선스 절 앞에 후원 절을 넣었다. Buy Me a Coffee 링크와 QR 이미지 `assets/donate-qr.png`가 들어 있다. 테스트는 README에 적을 수 있는 주소를 레포 주소와 후원 주소 둘로 둔다.
- 데모 영상(2026-12-30): README 세 파일의 소개 바로 아래에 데모 절을 넣었다.
  - README에는 GitHub 첨부 주소를 한 줄로 적었다. GitHub가 이 줄을 재생기로 바꾼다. 같은 영상이 레포에 `assets/demo.mp4`(45초, 소리 있음)로도 있다.
  - 첨부 주소를 쓴 이유: GitHub는 README 안의 `<video>` 태그를 지운다. 레포 안의 mp4는 파일 화면에서 재생되지 않고 내려받기만 된다(`application/octet-stream`). 그래서 테스트는 README에 적을 수 있는 주소를 셋으로 둔다(레포, 후원, 데모 첨부).
  - 첨부는 사용자의 GitHub 계정으로 이 레포의 새 이슈 입력란에 올렸다. 이슈는 만들지 않았다. 올린 첨부는 GitHub 화면에서 지울 수 없다.
  - 촬영: Live 12.4.17의 새 세트에서 이 세션이 `mcp__ableton__*` 도구를 불러 124 BPM 하우스 루프(드럼, 베이스, 코드 4마디)를 만들고, 악기를 싣고, 믹스하고, 재생했다. Live 창만 ScreenCaptureKit으로 녹화했고 소리는 Live의 출력을 함께 받았다.
  - 편집: 단계 사이의 대기 시간을 잘랐다. 재생 구간은 루프 길이에 맞춰 잘랐다. 음량을 5 dB 올렸다. Live 브라우저 자리는 단계 설명 패널로 덮었다(사용자 폴더 이름이 보여서).
  - 확인: 녹화 파일에 소리가 들어 있고(최대 -2.3 dB), 매 박에 킥이 있고, 컷 지점에 5 ms보다 긴 무음이 없다. 미터는 드럼 0.74, 베이스 0.73, 코드 0.71, 마스터 피크 0.81이었다. 소리가 듣기에 어떤지는 확인하지 못했다(사람이 들어 봐야 한다).
  - 영상에 나온 세트는 저장하지 않았다. 버전은 0.2.0 그대로다(문서와 테스트만 바뀜).

## 패널 키 입력 (2026-12-31)

설계는 `docs/design/phase-5.md` 10절이다. Phase 5의 패널에 더한 것이다.

- 키 점검: 추적 중인 파일, 모든 커밋, 바이너리(`.amxd`, 영상, 이미지), 빌드한 `agent.js`, 패널 로그, Live에 설치된 장치에서 키 모양 글을 찾았다. 0건이다. bridge 토큰 값도 어느 커밋에 없다. GitHub 비밀 검사 경고는 0건이다.
- 바뀐 것:
  - 채팅 창에 `API 키` 버튼과 키 설정을 넣었다. 키는 전용 password 입력란에서 WebSocket으로만 간다. Max 메시지, 장치 파라미터, Live 세트로는 가지 않는다.
  - 키는 Keychain의 서비스 `ableton-cc` 항목에 저장한다. `/usr/bin/security -i`의 표준 입력으로 넣으므로 키가 프로세스 인자에 나오지 않는다.
  - 실행 중에 키를 바꾼다. 장치를 다시 올리지 않고 대화 기록도 남는다(`KeyStore`, `SwappableClient`).
  - 저장한 키 지우기는 두 번 눌러야 된다. 더블클릭은 한 번으로 친다.
  - 채팅 메시지에 키 모양 글이 있으면 페이지와 에이전트가 모두 보내지 않는다. 붙여넣기는 초점이 키 입력란에 있을 때만 키 입력란으로 간다.
  - 틀린 키는 401 문구로 알리고 그 메시지를 대화 기록에서 뺀다. 키가 없거나 앞 턴이 401이면 다음 메시지 전에 키를 다시 읽는다.
  - README 세 파일: "필요한 것"에 API 키가 필요 없다는 항목을 넣었다. Claude Panel 문단을 고쳤다(선택 사항, 본인 키, 채팅 창에서 입력).
- 바뀌지 않은 것: `Claude Panel.amxd`, `m4l/spec/`, `scripts/install.sh`, MCP 서버, Remote Script, 도구 56개, 버전 0.2.0.
- 새 파일: `agent/src/keys.ts`, `agent/src/apiClient.ts`, `agent/test/keychain.test.ts`, `keys.test.ts`, `apiClient.test.ts`. `keychain.ts`는 다시 썼다.
- 확인:
  - 패널 에이전트 테스트 125개 통과(전에는 91개), 타입 검사 통과, 빌드 통과, `build.py --check` 통과.
  - Max 밖에서 `node dist/agent.js`를 임시 Keychain 파일과 가짜 키로 띄워 브라우저에서 확인했다. 키가 없으면 키 설정이 열리고 초점은 채팅 입력창에 남는다. 형식 오류, 저장(`key keychain`), 키 모양 글 차단, 틀린 키의 401 문구, 더블클릭으로 지워지지 않음, 두 번 눌러 지우기(`key missing`)를 봤다. 가짜 키는 에이전트 출력과 `panel.log`에 없다.
  - 401은 이 세션의 셸에서 받았다. 셸에 `ANTHROPIC_BASE_URL`이 있어서 요청이 Anthropic API가 아닌 그 주소로 갔을 수 있다. 상태 코드 401을 받아 처리하는 길만 확인된 것이다.
  - 사용자의 실제 `ableton-cc` 항목은 읽거나 쓰거나 지우지 않았다. 항목의 수정 날짜가 작업 앞뒤로 같다.
  - 구현 중 시험 항목 둘(`ableton-cc-exp`, `ableton-cc-exp2`)이 로그인 Keychain에 만들어졌다가 지워졌다. 원인과 막은 방법은 `docs/api-findings.md`의 "Keychain 명령 확인" 절에 있다.
- 확인하지 못한 것(사용자가 Live에서 본다. `docs/panel-setup.md` 체크 9~14):
  - jweb 창의 password 입력란에 타자와 Cmd+V가 되는지
  - Live 안에서 Keychain에 쓸 때 대화상자가 뜨는지
  - `os.userInfo().username`이 터미널의 `$USER`와 같은지
  - 실제 Anthropic API 키로 저장한 뒤 메시지가 동작하는지
  - Live에 설치된 장치는 옛 `agent.js`를 쓴다. `bash scripts/install.sh`를 다시 실행해야 새 것이 들어간다. 이 세션에서는 실행하지 않았다.

## 에이전트 없는 패널 설치 수정 (2027-01-01)

- 증상: 빠른 설치(0.2.0) 뒤 Claude Panel의 `Open chat`을 누르면 `jweb`이라는 글자만 보이는 빈 창이 뜬다(Live 12.4.17).
- 원인: `install.sh`가 에이전트 번들(`dist/agent.js`)이 없어도 `Claude Panel.amxd`를 복사했다. 채팅 화면의 주소는 에이전트가 보낸다.
- 수정: 번들이 없으면 패널을 통째로 건너뛴다. 예전 설치가 남긴 장치만 있는 폴더는 지우지 않고 경고한다. 장치와 번들이 이미 함께 설치돼 있으면 그대로 둔다.
- 에이전트 테스트 명령은 파일을 지정하게 바꿨다. Node 22는 `node --test <폴더>`를 실행하지 못한다.
- 버전 0.3.1: `install.sh`가 바뀌었으므로 `plugin.json`, `mcp_server/pyproject.toml`, `uv.lock`을 함께 올렸다.

## Phase 7a 악기 문서 (2027-01-01)

설계는 `docs/design/phase-7.md` 2절이다. 7a 가운데 Serum 2를 뺀 부분을 했다.

- 새로 만든 것:
  - 스킬 `.claude/skills/ableton-instruments/`: `SKILL.md`(규칙, 색인, 공통 규칙, 문서 형식, 추가 절차)와 악기 문서 10개(Operator, Wavetable, Drift, Analog, Meld, Electric, Collision, Tension, Sampler, Simpler).
  - `mcp_server/src/ableton_cc/guides.py`: 색인 읽기, `guide_for`, `read_guide`, `attach`.
  - `scripts/dump_plugin_catalog.py`: Configure가 끝난 플러그인 장치를 `catalog/plugins/<slug>.json`으로 덤프한다. Live에서 돌려 보지 않았다.
  - 테스트 `test_instrument_guides.py`(문서 형식, 이름과 레시피를 카탈로그와 대조), `test_guides.py`(찾기, `device_catalog guide=`, 도구 결과의 `guide`·`chain_guides`, 랙 읽기 8번 제한).
- 바뀐 것:
  - `device_catalog`에 `guide` 인자가 생겼다. 목록에는 `guides`가, 문서가 있는 장치에는 `guide`가 붙는다.
  - `get_device`, `insert_device`, `load_browser_item`, `get_track`, `batch`의 결과에 `guide`가 붙는다. Instrument Rack은 체인 안 장치를 `lom.get`으로 읽어 `chain_guides`를 붙인다. batch 하나에서 읽는 횟수는 모두 합쳐 8번이다.
  - MCP `INSTRUCTIONS` 6번 줄, `CLAUDE.md` 조작 규칙 9·10, `ableton-sound-design` 스킬 두 곳, README 세 파일(스킬 8개), `docs/design/plugin.md`(개수와 버전), 패널의 스킬 목록(7개).
  - 버전 0.3.0(`plugin.json`, `pyproject.toml`, `uv.lock`).
- 문서를 쓴 방법: 파라미터 이름과 범위는 `catalog/devices.json`(Live 12.4.6)에서, 뜻은 Ableton Live 12 매뉴얼의 "Live Instrument Reference"에서 가져와 요약했다. Wavetable의 장치 객체 속성 이름은 Max의 LOM 문서에서 가져왔다. Operator와 Drift는 직접 썼고 나머지 8개는 서브에이전트가 같은 형식으로 썼다.
- 확인:
  - MCP 테스트 552개 통과(skip 9), Remote Script 오프라인 111개, `m4l/tests` 51개, node 29개, 패널 에이전트 125개, `scripts/tests/test_shell_scripts.sh` 통과. `build.py --check` 깨끗함. `claude plugin validate .` 통과(경고는 전과 같다).
  - 문서 10개 모두 `Device On`을 뺀 모든 파라미터를 기능 표에 담았다. 레시피의 항목 값은 카탈로그의 항목과 대조했다.
- 확인하지 못한 것(Live가 꺼져 있었다):
  - 문서의 `[미검증]` 줄 전부와 레시피의 소리.
  - `get_device`, `insert_device`, `load_browser_item`에 `guide`가 실제로 붙는지, Instrument Rack 프리셋에 `chain_guides`가 붙는지(설계 6.3절).
  - 장치 객체의 속성(Wavetable의 웨이브테이블·유니즌·라우팅, Drift와 Meld의 보이스 모드, Simpler의 `voices` 등)이 `lom_describe`에 나오고 `lom_set`으로 쓰이는지.
  - 모델이 문서를 먼저 읽고 맞는 파라미터를 바꾸는지(`scripts/produce.sh`에서 "컷오프 낮추고 어택 느리게").
- 남은 것: Serum 2 문서(사용자가 Configure에 파라미터를 올린 뒤 덤프), `CLAUDE.md`의 `catalog/` 설명에 `plugins/<slug>.json` 더하기(덤프 파일이 생길 때), 7b, 7c.
- 설계와 다른 곳:
  - 문서는 11개 가운데 10개다. Serum 2가 남았는데 버전은 먼저 0.3.0으로 올렸다.
  - 설계 6.2절의 "`test_tools.py`의 `SAMPLES`에 `guide`"는 하지 않았다. `device_catalog`는 composite 도구라서 `SAMPLES` 값이 `None`이다. `guide` 인자는 `test_guides.py`가 본다.
  - Wavetable 문서의 장치 객체 속성 이름은 매뉴얼이 아니라 Max의 LOM 문서에서 가져왔다. 문서에 출처와 [미검증]을 적었다.
- 추가 확인: 레시피의 `text`·`db` 값이 카탈로그의 표시 범위 안에 있다(10개 문서, 벗어난 값 0개). 레포의 스킬과 카탈로그로 서버를 거쳐 `device_catalog`를 부르면 `guides`가 10개이고, `guide=` 결과는 가장 긴 것이 15541자다(패널의 결과 한도는 30000자).

## Phase 7b probe (2027-01-01, Live 12.4.17)

- `scripts/smoke_ext.py`를 새로 만들었다(Opus 작성, Fable 검수). 기본 실행 6 pass / 0 fail / 35 info(네 번째 실행. 설계에 없던 A4b, A4c를 더했다). 결과는 `docs/api-findings.md`의 "Phase 7 확인" 절에 있다.
- 설계 3.3절의 갈림:
  - A2 통과 → Arrangement 자동화 절차를 `ableton-external` 5절과 `CLAUDE.md` 규칙 7에 넣는다.
  - A4 복구됨 → "엔벨로프가 있는 파라미터에는 `set_device`를 쓰지 않는다"는 규칙으로 올리지 않는다. 스킬에 `re_enable_automation`을 적는다.
  - A5 노트 클립이 없어짐 → 절차 3("엔벨로프만 든 클립을 노트 클립 위에 복제하지 않는다")을 그대로 둔다.
  - A8 → 스킬에 "MIDI To와 Audio From은 사용자가 장치에서 고른다"라고 적는다.
  - A9 미실행 → 지금은 "오디오 트랙은 이미 있는 Session 오디오 클립에만 쓴다"가 된다.
- 설계 3.3절을 바꿔야 하는 것(planner에게 돌려보낸다):
  - 절차 2의 "자동화를 고칠 때 Session 클립을 고치고 다시 복제한다"에 한 단계가 더 필요하다. `set_automation`의 `align_start` 쓰기가 Arrangement 자동화를 끈다(A4b). 다시 복제한 뒤 그 파라미터의 `re_enable_automation`을 불러야 한다.
  - Arrangement 자동화는 클립을 지워도 남는다(A4c). 설계에는 지우는 절차가 없다. 지금 도구로는 지울 수 없다고 스킬에 적거나, 지우는 길을 따로 정해야 한다.
  - `CC Control`에는 CC 번호를 고르는 파라미터가 없다(A6). 설계가 대안으로 둔 길은 번호를 사용자가 장치에서 골라야 한다.
- 설계에 없던 것: `transport action=play position=N`이 N을 무시한다. 둘로 나눈다.
  - 7b는 이것 때문에 막히지 않는다. 재생 확인은 `transport action=play` 다음에 `set_session_state position=<박>`으로 한다. 스킬 절차에 이렇게 적는다.
  - `transport` 도구의 `position` 설명이 실제와 다른 것은 전부터 있던 결함이다. `Song.start_time`을 쓰면 풀릴 수 있다(확인하지 않았다). planner에게 넘길 항목이고 이번에 고치지 않았다.
- 남은 확인: A7 쓰기(MIDI 포트의 Track 출력을 켠 뒤), A9(`--audio`), B1~B5(`Claude MIDI`를 만든 뒤).

## Phase 7b probe 2차와 결정 (2027-01-01, Live 12.4.17)

- `smoke_ext.py`에 A4d(범위 줄이기), A4e(평평한 엔벨로프), A4f(undo), A10(`Song.start_time`)을 더해 돌렸다. 7 pass / 0 fail / 59 info. 결과는 `docs/api-findings.md`의 "Phase 7 확인" 절에 있다.
- 사용자가 권장안대로 하기로 정했다. probe 결과로 확정된 결정:
  1. `transport`의 `position`: `Song.start_time`은 통하지 않았다(A10). MCP 서버의 `transport` 도구가 `play` 뒤에 위치를 쓴다. Remote Script는 바꾸지 않는다.
  2. `re_enable_automation`: `lom_call` 대신 `set_automation`과 `set_device`에 `re_enable` 인자를 더한다(MCP 서버). undo 단계를 따로 만들지 않는다(A4f).
  3. 지우기: 놓은 직후는 undo(A4f), 값을 묶으려면 평평한 엔벨로프(A4e), 자동화 자체를 없애는 것은 사용자. 범위를 옮기거나 줄여 다시 복제하지 않는다(A4d).
  4. 재생 확인의 부작용: 0박 재생을 피하는 길이 없다(A10). `Claude MIDI` 트랙은 재생 확인을 기본으로 하지 않고, 사용자가 원할 때만 한다.

## Phase 7b-2 MCP 변경 (2027-01-01)

- 설계 3.5절대로 구현했다. Remote Script, 도구 수(56), 허락 목록은 그대로다.
  - `transport action=play position=<박>`: MCP 서버가 `play` 뒤에 위치를 쓰고 다시 읽는다. 결과에 `position {requested, time, jumped}`가 붙는다. `transport`는 `batch`에 넣을 수 없다(bridge가 원래 거부했다).
  - `set_automation re_enable=true`, `set_device re_enable=[...]`: 꺼진 자동화를 다시 켠다. 상태가 2일 때만 부른다. `batch` 안에서는 `batch`가 끝난 뒤에 한다.
- 확인: `cd mcp_server && uv run pytest` 637 passed, 9 skipped. 패널 에이전트 빌드와 테스트 125 pass. `claude plugin validate .` 통과.
- Live 확인(12.4.17): M2, M4, M6, M7, M8과 M5의 동작 부분이 통과했다. `batch` 안의 `set_device re_enable`도 통과했다. 결과는 `docs/api-findings.md`의 "MCP 변경 확인" 절. 서버를 프로세스 안에서 띄워 불렀다.
- 확인하지 못한 것: M1, M3의 나머지, M9(사용자가 Live에서 해야 한다). M5의 "허락을 묻지 않는다"(Claude Code, `produce.sh` 세션, 패널에서 실제 도구로 불러야 한다). 소리.
- 남은 문제: `re_enable`이 든 `batch`에서 그 뒤의 op가 트랙이나 장치의 번호를 바꾸면, `batch` 뒤의 다시 켜기가 다른 파라미터를 가리킬 수 있다. 3.3절의 놓기·고치기 `batch`에는 그런 op가 없다. 스킬 문구나 코드로 막을지는 planner가 정한다.
- 문서와 스킬 문구(`CLAUDE.md` 규칙 7, `INSTRUCTIONS`, README, 스킬, 패널 `prompt.ts`)는 7b-4에서 고친다.

## Phase 7b-2b 보강 (2027-01-01)

- `batch`: `re_enable`이 든 op 뒤에 트랙·장치·체인의 번호를 바꿀 수 있는 도구(`create_track`, `duplicate_track`, `insert_device`, `move_device`, `insert_chain`, `load_browser_item`)가 오면 보내기 전에 거부한다.
- `transport`: 재생은 시작됐는데 뒤 요청이 실패한 경우의 오류 문구를 셋으로 나눴다.
- `scripts/smoke_mcp.py`: MCP 변경의 Live 확인 스크립트. `uv run --project mcp_server python scripts/smoke_mcp.py [--yes] [--midi]`.
- 확인: `cd mcp_server && uv run pytest` 661 passed, 9 skipped. Live(12.4.17)에서 `smoke_mcp.py` 19 pass / 0 fail / 8 info.
- 새로 확인된 것: 재생·위치·루프 쓰기는 undo 단계를 더하지 않는다(M1a, M1b). MCP `batch`와 다시 켜기는 undo 한 단계다(M9). `set_track`의 볼륨 쓰기도 자동화를 끈다(M10).
- 확인하지 못한 것: M3의 나머지, 허락을 묻지 않는지(Claude Code, `produce.sh`, 패널), `--midi`.

## Phase 7b-3 Claude MIDI 장치 (2027-01-01)

- `m4l/spec/claude_midi.py`, `m4l/ClaudeMIDI/`(파라미터 41개, `js/midi.js`), `m4l/tests/test_midi_build.py`, `scripts/install.sh`(MIDI Effects/Max MIDI Effect), `scripts/smoke_ext.py --midi`.
- 오프라인: M4L pytest 71 passed, node 47 pass, 셸 검사 통과.
- Live 12.4.17: `smoke_ext.py --yes --midi` 13 pass / 0 fail, `smoke_mcp.py --yes --midi` 20 pass / 0 fail. 결과는 `docs/api-findings.md`의 "Claude MIDI 확인".
- 확인하지 못한 것: 실제 MIDI 출력과 하드웨어 반응.

## 패널: 키 저장 뒤 닫기, 기본 모델 Opus 5.6 (2027-01-01)

- 키 저장에 성공하면 키 설정이 닫히고 안내가 입력란 아래 줄에 남는다. 저장 실패와 지우기는 닫지 않는다.
- 기본 모델을 `claude-opus-5-6`으로 올렸다. `claude-opus-5-5` 단가는 남겼다(`ABLETON_CC_MODEL`로 되돌릴 수 있다).
- Opus 5.6은 대화 기록을 고치면 400을 내므로 기록을 고치던 두 곳을 막았다: 대화 중간에 `tools`를 줄이는 재시도, fallback 뒤 `fallback`·`compaction` 블록을 버리던 것.
- Opus 5.6은 30일 데이터 보존이 필요하다. 보존이 없는 조직의 400은 전용 안내로 보여 준다.
- 패널 테스트 134 pass. 실제 API 호출과 Live 패널 창에서는 확인하지 않았다.
- `CLAUDE.md`, `.claude/settings.json`, `scripts/produce.sh`, `docs/PLAN.md`, `docs/panel-setup.md`의 모델 이름을 Opus 5.6, Sonnet 5.6, Fable 5.2로 바꿨다. 과거 설계 문서와 확인 기록의 모델 이름은 그때 값이라 그대로 두었다.

## Session에서 Arrangement로 넘어가기 수정 (2027-01-01, 구현. 옛 bridge의 Live 확인까지)

- 설계: `docs/design/arrange-handover.md`(fable-planner). 구현은 Opus 5.6.
- MCP 서버:
  - `set_session_state`에 `back_to_arrangement`와 `view`를 더했다. 둘은 다른 키와 함께 줄 수 없고 `batch`에 넣을 수 없다.
  - `transport`의 `play`·`stop`·`continue`·`stop_all_clips`와 `lom_set`은 둘째 요청으로 다시 읽은 값을 돌려준다.
  - 위치를 준 `transport play`와 `arrange_sections`의 결과에 `arrangement_overridden`이 있다. true면 경고가 붙는다.
- Remote Script(0.3.1): `session.get`에 `arrangement_overridden`과 `view`, `session.overview`와 `tracks.get`에 `arrangement_overridden`을 더했다. `lom`은 이름이 같은 `View`를 구별한다. `lom.set`은 bool에 0과 1을 받는다.
- 문구: `INSTRUCTIONS` 7번, 패널 `prompt.ts` 규칙 8, 스킬 다섯 개. 도구 수(56)와 허락 목록은 그대로다.
- 버전: MCP 서버와 플러그인은 0.3.0 그대로다. 0.3.0이 아직 나가지 않았고 같은 PR로 나간다. bridge만 0.3.1이다.
- 보완: Arrangement 클립의 `set_automation`은 MCP 서버와 bridge가 쓰기 전에 거부하고 할 일을 알려 준다. 전에는 거부되기 전에 파라미터 값이 바뀌었다. `batch` 안에서는 다시 읽힌 bridge만 막는다. `get_automation`과 `clear_automation`의 결과에는 `note`가 붙는다.
- 확인: 오프라인 테스트. Live 12.4.17, bridge 0.3.0에서 `smoke_mcp.py --yes` 31 pass / 0 fail / 19 info(H8을 더하기 전 실행은 26 pass). 결과는 `docs/api-findings.md`의 "Arrangement 넘기기 확인".
- 다시 읽힌 bridge에서 확인(2027-01-01, 사용자가 새 세트를 연 뒤): `smoke_mcp.py --yes` 40 pass / 0 fail / 20 info(H6 화면 전환, H7 `View` 구별, bool 0, 새 상태 필드 포함). `smoke_live.py` 31 pass / 0 fail, `smoke_sound.py` 32 pass / 0 fail / 11 info. 그 뒤 Live 로그에 `Traceback` 0건. bridge는 Live를 다시 시작하기 전까지 버전을 0.3.0으로 알린다.
- 하지 않음:
  - 사용자 확인: `scripts/produce.sh` 세션과 패널에서 `lom_*` 없이, 허락을 묻지 않고 Arrangement로 넘어가는지. 처음 보고한 오류가 다시 나는지. Session을 듣는 중에 모델이 먼저 묻는지.
- 위 확인이 끝나기 전에는 보고한 오류를 고쳤다고 보지 않는다.

## Phase 7a 확장: 장치 문서 85개 (2027-01-01)

- 설계: `docs/design/phase-7-device-guides.md`. 악기 23개, 오디오 이펙트 47개, MIDI 이펙트 15개의 문서가 있다. 색인은 `INDEX.md`다.
- 카탈로그와 브라우저 인덱스는 Live 12.4.17에서 다시 만들었다. 레포의 인덱스에는 User Library의 개인 항목과 플러그인이 없다. 거르지 않은 인덱스는 레포 밖에 쓴다.
- 문서 테스트: 레시피와 절차의 값이 표시 범위 안인지, 단위가 맞는지, 음 이름을 `text`로 쓰지 않았는지, 항목이 없는 파라미터에 `item`을 쓰지 않았는지 본다. 새 검사에 걸린 문서는 없었다.
- Remote Script: `.1`처럼 점으로 시작하는 표시를 바르게 읽는다. 버전은 그대로다.
- 확인 스크립트: `scripts/smoke_guides.py`. 문서마다 장치를 싣고, 파라미터 이름을 카탈로그와 견주고, 레시피를 써서 읽은 값과 견준다. 랙과 외장 장치 문서의 절차도 돌린다.
- Live 실행(2027-01-01, Live 12.4.17): 442 pass / 5 fail / 45 info, 452초. 결과는 `docs/guide-smoke-results.json`, 요약은 `docs/api-findings.md`의 "장치 문서 확인"이다.
  - 실패 4개는 종류를 바꾸면 이름이 바뀌는 파라미터 때문이었다(Meld, Tension). 두 문서의 표에 인덱스를 적고 레시피를 인덱스 키로 고쳤다. 스크립트는 문서가 인덱스를 적은 자리에서는 이름이 달라도 인덱스가 맞으면 통과시킨다. 테스트는 표의 인덱스가 카탈로그와 맞는지, 그런 파라미터를 레시피가 이름으로 쓰지 않는지 본다.
  - 실패 1개는 `External Instrument` 절차가 고정된 입력 이름을 쓴 것이었다. 목록을 먼저 읽는 절차로 고쳤다.
  - `[info]` 줄로 확인된 것을 문서에 반영했다. `[미검증]`이 있는 줄은 383줄에서 365줄이 됐다.
- 문서가 있는 장치 85개에서 이름이 바뀌는 파라미터를 찾았다. Meld와 Tension뿐이다. 범위는 `docs/api-findings.md`에 있다.
- Sampler는 `Osc On`을 켜면 파라미터 23개가, `Pe On`을 켜면 15개가 새로 생긴다. `Shaper On`은 3개, `L 1 On`은 8개, `L 2 On`과 `L 3 On`은 12개씩, `Ae On`은 14개다(모두 켜면 157개). 꺼도 남는다. 뒤의 인덱스가 밀린다. 문서에는 이 값들이 LOM에 없다고 적혀 있었다. 문서를 고쳤다. 카탈로그는 처음 실은 상태만 담으므로 그대로다.
- `bridge_status`가 bridge의 버전을 돌려준다. 설명에는 전부터 있었지만 결과에는 없어서 확인 스크립트가 `bridge None`을 찍었다.
- 문구: `INSTRUCTIONS` 6번, 도구 설명, README 세 개, 스킬 세 개, 패널 `prompt.ts`를 장치 문서에 맞췄다. 도구 수는 56 그대로다.
- 확인한 것: 위의 Live 실행과 고친 뒤의 재실행(447 pass / 0 fail / 45 info), 오프라인 테스트(MCP 서버 1035 passed, 9 skipped. Remote Script 121개, 패널 134개, `claude plugin validate .`).
- 확인하지 못한 것:
  - Glue Compressor처럼 점으로 시작하는 표시에 `text`로 쓰는 것. Live에서 새 세트를 연 뒤에 확인한다.
  - 장치 속성(`routing_mode_index`, `global_mode` 등)을 `lom_set`으로 쓰는 것.
  - 레시피의 소리. 스크립트는 소리를 보지 않는다.
  - 사용자 확인: `scripts/produce.sh` 세션과 패널에서 모델이 문서를 읽고 맞는 이름을 쓰는지(설계 7절의 요청들).
  - 문서의 `[미검증]` 줄.

## 패널 Update 버튼 (2027-01-01, 구현. Live 확인 전)

- 설계: `docs/design/panel-update.md`(fable-planner). 구현은 Opus 5.6.
- 장치에 `Update` 버튼과 업데이트 줄을 더했다. 버튼을 누르면 레포를 `origin/main`까지 fast-forward하고, 에이전트를 빌드해 `scripts/install.sh`로 설치하고, 에이전트를 다시 시작하게 만들었다.
- 새 모듈 `m4l/ClaudePanel/agent/src/update.ts`. 에이전트 번들에 커밋이 들어간다(`__COMMIT__`, `dist/agent.json`). 채팅 창에 업데이트 상자와 커밋 표시가 있다.
- 시작하는 길은 장치의 버튼 하나다. 모델의 도구(56개)와 채팅 창의 메시지에는 없다. 허락 목록, `scripts/install.sh`, MCP 서버, Remote Script, 플러그인 버전은 그대로다.
- 확인: 패널 에이전트 테스트 172 pass(업데이트 테스트는 임시 git 레포로 돌린다). M4L pytest 74 passed. 실제 `install.sh`는 이 기능의 테스트로 돌리지 않았다. Live 없이 버튼부터 재시작까지 돌려 본 결과는 `docs/api-findings.md`의 "패널 Update 버튼"에 있다.
- 하지 않음: Live 체크 15~22(`docs/panel-setup.md` 2절). 패처가 바뀐 업데이트의 확인. 15~18이 끝나기 전에는 이 기능이 확인됐다고 보지 않는다.
- Live 확인(2027-01-02, Live 12.4.17): 사용자가 `Update`를 한 번 눌렀다. 체크 15, 17, 18이 통과했다(`4cc6ddc` → `cfe106b`, 9초). 결과는 `docs/api-findings.md`의 "패널 Update 버튼"에 있다. 체크 16, 19~22와 채팅 창의 보고 상자는 보지 못했다.
- 설계와 다른 곳(코드가 기준이다. 설계 문서는 고치지 않았다):
  - 성공 보고의 시작 커밋: 옛 빌드의 커밋이 HEAD와 다르면 그 커밋부터, 같으면 이번에 fast-forward한 경우에만 그 전 HEAD부터 적는다. 둘 다 아니면 바뀐 커밋을 적지 않는다.
  - `node --check`가 실패하면 `dist/agent.json`을 빌드 전 내용으로 되돌린다. 다시 눌러도 그 번들을 설치하지 않는다.
  - fast-forward가 도중에 끊기면 "바뀐 것은 없습니다"라고 쓰지 않는다. `git status`를 보라고 안내한다.
  - 사전 확인에서 git 명령이 실패하면 `failed: fetch`로 알린다. 설계에는 이 경우의 문구가 없었다.
  - 재시작 전에 진행 중인 MCP 연결이 끝나기를 기다린다. 클라이언트를 닫는 시간은 2초로 제한한다.
  - 장치가 지워지는 중에는 다음 명령을 시작하지 않는다. 도는 명령은 `killActive()`가 끝낸다.
  - 메시지 처리가 업데이트 여부를 두 번 본다. 메시지가 기다리는 사이에 버튼이 눌린 경우를 막는다.
  - `spawnRun`은 명령이 끝난 뒤 출력 파이프를 2초까지만 기다린다. 명령이 남긴 백그라운드 프로세스가 파이프를 잡고 있어도 다음 단계로 간다.

## 패널 장치 화면 다시 설계 (2027-01-02, 구현. Live에서 화면과 버튼을 확인)

- 장치 화면을 세 부분으로 나눴다. 위는 표시 영역이고 상태, 비용, 모델이 나온다. 가운데는 버튼 네 개다. 아래는 선 하나와 업데이트 줄, `Update` 버튼이다. 크기는 300 x 169 안이다.
- 색은 Live의 테마를 따른다. `m4l/gen/maxpat.py`의 `themed()`가 테마 색 이름과 고정 색을 함께 넣는다. 상태 점의 네 색만 고정이다.
- 에이전트가 장치로 보내는 메시지에 `state`와 `label`을 더했다. `status`는 모델, effort, 도구 수만 보낸다. 키의 출처는 채팅 창에만 나온다. 채팅 창으로 가는 상태 글은 그대로다.
- 업데이트가 시작하고 끝날 때도 장치에 상태를 보낸다. 전에는 보내지 않았다.
- 비용은 `sprintf`에 `symout`을 붙여 글로 보낸다. 없으면 숫자로 나가서 소수점 아래의 0이 빠질 수 있다.
- `Update` 버튼이 업데이트를 시작하는 길과 재시작 배선은 그대로다. 장치에 Live 파라미터와 `receive`가 없는 것도 그대로다. 도구 수는 56 그대로다.
- 설계와 다른 곳: 비용 글이 설계의 칸(124 px)보다 길어서(글꼴로 재면 127~145 px) 상태 칸을 98 px로 줄이고 비용 칸을 156 px로 늘렸다. 버튼에 테두리가 없다. 마우스를 올려도 색이 바뀌지 않는다. Max의 `textbutton` 문서에서 테두리와 마우스를 올렸을 때의 바탕색은 없어진 속성이다.
- 첫 빌드를 Live 12.4.17의 어두운 테마에서 봤다(2027-01-02). 배치, 점의 색, 글자는 설계대로 나왔다. 아래를 고쳤다.
  - 선: 높이 1 px인 `panel`이 4 px쯤으로 그려졌다. `live.line`으로 바꿨다. 색은 `live_control_fg_zombie`다. `live.line`은 선만 그리고 Live 파라미터가 아니다.
  - 버튼의 그러데이션: `textbutton`은 불투명한 바탕색이면 늘 위쪽을 밝게 그린다. 끄는 속성은 없다. 바탕을 투명하게 하고 같은 크기의 `panel`을 뒤에 깔았다. 누르는 동안의 바탕은 `textbutton`이 그리므로 그러데이션이 남는다.
  - 비용 글자를 회색으로 바꿨다. 버튼 가운데 주황색을 쓰는 것은 `Open chat` 하나다.
  - MCP 서버에는 붙었지만 Live에 연결되지 않으면 장치가 `Live bridge down`을 보인다.
  - 모델 줄은 52자까지만 보낸다. 넘으면 끝을 `…`로 자른다. 글꼴로 재면 250 px까지다. 칸은 268 px다.
- 확인: M4L pytest 81 passed. 패널 에이전트 테스트 177 pass. Max 밖에서 에이전트를 띄워 `No API key`, `Connecting…`, `MCP server down`, `Live bridge down`이 나가는 것을 봤다.
- 고친 화면도 Live 12.4.17의 어두운 테마에서 봤다(2027-01-02, 스크린샷). 선은 가는 회색 한 줄이고, 버튼의 바탕은 평평하고, 비용 글자는 회색이다.
- 업데이트 줄의 문구를 바꿨다. 사용자가 `stopped: not on main`을 보고 뜻을 알 수 없었기 때문이다. 이미 최신이면 `Latest version · <7자>`, 멈추면 `Not updated: <까닭>`, 실패하면 `Update failed: <단계>`로 나온다.
- 바뀐 것은 장치에 보이는 글뿐이다. 채팅 창의 한국어 안내와 업데이트 동작은 그대로다. 가장 긴 글은 글꼴로 재면 190 px이고 칸은 214 px다.
- 사용자가 Live에서 장치를 다시 올려 버튼을 눌러 봤다(2027-01-02). 버튼이 모두 동작했다. `Update`는 작업 브랜치에서 `stopped: not on main`을 보였다.
- 합친 뒤(`d561965`) 사용자가 장치를 다시 올리고 `Update`를 눌렀다(2027-01-02, Live 12.4.17). 로그에서 새 빌드가 시작했고, 업데이트는 `git fetch`까지 0.6초에 `Latest version · d561965`로 끝났다. 오류는 없었다.
- 하지 않음: 밝은 테마, `ready` 말고 다른 상태의 점 색, 업데이트가 실제로 일어날 때의 글(`Fetching…` 등 진행 글, `Updated to …`, 재시작)(`docs/panel-setup.md` 2절의 체크 1a, 15~17).
