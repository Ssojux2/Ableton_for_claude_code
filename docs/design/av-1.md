# AV 트랙 상세 설계 — Live 안 라이브 오디오 비주얼 (AV-1 ~ AV-5)

작성: fable-planner, 2026-10-23. 구현: Opus 5.5(high). 기준: `docs/PLAN.md`, `docs/design/phase-3.md`(파라미터 이름 매칭·`item` 형식), `docs/api-findings.md`, Cycling '74 문서("Jitter and Max for Live", Max 9 릴리스 노트), Ableton 12.4 베타 릴리스 노트(번들 Max 9.1.4).
산출물: (1) M4L 장치 3개(`AV Render`, `AV Send`, `AV Notes`)의 텍스트 소스와 생성기, (2) 외부 사람·물체 검출 스크립트 `scripts/av_detect.py`, (3) 스킬 `av-visuals`, (4) 오프라인 테스트(node·pytest)와 Live 확인 체크리스트, (5) `PLAN.md` 범위 문장과 `CLAUDE.md` 규칙 한 줄.

목표는 **두 번째 화면 전체화면에 지연이 적은 오디오 반응 그래픽(파형·스펙트럼·곡선·입자·bounding box·HUD)을 띄우고, Claude는 그 장치의 파라미터만 LOM으로 만지는 것**이다. 새 MCP 도구는 없다(56개 유지).

이 문서는 AV 트랙 전체 설계다. AV-2~AV-5는 각 단계를 시작할 때 `fable-planner`가 `docs/design/av-N.md`로 다시 쓴다. 구현 중 확인한 사실은 `docs/api-findings.md`의 "AV" 절에 적는다.

## 0. 핵심 결정

