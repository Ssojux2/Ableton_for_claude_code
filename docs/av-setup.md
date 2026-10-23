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
6. 크래시 확인: 렌더 창의 닫기 버튼으로 창을 닫는다. 장치를 지운다. 장치를 다시 올린다. Live가 멈추거나 꺼지면 바로 알려 준다(`~/Library/Preferences/Ableton/Live 12.4.6/Log.txt`).
7. 오류 확인: 장치 제목 줄의 편집 버튼으로 Max 에디터를 열고 Max Console(Window > Max Console)에 빨간 줄이 있으면 그대로 옮겨 적는다. 확인한 뒤에는 **저장하지 말고** 닫는다. 에디터를 연 상태에서 "_ob3d does not allow multiple bindings"가 뜨는 것은 알려진 현상이다. 에디터를 닫고 장치를 다시 올린다.
8. Claude Code 세션에서 `get_device`로 장치를 읽어 파라미터 5개(`Display`, `Fullscreen`, `Display Link`, `Sync`, `Target FPS`)와 `Display`의 `items`가 보이는지 확인한다. (2026-10-23 첫 로드에서 확인했다. 그때 이름이 short name으로 보이던 문제는 고쳤다.)

결과(표, 전체화면·크래시·콘솔 오류, `get_device` 결과)를 알려 주면 `docs/api-findings.md`의 "AV" 절에 기록하고 다음 단계(AV Send 분석 공유)로 간다.

## 사용자가 직접 하는 단계 (API로 안 됨)

- 디스플레이 배치, 프로젝터의 "게임 모드" 설정
- Live 자체를 macOS 전체화면(초록 버튼)으로 쓰지 않기. 렌더 창이 다른 Space로 가려질 수 있다.
- 카메라 권한(AV-4): 시스템 설정 > 개인정보 보호 및 보안 > 카메라에서 Live 허용
- 지연 측정(AV-1 6단계): iPhone 240 fps 슬로모로 `Test Pulse` 촬영
