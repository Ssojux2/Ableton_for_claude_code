# AV 장치 설치와 Live 확인 (AV 트랙)

설계: `docs/design/av-1.md`. 장치 소스는 `m4l/spec/*.py`, `m4l/<Dir>/js/*.js`, `m4l/<Dir>/params.json`이고, `.amxd`는 생성기가 만든다.

## 빌드와 설치

```bash
uv run --python 3.11 m4l/gen/build.py
```

```bash
bash scripts/install.sh
```

- `install.sh`는 `m4l/AVRender/AV Render.amxd`를 `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/`에 **복사**한다. Live 브라우저는 파일 symlink를 보여 주지 않는다. 그래서 다시 빌드한 뒤에는 `install.sh`도 다시 실행한다.
- 이미 세트에 올린 장치는 바뀌지 않는다. 장치를 지우고 다시 올리거나 세트를 다시 연다.
- Max 에디터에서 장치를 열고 저장하지 않는다. 저장하면 생성된 파일을 덮어쓴다. 수정은 spec과 js에서 하고 다시 빌드한다.

## AV-1 체크포인트: fps 게이트 (사용자가 직접)

이 단계는 M4L 안의 Jitter로 계속 갈지 정한다(설계 0절 7번). 버퍼 256에서 45 fps가 나오지 않으면 외부 Max 런타임 렌더로 설계를 다시 한다.

1. 빈 세트를 열고 브라우저 User Library > Presets > Audio Effects > Max Audio Effect > **AV Render**를 **Main(마스터) 트랙**에 올린다. Claude Code 세션에서는 "AV Render를 마스터에 올려줘"라고 해도 된다(`browser_search` → `load_browser_item`).
2. 1초 뒤 렌더 창(회전하는 토러스)이 `Display`로 고른 디스플레이에 뜨는지 본다. 기본값은 `2`이고, 디스플레이가 하나면 Main에 뜨고 장치에 "missing, using Main"이 표시된다.
3. 소리를 재생하면 토러스가 커지는지 본다(입력 피크).
4. 장치 오른쪽의 `fps .. worst .. ms` 값을 아래 표에 적는다. 창 왼쪽 위에도 같은 값이 나온다. Settings > Audio > Buffer Size를 바꿔 가며 잰다.

| 버퍼 | Display Link | Sync | fps | worst ms | Live UI 반응(정상/느림) |
|---|---|---|---|---|---|
| 128 | on | on | | | |
| 256 | on | on | | | |
| 512 | on | on | | | |
| 256 | off (Target FPS 60) | off | | | |
| 256 | off (Target FPS 60) | on | | | |

5. 전체화면 확인:
   - `Fullscreen`을 켜면 고른 디스플레이에서 전체화면이 되는가?
   - 끄면 창 모드로 돌아오는가?
   - 렌더 창에서 ESC를 누르면 어떻게 되는가? (`jit.world`의 `esc_fullscreen` 기본값은 1이다. 이때 장치의 `Fullscreen` 값은 따라 바뀌지 않는다.)
   - Live 창을 클릭해 포커스를 옮겨도 렌더 창이 남아 있는가?
6. 크래시 확인: 렌더 창의 닫기 버튼으로 창을 닫는다. 장치를 지운다. 장치를 다시 올린다. Live가 멈추거나 꺼지면 바로 알려 준다(Live 로그: `bash scripts/live_log.sh`가 경로를 알려준다).
7. 오류 확인: 장치 제목 줄의 편집 버튼으로 Max 에디터를 열고 Max Console(Window > Max Console)에 빨간 줄이 있으면 그대로 옮겨 적는다. 확인한 뒤에는 **저장하지 말고** 닫는다. 에디터를 연 상태에서 "_ob3d does not allow multiple bindings"가 뜨는 것은 알려진 현상이다. 에디터를 닫고 장치를 다시 올린다.
8. Claude Code 세션에서 `get_device`로 장치를 읽어 파라미터 5개(`Display`, `Fullscreen`, `Display Link`, `Sync`, `Target FPS`)와 `Display`의 `items`가 보이는지 확인한다. (2026-10-23 첫 로드에서 확인했다. 그때 이름이 short name으로 보이던 문제는 고쳤다.)

결과(표, 전체화면·크래시·콘솔 오류, `get_device` 결과)를 알려 주면 `docs/api-findings.md`의 "AV" 절에 기록하고 다음 단계(AV Send 분석 공유)로 간다.

## AV-1 나머지: 분석 공유·스코프·지연 (사용자가 직접)