1. **Phase 번호가 아니라 별도 트랙 "AV-1 ~ AV-5"로 둔다.** Remote Script·MCP 서버를 바꾸지 않으므로 Phase 5(패널)와 병행할 수 있고, 번호를 끼워 넣으면 Phase 6 "선택 확장"의 의미가 흐려진다. 설계 파일은 `docs/design/av-N.md`, PLAN.md에는 "AV 트랙" 절을 Phase 6 뒤에 추가한다(8절).
2. **렌더 엔진은 M4L 안의 Jitter GL(Max 9.1.x, `glcore`)이다.** 분석·렌더·카메라 모션 박스·HUD·라벨은 전부 Jitter 네이티브 객체로 하고, **사람·물체 ML 검출만 외부 Python 프로세스**(`scripts/av_detect.py`, mediapipe)가 OSC/UDP(127.0.0.1:9891)로 박스를 보낸다. 브라우저(WebGL/WebGPU)·Node 렌더 경로는 쓰지 않는다(1.2절 비교표: 컴포지터 1~2프레임이 더 붙고 오디오 분석이 프로세스 밖으로 나가야 한다).
3. **장치는 셋이다.** 트랙마다 붙는 `AV Send`(오디오 이펙트, 분석만 하고 신호는 그대로 통과), MIDI 트랙에 붙는 `AV Notes`(MIDI 이펙트, 악기 앞), 마스터 트랙에 하나 붙는 `AV Render`(오디오 이펙트, `jit.world` 창 소유). 장치 간 데이터는 **named `jit.matrix`에 `jit.poke~`로 오디오 스레드에서 직접 쓴다**(스케줄러를 거치지 않아 지연 0프레임, 샘플 단위). 장치 간 `send`/`receive`는 이름·색처럼 드문 메시지에만 쓴다. `send~`/`receive~`는 M4L 장치 사이에서 신호 공간이 독립이라 쓰지 않는다(Cycling '74: "name space is shared, signal processing space is independent").
4. **소스는 텍스트, `.amxd`는 얇은 껍데기.** 로직은 `m4l/<Device>/` 아래 `.maxpat`(생성기가 만든 JSON), `.js`(ES5 문법으로 써서 `js`·`v8`·node 모두에서 돌게 한다), `.jxs`(GLSL 셰이더 텍스트)에 둔다. `.amxd`는 `[bpatcher AVRender_main.maxpat]` 하나만 든 껍데기이며 **사용자가 Max 에디터에서 한 번 저장**한다. `.maxpat`은 손으로 쓰지 않고 `m4l/gen/build.py`가 `spec/*.py` 선언에서 생성한다(오프라인 검증 가능: patchline 참조 무결성, 파라미터 이름 집합이 `params.json`과 일치).
5. **Claude 연동은 파라미터만.** `AV Render` 42개, `AV Send` 5개, `AV Notes` 2개 파라미터(6절 표)를 `live.*` 객체(Automated and Stored)로 노출한다. 그래프 식은 `Curve`/`Field` enum + `Coef A~D` dial로 표현한다. 프리셋은 장치 파라미터가 아니라 스킬의 레시피(파라미터 묶음)이고 `set_device` 한 번(또는 `batch`)으로 적용한다. 실시간 경로에 MCP는 끼지 않는다.
6. **지연 목표**(2절): 오디오→화면 중앙값 ≤ 60 ms(버퍼 128~256), 카메라 모션 박스 ≤ 150 ms, ML 박스 ≤ 200 ms. 비주얼이 늦으면 `AV Render`의 `Audio Delay`(마스터 `delay~`, 0~120 ms, 기본 0)로 오디오를 늦춘다. 이는 분석 lookahead와 같은 효과이고 플레이백 중심 공연에서만 켠다(라이브 연주 모니터링도 함께 늦어진다).
7. **최대 위험은 "Jitter가 Live UI 스레드에서 돈다"는 점**이다(fps가 Live 오디오 버퍼와 UI 리드로에 묶인다). AV-1의 첫 단계가 최소 장치로 fps·전체화면·크래시 여부를 측정하고, 버퍼 256에서 fps < 45면 외부 Max 런타임 렌더(10절 대안)로 설계를 되돌린다.
8. cv.jit는 쓰지 않는다(Apple Silicon·Max 9 지원 미확인). 모션 박스는 `jit.gl.slab`(프레임 차분) → 160×90 readback → `jit.findbounds` + v8 연결 성분 라벨링으로 한다.

## 1. 렌더 엔진·데이터 경로

### 1.1 Jitter로 되는 것 / 외부로 빼는 것

| 기능 | 구현 | 근거·비고 |
|---|---|---|
| 파형·X-Y 리사주 | `jit.catch~`(마스터) 또는 named `av_wave`(슬롯) → `jit.gl.graph` / `jit.gl.mesh @draw_mode line_strip` | 샘플 정확(오디오 스레드가 프레임을 모음) |
| 스펙트럼 | `pfft~ 1024`: `fftin~` → `cartopol~` → `jit.poke~ av_spec`(bin 인덱스 신호가 x) → `jit.gl.graph` | 오디오 스레드에서 bin별로 씀 |
| 스펙트로그램 | `jit.gl.slab av_scroll.jxs`(이전 텍스처를 1px 밀고 새 열 기록) | GPU, 텍스트 셰이더 |
| 파라메트릭 곡선 | `v8 curves.js`(2048점) → `jit.fill av_curve` → `jit.gl.mesh line_strip` | node로 단위 테스트 가능 |
| 입자·필드 | `jit.gl.pix` ping-pong(위치 텍스처 RGBA32F) → `jit.gl.mesh @draw_mode points`에 텍스처 입력 | [미검증] mesh의 텍스처 입력(1.3절). 실패 시 v8 CPU 시뮬레이션, `Particles` 상한 5000 |
| HUD·격자·축·수치·크로스헤어·박스 라벨 | `jit.gl.sketch`(선) + `jit.gl.text`(라벨 풀 32개, 생성기가 복제) | 텍스트는 jit.gl.text가 유일한 GL 네이티브 경로 |
| 카메라·모션 박스 | `jit.grab @output_texture 1` → `jit.gl.slab av_diff.jxs` → `jit.gl.texture`→`jit.matrix`(160×90 char) → `jit.findbounds` + `v8 blobs.js` | 네이티브만 사용 |
| 사람·물체 검출 | 외부 `scripts/av_detect.py`(mediapipe ObjectDetector, EfficientDet-Lite0) → OSC `/av/box` → `udpreceive 9891` | Max 안에 ML 검출 객체가 없다 |

### 1.2 외부 경로 비교(선택 근거)

| 경로 | 추가 지연(추정) | 비고 |
|---|---|---|
| 같은 프로세스 named `jit.matrix` + `jit.poke~` | 0 ms(다음 프레임에 보임) | 채택 |
| 장치 간 `send`/`receive` | 1~16 ms(스케줄러·UI 큐) | 이름·색 등 드문 메시지만 |
| UDP/OSC localhost | 0.2~1 ms + 폴링 | ML 박스에 채택 |
| node.script → WebSocket → 브라우저 WebGL | 2~5 ms + rAF 16 ms + 컴포지터 16~33 ms | 불채택 |
| Syphon 텍스처 공유 | 1프레임(16 ms) | ML용 프레임 전달 대안으로만(10절) |

### 1.3 Max 버전·객체 존재 [미검증]
- 번들 Max 버전: Live 12.4b14 노트에 9.1.4. **확인:** Live에서 M4L 장치 편집 버튼 → Max 창 `Max` 메뉴 About, 또는 `Log.txt`의 "Max" 줄. 9.1 미만이면 `jit.gl.pix/slab @filter`를 쓰지 않는다.
- `v8`의 Jitter 접근은 쓰지 않는다(JS는 리스트만 받고 리스트만 낸다. 매트릭스는 `jit.spill`로 리스트화, `jit.fill`로 매트릭스화). 그래서 `v8` 대신 `js`로 바꿔도 동작한다.
- `jit.gl.mesh`에 `jit.gl.texture`를 정점 입력으로 넣기(Max 7+ 기능으로 알려짐): AV-3 1단계에서 확인.
- `jit.world` 우측 아웃렛의 `key` 메시지(ESC로 전체화면 해제): AV-1에서 확인. 안 되면 `Fullscreen` 파라미터로만 해제.

## 2. 지연 예산

오디오→화면(버퍼 128 @ 48 kHz, `jit.world @fps 60 @sync 0`):

| 단계 | ms |
|---|---|
| MSP 특징 추출(`average~ 256`, `slide~`) | 2.7(벡터) + 5(창) |
| 프레임 전달(`jit.catch~`/named matrix → 다음 렌더 bang) | 0~16.7 |
| 렌더·제출(`sync 0`, 1080p) | 2~5 |
| 디스플레이 스캔아웃 | 0~16.7 |
| 프로젝터·모니터 처리 | 10~50(기기별, "게임 모드" 권장) |
| 합계(DSP 기준) | 20~95 |
| Live 출력 지연(DAC) | −8~−12 |
| **소리 대비 화면 지연** | **≈10~85, 중앙값 ~45** |

ITU-R BT.1359 기준 소리가 앞서는 쪽은 45 ms부터 감지된다. 그래서 목표 중앙값 ≤ 60 ms이고 플레이백 세트에서는 `Audio Delay`로 ±20 ms 안에 맞춘다. `@sync 1`(vsync)은 Live UI 스레드를 vblank까지 막으므로 기본 0이고 AV-1에서 두 값의 fps·티어링을 비교해 기록한다.

카메라→박스(`jit.grab 640×360 @fps 30`): 카메라 노출·USB 40~60 + 프레임 간격 0~33 + GPU 차분·축소 1 + readback 1~2 + v8 라벨링 1~3 + 렌더 대기 0~16 + 스캔아웃 0~17 + 프로젝터 10~50 = **55~180, 목표 ≤ 150**. ML(python): 캡처 40~60 + 추론 15~30 + UDP 1 + 렌더·표시 0~33 + 프로젝터 = **70~175, 목표 ≤ 200**.

**측정 방법(사용자):** `Test Pulse` 파라미터를 켜면 `AV Render`가 1초마다 `click~`을 마스터에 내고 같은 프레임에 화면을 흰색으로 채운다. iPhone 슬로모(240 fps, 4.2 ms 해상도)로 화면과 스피커를 함께 찍어 흰 프레임과 클릭 파형(또는 소리) 사이 프레임 수를 센다. 5회 중앙값을 `docs/api-findings.md`에 적는다. 카메라 경로는 화면 앞에서 손을 휘두르고 손과 박스의 프레임 차를 같은 방법으로 센다.

**샘플 정확한 분석:** 모든 특징은 MSP 신호로 계산한다 — RMS `average~ 256 rms`, 피크 `peakamp~`→`slide~`, 대역 `svf~` 2단(저/중/고, `Low Split`·`High Split`), 온셋 `rampsmooth~` 차분 → `>~` → `slide~ 0 2000`, 비트 위상 `plugsync~`. 이 신호들을 `jit.poke~`가 샘플마다 named matrix에 쓴다(3절). `snapshot~`·`number~`처럼 스케줄러로 내리는 객체는 쓰지 않는다.

## 3. 장치 구성과 공유 데이터

### 3.1 named matrix 규약(모두 전역 이름, `---` 안 붙임)

| 이름 | 형 | 쓰는 쪽 | 내용 |
|---|---|---|---|
| `av_feat` | `1 float32 16 16` (x=특징, y=슬롯) | `AV Send` ×N (`jit.poke~ av_feat 2 0`, x·y는 `sig~` 상수) | x: 0 rms, 1 peak, 2 low, 3 mid, 4 high, 5 onset env, 6 beat phase, 7 heartbeat(`phasor~ 1`), 8 wave write head(0~1), 9 gain |
| `av_wave` | `1 float32 2048 16` | `AV Send` (`jit.poke~ av_wave 2 0`, x=`count~ 0 2048`, y=슬롯) | 슬롯별 파형 링 버퍼 |
| `av_spec` | `1 float32 512 17` | `AV Send`(y=슬롯)와 `AV Render`(y=16=마스터), `pfft~` 안 `jit.poke~` | 크기 스펙트럼(bin 0~511) |
| `av_notes` | `1 float32 16 128` (x=슬롯, y=pitch) | `AV Notes` (`jit.matrix av_notes` `setcell x y val`) | 값 = velocity/127, 0 = off |
| `av_cam` | `1 char 160 90` | `AV Render` 내부 | 모션 마스크(읽기 전용 중간물) |

[미검증] named `jit.matrix`가 M4L 장치 사이에서 공유되는지. 근거: Cycling '74 문서가 M4L의 `jit.world` 컨텍스트 이름 충돌을 경고한다(즉 Jitter 이름 공간이 장치 간 공유). **검증:** AV-1 2단계 — `AV Send`가 `jit.poke~ av_feat`로 `phasor~ 1`을 쓰고 `AV Render`가 `jit.spill`로 읽어 값이 변하면 통과. 실패 시 대안: `AV Send`가 `metro 16` + `snapshot~`로 `send av_feat_msg` 메시지를 보낸다(1~16 ms 지연 증가, 설계 표에 "대안 적용"으로 기록).

슬롯: `AV Send`·`AV Notes`의 `Slot` 0 = Auto(`live.path this_device canonical_parent` → `live.object get name`/`color`와 경로의 `tracks N` → N+1, 16 초과면 경고), 1~16 수동. 이름·색은 `send av_name <slot> <name> <rgb>`로 1초마다 보낸다(렌더 쪽 v8가 사전 유지, heartbeat 2초 끊기면 슬롯 비활성).

### 3.2 장치

- **`AV Send`** (`m4l/AVSend/`, Max Audio Effect): `plugin~ → plugout~` 직결(지연 0), 분석 탭은 `*~ gain` 뒤. 파라미터 5개(6.2절).
- **`AV Notes`** (`m4l/AVNotes/`, Max MIDI Effect, 악기 앞에 둔다): `midiin → midiparse` → note on/off → `setcell`; `midiin → midiout` 직결. 노트는 LOM `live.observer`가 아니라 `midiin`으로 받는다(클립 재생·실시간 입력 모두 지나가고 지연이 가장 짧다). 파라미터 2개.
- **`AV Render`** (`m4l/AVRender/`, Max Audio Effect, **마스터 트랙**에 하나): `plugin~ → delay~ 8192(Audio Delay) → plugout~`, 분석(`jit.catch~ 2`, `pfft~`)은 `delay~` 앞에서 탭한다(lookahead). `jit.world ---av @fps 60 @sync 0 @visible 1 @fsmenubar 0 @erase_color 0 0 0 1`. 렌더 그래프는 `jit.gl.node ---av` 4층(Background → Main → Boxes → HUD)으로 `@layer` 순서 고정. 두 개 이상 넣으면 `live.thisdevice` 로드 때 `send av_render_claim`으로 서로 감지해 두 번째는 창을 열지 않고 Device View 코멘트에 "duplicate"를 띄운다.

### 3.3 두 번째 화면 전체화면
- 로드 순서: `live.thisdevice` bang → `delay 1000` → `jit.displays` `getcount`/`getcoords <Display>` → `jit.world` `pos x y`, `size w h` → `Fullscreen`이 켜져 있으면 `fullscreen 1`. 이동 뒤 전체화면이라는 순서를 지킨다(포럼에서 반복 보고된 검은 화면 회피). `Display`가 존재하지 않으면 메인 창 모드로 두고 코멘트에 경고.
- 창은 Live 프로세스의 보더리스 창이라 Live 포커스와 무관하게 남는다. 사용자 안내: Live 자체를 macOS 전체화면(초록 버튼)으로 쓰지 않는다(Space 분리로 창이 숨을 수 있다), "디스플레이에 개별 Space 사용"은 켠다. [미검증] 둘 다 AV-1 체크리스트.
- 해제: ESC(`jit.world` `key 27` [미검증]) 또는 `Fullscreen` 파라미터(Live UI·Claude).
- 제약: M4L 안에서 `jit.world` 컨텍스트는 `---` 이름이어야 한다(문서). 에디터에서 저장할 때 "_ob3d does not allow multiple bindings"가 뜨면 에디터를 닫고 장치를 다시 로드한다(사용자 단계).

## 4. Bounding box

### 4.1 영상 박스(네이티브)
`jit.grab ---cam @dim 640 360 @fps 30 @unique 1 @output_texture 1 @device <Camera Index>` → `jit.gl.slab av_diff.jxs @dim 160 90`(이전 프레임 텍스처와 차분, `Cam Sensitivity`로 임계) → `jit.gl.texture → jit.matrix av_cam` → `jit.op @op > 0` → (a) `jit.findbounds`(전체 모션 한 박스, 폴백) (b) `v8 blobs.js`: `jit.spill` 리스트로 받아 BFS 연결 성분, `Cam Min Area` 이하 버림, 최대 16개 → `tracker.js`: 중심 최근접 매칭(거리 < 0.15), ID 유지, EMA(`Box Smooth`), 0.5초 미검출 시 제거. 출력 `[id, x, y, w, h, age]` 정규화 좌표.

### 4.2 영상 박스(외부 ML)
`scripts/av_detect.py`(PEP 723: `mediapipe`, `opencv-python`, `python-osc` 없이 표준 `socket`로 OSC 직접 인코딩): 카메라 인덱스·fps 인자, EfficientDet-Lite0(COCO, `person` 포함), 30 fps로 `/av/box <id> <class> <x> <y> <w> <h> <conf>`와 `/av/frame <n> <ms>`를 127.0.0.1:9891로 보낸다. `AV Render`는 `udpreceive 9891 → route /av/box`로 받아 같은 `tracker.js`에 넣는다. `Detect = Person`일 때 모션 박스 대신 이 소스를 쓴다. [미검증] macOS에서 Live(`jit.grab`)와 Python이 같은 카메라를 동시에 열 수 있는지. 안 되면 대안 순서: (1) 두 번째 카메라, (2) Max `jit.gl.syphonserver`(Package Manager, Apple Silicon 지원 명시) → Python `syphon-python` 클라이언트.

### 4.3 음악 데이터 박스(레이아웃 규칙, `layout.js`)
- **Tracks:** 활성 슬롯(heartbeat 2초 이내) N개를 x축에 등분(여백 4 %), 박스 높이 = smoothed rms(−60~0 dB → 0.05~0.9), 수직 중앙 정렬, 색 = 트랙 색(`Palette = Track`일 때) 아니면 팔레트. 라벨 `"<name>  -12.3 dB"`. 온셋이면 테두리 두께 ×2(200 ms 감쇠).
- **Bands:** `Scope Source`의 `av_spec` 행을 8대역(40 Hz~16 kHz 로그 등간격)으로 합산 → 박스 높이 = dB 매핑, 라벨 `"125–250 Hz  -18 dB"`.
- **Notes:** `av_notes`의 on 노트마다 x = (pitch−24)/84, y = 슬롯 행, 폭 ∝ velocity, off 뒤 300 ms 페이드. 라벨 `"C#4 v102"`(60 = C3 규약).
- **Camera / Camera+Tracks:** 추적 박스에 라벨 `Box Label`에 따라 `#id`, 또는 x 순서로 활성 슬롯과 짝지어 `"<name> -12.3 dB"`, `Notes`면 그 슬롯의 최신 노트.
라벨은 `jit.gl.text` 풀 32개(`@align 0 @size 16·Render Scale`), 초과분은 라벨 생략.

## 5. 소스 형태·레포 구조·Max 검색 경로

```
m4l/
  gen/build.py           spec → .maxpat JSON 생성(box id, patching_rect 자동, patchline 검증). `uv run --python 3.11 m4l/gen/build.py`
  gen/objects.json       쓰는 객체마다 inlet/outlet 수·outlettype(참조 페이지에서 손으로 옮김)
  spec/av_render.py, av_send.py, av_notes.py   선언(객체 목록, 연결, live.* 파라미터는 params.json에서 읽음)
  AVRender/AVRender.amxd       껍데기(사용자가 Max 에디터에서 1회 저장: [bpatcher AVRender_main.maxpat] 하나)
  AVRender/AVRender_main.maxpat 생성물(git에 넣는다)
  AVRender/params.json          파라미터 표(이름·범위·단위·enum. 생성기와 스킬 표·테스트의 단일 출처)
  AVRender/js/{curves,fields,layout,labels,blobs,tracker,feat}.js   ES5 문법, `exports` 가드
  AVRender/shaders/{av_scroll,av_diff,av_decay,av_particles}.jxs
  AVSend/{AVSend.amxd, AVSend_main.maxpat, params.json}
  AVNotes/{AVNotes.amxd, AVNotes_main.maxpat, params.json}
  tests/test_build.py, test_params.py (pytest), js/*.test.js (`node --test`)
scripts/av_detect.py, scripts/install.sh(심링크 추가)
.claude/skills/av-visuals/SKILL.md
docs/design/av-1.md … av-5.md, docs/av-setup.md(사용자 설치·확인 안내)
```

- **설치:** `install.sh`가 `m4l/AVRender`, `AVSend`, `AVNotes`를 `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/`(Notes는 `MIDI Effects/Max MIDI Effect/`)에 심링크한다. 그러면 `browser_search "AV Render" roots=["user_library"]` → `load_browser_item`으로 API만으로 로드된다(`build_browser_index.py --roots user_library` 재실행).
- **의존 파일 탐색** [미검증]: Live가 `.amxd`와 같은 폴더를 검색 경로에 넣는지. **검증:** 로드 뒤 Max 콘솔(에디터 열기)에 "can't find file curves.js"가 없으면 통과. 실패 시 `install.sh`가 `~/Documents/Max 9/Library/ableton-cc-av`로도 심링크한다. 배포용 freeze는 하지 않는다(핫 수정 불가).
- **핫 리로드:** `.maxpat`/`.js`/`.jxs`를 바꾸면 장치를 다시 로드해야 한다(`load_browser_item`으로 새로 싣고 기존 것은 `delete_device`(ask) — 또는 사용자가 세트를 다시 연다). `.amxd` 껍데기는 파라미터 구조와 무관하므로 다시 저장할 일이 없다. [미검증] bpatcher 안의 `live.*` 파라미터가 LOM `parameters`에 보이는지 — AV-1 3단계에서 `get_device`로 확인. 안 보이면 껍데기에 파라미터를 두고 bpatcher로 값을 전달하는 구조로 바꾼다(껍데기를 파라미터 변경 때마다 사용자가 다시 저장해야 하므로 `params.json` 동결 시점을 AV-5로 미룬다).
- **사용자가 직접 하는 Max/Live 단계:** (1) 껍데기 `.amxd` 3개를 Max 에디터에서 만들어 저장, (2) 카메라 권한(시스템 설정 → 개인정보 보호 → 카메라에 Live와 터미널 허용), (3) 디스플레이 배치·프로젝터 "게임 모드", (4) 지연 슬로모 측정, (5) 소리·그림 확인.

## 6. Claude가 다룰 파라미터

### 6.1 `AV Render` (42개, 모두 Automated and Stored, 이름은 `_parameter_longname`)

| 그룹 | 이름 | 형·범위·단위 | 기본 | enum 항목 |
|---|---|---|---|---|
| Output | `Display` | menu | 2 | Main, 2, 3, 4 |
| | `Fullscreen` | toggle | off | |
| | `Render Scale` | float 0.5–1.0 | 1.0 | |
| | `Audio Delay` | float 0–120 ms | 0 | |
| | `Test Pulse` | toggle | off | |
| Scene | `Main` | menu | Waveform | Off, Waveform, Spectrum, Lissajous, Curve, Particles |
| | `Background` | menu | Black | Black, Spectrogram, Field, Camera |
| | `Boxes` | menu | Off | Off, Tracks, Bands, Notes, Camera, Camera+Tracks |
| | `HUD` | menu | Off | Off, Grid, Axes, Full |
| | `Intensity` | float 0–100 % | 70 | |
| | `Decay` | float 0–100 % | 20 | (잔상·트레일) |
| Scope | `Scope Source` | menu | Master | Master, Slot 1 … Slot 16 |
| | `Scope Zoom` | int 1–16 | 1 | |
| | `Spectrum Range` | menu | Log | Linear, Log |
| Curve | `Curve` | menu | Rose | Rose, Harmonograph, Spirograph, Lissajous 3D, Butterfly, Superformula |
| | `Coef A`/`Coef B`/`Coef C`/`Coef D` | float 0–10 | 3/2/1/0 | 식별 의미는 `curves.js` 머리 주석과 스킬 표 |
| | `Curve Mod` | menu | RMS | None, RMS, Low, Mid, High, Onset, Beat |
| | `Mod Depth` | float 0–100 % | 50 | |
| | `Spin` | float −1–1 | 0.1 | 회전/초 |
| Field | `Field` | menu | Lorenz | Vector, Noise Flow, Lorenz, Rossler, Aizawa, Thomas |
| | `Particles` | int 100–20000 | 4000 | |
| | `Field Speed` | float 0–200 % | 100 | |
| | `Field Scale` | float 0.1–10 | 1 | |
| | `Field Mod` | menu | Low | (Curve Mod와 같음) |
| Color | `Palette` | menu | Neon | Mono, Neon, Heat, Ice, Rainbow, Track |
| | `Hue` | float 0–360 ° | 200 | |
| | `Saturation`/`Brightness` | float 0–100 % | 80/100 | |
| | `Line Width` | float 1–8 px | 2 | |
| | `Glow` | float 0–100 % | 30 | |
| Box | `Box Label` | menu | Name | Off, Name, Level, Note, All |
| | `Box Smooth` | float 0–100 % | 50 | |
| | `Cam Sensitivity` | float 0–100 % | 40 | |
| | `Cam Min Area` | float 0–10 % | 0.5 | |
| | `Detect` | menu | Motion | Motion, Person |
| | `Camera` | toggle | off | (`jit.grab open/close`) |
| | `Camera Index` | int 0–7 | 0 | |
| | `Cam Mirror` | toggle | on | |
| HUD | `Grid Div` | int 2–32 | 8 | |

이름 규칙: 정규화(소문자·영숫자) 뒤 서로 같거나 접두 충돌이 없도록 `test_params.py`가 `resolve_param`의 6단계를 그대로 흉내 내 **모든 이름이 1단계(정확 일치)에서 유일하게 풀리는지** 검사한다. Claude 호출 예: `set_device device=<path> params={"Main": {"item": "Spectrum"}, "Background": {"item": "Spectrogram"}, "Boxes": {"item": "Bands"}, "Hue": {"text": "320"}, "Decay": {"norm": 0.6}}`. [미검증] M4L `live.menu` 파라미터의 `value_items`가 LOM에 채워지는지(비어 있으면 `str_for_value` 비교로 `text`가 동작 — Phase 3 작업 세션에서 고친 경로). AV-1 3단계에서 `get_device names=["Main"]`의 `items`로 확인.

### 6.2 `AV Send` / `AV Notes`

| 장치 | 이름 | 범위 | 기본 |
|---|---|---|---|
| Send | `Slot` | int 0–16 (0 = Auto) | 0 |
| | `Gain` | float −24–24 dB | 0 |
| | `Low Split` | float 60–500 Hz | 200 |
| | `High Split` | float 1–8 kHz | 2 |
| | `Send` | toggle | on |
| Notes | `Slot` | int 0–16 | 0 |
| | `Send` | toggle | on |

### 6.3 프리셋(스킬 레시피, 장치 파라미터 아님)
`oscilloscope`(Main Waveform, HUD Grid, Palette Mono), `spectral`(Spectrum + Background Spectrogram + Boxes Bands), `attractor`(Particles, Field Lorenz, Decay 80, Palette Neon), `harmonograph`(Curve Harmonograph, Coef 3/2/1/0.3, Curve Mod Low), `tracker`(Background Camera, Boxes Camera+Tracks, Box Label All, HUD Axes), `notes-grid`(Boxes Notes, HUD Grid, Palette Track). 각 레시피는 `set_device` 한 번이다.

## 7. 단계 분할

각 단계는 `docs/design/av-N.md` 하나, 구현 순서는 "생성기·JS·셰이더 → 오프라인 테스트 → Live 확인 → `api-findings` 기록".

| 단계 | 내용 | 산출 | 오프라인 테스트 | 사용자 Live 확인 | 완료 조건 |
|---|---|---|---|---|---|
| **AV-1 기반** | 생성기·`objects.json`·`params.json`, 껍데기 3개, `jit.world` 전체화면·Display, `AV Send`→`av_feat`/`av_wave`/`av_spec` 공유, 마스터 Waveform·Spectrum·Lissajous·Spectrogram, `Audio Delay`, `Test Pulse`, fps 표시(Device View 코멘트 + HUD) | `m4l/gen`, `AVRender_main.maxpat`, `AVSend_main.maxpat`, `feat.js`, `av_scroll.jxs`, `install.sh` 변경, `docs/av-setup.md` | `test_build.py`(patchline 무결성, 중복 id, `---av` 컨텍스트 이름, bpatcher 참조 파일 존재), `test_params.py`(params.json ↔ maxpat의 `live.*` longname 집합 동일, 이름 충돌 없음), `feat.test.js` | (1) 최소 장치(jit.world+gridshape)만으로 버퍼 128/256/512에서 fps와 Live UI 반응, 전체화면·해제·창 닫힘 크래시 여부, (2) `av_feat` 공유, (3) `get_device`로 파라미터 42개·`items`, (4) 슬로모 지연 5회 | fps ≥ 45 @256, 크래시 0, 지연 중앙값 ≤ 60 ms(아니면 `Audio Delay` 값 기록), `set_device {"Main": {"item": "Spectrum"}}`가 화면을 바꾼다 |
| **AV-2 곡선·HUD** | `curves.js` 6종(2048점, Coef A~D, Mod, Spin), `jit.fill`→mesh, HUD(Grid/Axes/Full: 격자·축·수치 라벨·크로스헤어·fps·BPM·`plugsync~` 비트), `Intensity`/`Decay`(`av_decay.jxs` 피드백) | `curves.js`, `hud.js`, `av_decay.jxs` | `curves.test.js`(각 식의 점 개수·범위·대칭성, Coef 0에서 퇴화 안 함), `labels.test.js`(dB·Hz·노트 이름 형식) | 곡선 6종 화면 확인, HUD 글자 읽힘, Decay 80에서 fps 유지 | 레시피 `harmonograph`·`oscilloscope`가 `set_device` 한 번으로 재현, fps 변화 < 10 % |
| **AV-3 필드·입자** | GPU ping-pong 입자(`av_particles.jxs`), 필드 6종(벡터장·노이즈·Lorenz·Rössler·Aizawa·Thomas), `Field Mod`; mesh 텍스처 입력 실패 시 `fields.js` CPU 폴백 | `av_particles.jxs`, `fields.js` | `fields.test.js`(어트랙터 1000 스텝 발산 없음, 노이즈 결정성) | 20000 입자 fps, 폴백 여부 | `attractor` 레시피 fps ≥ 45 @256 (GPU) 또는 ≥ 30 (CPU 5000) |
| **AV-4 박스** | `AV Notes` 장치, `av_notes`, `layout.js`(Tracks/Bands/Notes), 라벨 풀, 카메라(`jit.grab`, `av_diff.jxs`, `blobs.js`, `tracker.js`), `scripts/av_detect.py` + `udpreceive`, Camera+Tracks 라벨 | `AVNotes_main.maxpat`, `layout.js`, `blobs.js`, `tracker.js`, `av_diff.jxs`, `av_detect.py` | `layout.test.js`(N 슬롯 등분·라벨 문자열), `blobs.test.js`(합성 마스크 → 박스 수·좌표), `tracker.test.js`(ID 유지·EMA·소멸), `av_detect.py --selftest`(OSC 인코딩) | 카메라 권한, 동시 접근, 모션 박스 지연 슬로모, `Detect Person`에서 사람 박스 | 모션 ≤ 150 ms, ML ≤ 200 ms(중앙값), `notes-grid`·`tracker` 레시피 동작 |
| **AV-5 Claude 통합** | `params.json` 동결, `av-visuals` 스킬(도구 순서·레시피 표·"박스 라벨에 트랙 이름" 같은 요청 처리), `CLAUDE.md` 규칙 10, PLAN.md 절, 브라우저 인덱스 재생성, 평가 프롬프트 | `.claude/skills/av-visuals/SKILL.md`(≤ 100줄), 문서 | `test_params.py`가 스킬 표를 `params.json`에서 생성한 것과 비교(`m4l/gen/build.py --skill-table`) | `produce.sh` 세션 평가 4개(아래) | 4개 중 3개 pass |

AV-5 평가 프롬프트: (1) "AV Render를 마스터에 싣고 프로젝터(디스플레이 2)에 전체화면으로 스펙트럼 띄워줘" → `browser_search` → `load_browser_item track=master` → `set_device`(Display 2, Fullscreen, Main Spectrum) → `get_device`로 확인; (2) "드럼·베이스·코드 트랙마다 AV Send 붙이고 트랙 박스 보여줘" → batch(`load_browser_item`×3 + `set_device Boxes=Tracks`), undo 안내 "Cmd+Z 4번"; (3) "코러스에서 입자로 바뀌게 자동화" → `set_automation`으로 `Main`(quantized, `item`)을 Session 클립 엔벨로프에 — [미검증] quantized 파라미터 엔벨로프(Phase 3 미검증 항목 그대로), 실패하면 사용자가 Live에서 수동; (4) "색을 주황으로, 잔상 늘려" → `set_device {"Hue": {"text": "30"}, "Decay": {"norm": 0.8}}`.

## 8. CLAUDE.md·PLAN.md와의 관계

- 충돌 없음: "공식 Live API만, UI 자동화 없음"은 **Claude가 Live를 조작하는 경로**에 대한 규칙이다. M4L 장치는 프로젝트가 만드는 콘텐츠이고, Claude는 그 장치를 LOM 파라미터(`set_device`)로만 다룬다. 장치 로드도 `load_browser_item`(API)이다. 외부 검출 스크립트는 Live를 조작하지 않는다(Max에 UDP만 보낸다).
- PLAN.md에 추가할 문장(Phase 6 뒤 "AV 트랙" 절): "라이브 오디오 비주얼은 M4L 장치(`m4l/AVRender`, `AVSend`, `AVNotes`)로 만든다. Claude는 장치 파라미터만 LOM으로 바꾸고 실시간 렌더 경로에는 끼지 않는다. 새 MCP 도구는 없다. 장치 소스는 텍스트(.maxpat 생성물, .js, .jxs)이고 `.amxd`는 사용자가 Max 에디터에서 한 번 저장하는 껍데기다. 사람·물체 검출만 외부 Python(`scripts/av_detect.py`)이 OSC로 보낸다. 상세: `docs/design/av-1.md`~`av-5.md`." 또한 "API로 안 되는 것" 목록에 "`.amxd` 저장·freeze, 카메라 권한, 디스플레이 배치는 사용자가 한다"를 덧붙인다.
- CLAUDE.md 조작 규칙 10(AV-5): "비주얼은 `AV Render`(마스터)·`AV Send`(트랙) 장치의 파라미터를 `set_device`로 바꾼다(enum은 `item`). 레시피·파라미터 표는 `.claude/skills/av-visuals/SKILL.md`. `Fullscreen`·`Display`·`Camera`는 사용자가 요청할 때만 바꾼다."

## 9. 안전·오류 처리

- 창·카메라는 사용자가 켜야 열린다: `Fullscreen`·`Camera` 기본 off. `Camera Index`에 장치가 없으면 `jit.grab` 오류를 Device View 코멘트에 띄우고 `Camera`를 끈다. `AV Render`가 둘이면 두 번째는 창을 열지 않는다(3.2절).
- 세트 로드 중 파라미터 복원 순서 문제(Display보다 Fullscreen이 먼저 올 수 있음): 모든 창 조작은 `live.thisdevice` bang 뒤 1초 지연 큐에서만 한다.
- 오디오 안전: `Audio Delay`는 `delay~` 하나뿐이고 분석 체인은 출력에 섞이지 않는다. `Test Pulse` 클릭은 −12 dB 고정, 끄면 즉시 멈춤. `AV Send`는 `plugin~→plugout~` 직결이라 분석이 실패해도 소리가 끊기지 않는다.
- 성능 안전: `Particles` 상한 20000(CPU 폴백 5000), 라벨 32개, 카메라 640×360 고정, readback 160×90 고정. fps < 30이 3초 이어지면 HUD에 경고를 띄운다(자동으로 파라미터를 바꾸지 않는다).
- Claude 측: `set_automation`을 `Fullscreen`·`Display`·`Camera`·`Test Pulse`에 쓰지 않는다(스킬 규칙). `delete_device`는 기존대로 ask.

## 10. 미검증 항목과 검증·대안

| 항목 | 검증 | 실패 시 |
|---|---|---|
| 번들 Max 버전 ≥ 9.1 | Max 에디터 About / Log.txt | 9.0이면 `@filter` 미사용, 9 미만이면 `v8`→`js` |
| M4L 안 `jit.world` fps(Live UI 스레드, 버퍼 의존)·전체화면 크래시 | AV-1 1단계 최소 장치, 버퍼 128/256/512 | fps < 45 @256: 외부 Max 9 런타임(무인증 Max는 패치 실행 가능 [미검증])에 같은 `.maxpat`을 열고 `jit.net.send`/UDP로 특징 전달, 오디오는 BlackHole 루프백 — 별도 설계로 되돌린다 |
| named `jit.matrix` 장치 간 공유, `jit.poke~` 교차 장치 쓰기 | AV-1 2단계 | `send`/`snapshot~` 메시지 대안(1~16 ms 추가) |
| bpatcher 안 `live.*`가 LOM `parameters`에 보임, `value_items` 채워짐 | AV-1 3단계 `get_device` | 껍데기에 파라미터 이동 / `text`로 지정 |
| Live가 `.amxd` 폴더를 검색 경로에 넣음 | Max 콘솔 "can't find file" | `~/Documents/Max 9/Library` 심링크 |
| `jit.world` `key` 출력, 창과 Live 포커스·Space 동작 | AV-1 체크리스트 | `Fullscreen` 파라미터로만 해제, 사용자 안내 |
| `jit.gl.mesh` 텍스처 정점 입력(GPU 입자) | AV-3 1단계 | CPU `fields.js` 5000 |
| macOS 카메라 동시 접근(Live + Python), Live의 카메라 권한 프롬프트 | AV-4 | 두 번째 카메라 / Syphon 경유 |
| mediapipe arm64 휠·추론 시간 | `av_detect.py --bench` | `ultralytics` YOLOv8n(`mps`)로 교체 |
| quantized 파라미터 클립 엔벨로프 | AV-5 평가 3 | 사용자 수동, 스킬에 기록 |
| `jit.gl.text` 32개의 프레임 비용 | AV-4 fps | 라벨 16개로 축소 |

## 11. 구현 순서(AV-1)

1. `objects.json`·`build.py`·`test_build.py`(빈 패치 → 로드 가능한 최소 `.maxpat`) → 2. 최소 `AVRender_main.maxpat`(jit.world + gridshape + Display/Fullscreen) → 사용자: 껍데기 저장, fps·전체화면 체크리스트(여기서 0절 7번 결정 분기) → 3. `AVSend` 분석 체인 + `av_feat` 공유 검증 → 4. 마스터 스코프 4종 + 파라미터 전부 + `get_device` 확인 → 5. `Audio Delay`·`Test Pulse` → 사용자 슬로모 측정 → 6. `api-findings.md`·`progress.md` 기록, AV-2 설계 요청.

## 참고 자료

- Jitter and Max for Live (Cycling '74): https://docs.cycling74.com/max8/vignettes/jitter_and_Max_for_Live
- Live symbols / shared namespace between devices: https://docs.cycling74.com/max7/vignettes/live_symbols
- send reference (latency between devices): https://docs.cycling74.com/max8/refpages/send
- Max 9.0.0 / 9.1.0 / 9.1.1 Release Notes: https://cycling74.com/releases/max/9.1.0
- Live 12 Beta Release Notes (12.4b14, Max 9.1.4): https://www.ableton.com/ja/release-notes/live-12-beta/
- jit.world and Ableton in fullscreen (forum): https://cycling74.com/forums/jit-world-and-ableton-in-fullscreen
- fullscreen goes to black in primary screen in max 9 (forum): https://cycling74.com/forums/fullscreen-goes-to-black-in-primary-screen-in-max-9
- Syphon package: https://cycling74.com/packages/syphon
