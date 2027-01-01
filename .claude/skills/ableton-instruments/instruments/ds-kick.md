# DS Kick

## 식별
- 키: `DS Kick`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.1.6 DS Kick, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. Live에서 소리로 확인한 줄은 없다.
- 싣기: load_browser_item

## 신호 흐름
킥 소리를 내는 드럼 신스다. 사인파의 음정을 빠르게 움직여 킥을 만든다. `Pitch`가 몸통의 높이를, `Env`가 음정이 움직이는 양을 정한다. `Attack`이 시작을 부드럽게 하고 `Click`이 시작에 딱 소리를 더한다. `Overtone`이 배음을, `overdrive`가 찌그러짐을 더하고 `Volume`으로 나간다. 처음 실으면 높이는 43.31 Hz이고 배음, 찌그러짐, 클릭은 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 음정 | `Pitch` | 30~200 (표시 30.00~200.00, 단위 Hz, 처음 43.31, raw 115가 46.87) | 킥의 높이. raw 값과 표시가 다르므로 `text`로 쓴다 |
| 음정이 움직이는 양 | `Env` | 0~100 (0~100 %, 처음 47.4 %, raw 50이 57.4 %) | 음정 모듈레이션의 양. 높일수록 타격이 뚜렷해지는 것으로 본다 [미검증] |
| 소리 길이 | `Decay` | 0~100 (0~100 %, 처음 48.2 %, raw 50이 57.4 %) | 높일수록 길게 울린다. raw 값과 표시가 다르므로 `text`로 쓴다 |
| 시작의 빠르기 | `Attack` | 0~100 (0~100 %, 처음 0 %) | 높일수록 사인파의 시작이 부드러워진다 |
| 클릭 | `Click` | Off/On (처음 Off) | 켜면 시작에 짧은 클릭이 더해져 타격이 날카로워진다 |
| 배음 | `Overtone` | 0~100 (0~100 %, 처음 0 %) | 높일수록 배음이 늘어 작은 스피커에서도 잘 들린다. 장치 화면의 이름은 OT다 |
| 찌그러짐 | `overdrive` | 0~100 (0~100 %, 처음 0 %) | 높일수록 더 찌그러진다. LOM 이름은 첫 글자가 소문자다. 장치 화면의 이름은 Drive다 |
| 위상 되돌리기 | `PhaseReset` | val1, val2 (처음 val1) | 매뉴얼에 없다. 이름으로는 칠 때마다 사인파를 같은 자리에서 시작하게 하는 스위치로 짐작한다. 어느 쪽이 켜짐인지 모른다 [미검증] |
| 장치 출력 음량 | `Volume` | -70~6 (-inf dB~6 dB, 처음 -6 dB, raw -32가 -9.5 dB) | 악기 전체의 출력. raw 값과 표시가 다르므로 `db`로 쓴다 |

## 헷갈리는 이름
- "펀치"나 "타격감"에 닿는 것이 셋이다. 음정이 떨어지는 느낌은 `Env`, 날카로운 시작은 `Click`, 시작이 무뎌졌다면 `Attack`을 0 %로 되돌린다.
- `Attack`을 올리면 타격이 세지는 것이 아니라 부드러워진다.
- `Env`는 음량 엔벨로프가 아니라 음정이 움직이는 양이다. 길이는 `Decay`다.
- `Overtone`과 `overdrive`는 다르다. `Overtone`은 배음을 더하고 `overdrive`는 소리를 찌그러뜨린다.
- `Pitch`에 숫자만 쓰면 Hz가 아니다. raw 50은 약 30 Hz다. `{"text": "50"}`처럼 쓴다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

긴 서브 킥
낮고 길게 울린다.

```json
{"Pitch": {"text": "42"}, "Env": {"text": "35 %"}, "Decay": {"text": "80 %"}, "Click": {"item": "Off"}, "overdrive": {"text": "0 %"}}
```

단단한 하우스 킥
클릭을 켜고 길이를 줄인다.

```json
{"Pitch": {"text": "50"}, "Env": {"text": "60 %"}, "Decay": {"text": "45 %"}, "Click": {"item": "On"}, "Overtone": {"text": "15 %"}, "overdrive": {"text": "10 %"}}
```

거친 킥
찌그러뜨리고 음량을 낮춘다.

```json
{"Pitch": {"text": "48"}, "Env": {"text": "65 %"}, "Decay": {"text": "55 %"}, "Click": {"item": "On"}, "Overtone": {"text": "35 %"}, "overdrive": {"text": "60 %"}, "Volume": {"db": -10}}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="DS Kick"`의 `browser` 값을 보고 `browser_search`로 `DS Kick`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 건반의 음높이가 소리의 음정을 바꾸는지는 매뉴얼에 없다 [미검증]. 음정은 `Pitch`로 바꾼다.
- 음정이 떨어지는 시간을 따로 정하는 파라미터가 없다.
- 장치 화면의 위쪽 절반을 누르면 소리를 미리 들을 수 있다. 사용자가 한다.