준비:
1. 빌드와 설치를 다시 한다(위 "빌드와 설치").
2. 세트에 올라가 있는 옛 AV Render를 지우고 새 **AV Render**를 Main 트랙에 올린다.
3. 소리가 나는 트랙 두세 개에 **AV Send**를 하나씩 올린다(같은 폴더에 있다). AV Send 장치 오른쪽에 `slot N  트랙이름`이 보여야 한다. `Slot`이 0이면 Auto라서 트랙 순서로 슬롯이 정해진다.

확인할 것(AV Render 파라미터를 바꿔 가며 본다):

| # | 설정 | 기대 |
|---|---|---|
| 1 | `Main` = Waveform | 마스터 파형이 가로선으로 흐른다. `Scope Zoom`을 올리면 커진다 |
| 2 | `Main` = Spectrum | 왼쪽이 저음, 오른쪽이 고음인 스펙트럼 선. `Spectrum Range` Linear/Log 차이가 보인다 |
| 3 | `Main` = Lissajous | 모노 소리는 세로선, 스테레오가 넓을수록 퍼진다 |
| 4 | `Main` = Torus | 지난번 토러스 |
| 4a | `Main` = Radial (기본) | 파형 고리 두 개(바깥 L, 안쪽 R)가 돌면서 레벨에 따라 숨쉰다 |
| 4b | `Decay` 0 → 90 | 0이면 잔상 없음. 올릴수록 지난 프레임이 안쪽으로 빨려 들며 길게 남는다(터널) |
| 4c | `Glow`, `Color Drift`, `Spin` | 선 주변 번짐, 잔상 색이 천천히 무지개로 돈다, 회전 방향·속도 |
| 4d | 킥이 있는 곡 재생 | 킥마다 잔상이 앞으로 확 밀리고 색이 살짝 갈라진다 |
| 5 | `Background` = Spectrogram | 스펙트럼이 한 줄씩 흘러가는 배경 |
| 6 | `Boxes` = Tracks | **AV Send를 올린 트랙마다 막대**가 생기고 그 트랙 소리에 따라 높이가 변한다. 이게 보이면 장치 사이 데이터 공유(named `jit.matrix`)가 되는 것이다 |
| 7 | AV Send `Send` off | 그 트랙 막대가 바닥으로 내려간다. 2초쯤 뒤 막대가 사라지지는 않는다(heartbeat는 계속 돈다) |
| 8 | `Hue`, `Intensity` | 선·막대·스펙트로그램 색과 밝기가 바뀐다 |
| 9 | 각 모드에서 fps | 창 왼쪽 위 `fps`가 Torus 때와 비교해 얼마나 떨어지는지 |

지연 측정(설계 2절):
1. `Test Pulse`를 켠다. 1초마다 짧은 삑 소리와 흰 화면 한 프레임이 나온다.
2. iPhone 240 fps 슬로모로 화면과 스피커를 함께 찍는다. 흰 프레임과 소리 시작 사이 프레임 수를 센다. 5번 재서 중앙값을 낸다(1프레임 = 4.2 ms). 화면이 늦으면 + ms다.
3. 화면이 늦으면 `Audio Delay`를 그 ms만큼 올리고 다시 잰다. 소리가 함께 늦어지므로 플레이백 공연에서만 쓴다.
4. 끝나면 `Test Pulse`를 끈다.

오류 확인: Max 오류는 Live 로그에도 `Message from Max`로 남는다(`bash scripts/live_log.sh`). 그래서 Claude가 직접 읽을 수 있다. Max Console(에디터 열고 Window > Max Console)에 빨간 줄이 있으면 옮겨 적어도 된다. 특히 `jit.poke~`, `jit.gl.pix`(gen 컴파일, 후처리와 스펙트로그램 두 개), `jit.gl.node`, `fft~`, `plugphasor~`, `AVRender-unrouted` 줄을 본다. 화면이 까맣기만 하면 `Decay`를 0으로 내려 보고 그때 보이는지도 알려 준다. 확인한 뒤 **저장하지 말고** 닫는다.

알려 줄 것: 표의 1~9 결과, 지연 중앙값(ms)과 쓴 `Audio Delay`, 콘솔 오류.

## 사용자가 직접 하는 단계 (API로 안 됨)

- 디스플레이 배치, 프로젝터의 "게임 모드" 설정
- Live 자체를 macOS 전체화면(초록 버튼)으로 쓰지 않기. 렌더 창이 다른 Space로 가려질 수 있다.
- 카메라 권한(AV-4): 시스템 설정 > 개인정보 보호 및 보안 > 카메라에서 Live 허용
- 지연 측정(AV-1 6단계): iPhone 240 fps 슬로모로 `Test Pulse` 촬영
