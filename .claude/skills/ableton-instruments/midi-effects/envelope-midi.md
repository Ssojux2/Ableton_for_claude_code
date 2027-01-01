# Envelope MIDI

## 식별
- 키: `Envelope MIDI`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 16개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.3.1 Envelope MIDI, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 쓰임새
- 쓰는 곳: 노트를 칠 때마다 필터나 이펙트의 양을 엔벨로프로 움직인다. 엔벨로프가 모자란 악기에 하나 더 붙일 때 쓴다.
- 놓는 자리: 악기 앞에 넣는다. 움직일 대상은 보통 그 악기나 뒤의 이펙트다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
MIDI 노트가 들어올 때마다 ADSR 엔벨로프를 돌려 사용자가 고른 파라미터를 움직인다. 노트가 시작하면 `Attack` 동안 꼭대기까지 오르고, `Decay` 동안 `Sustain`까지 내려와 머물고, 노트가 끝나면 `Release` 동안 0으로 돌아간다. `Time`이 전체 길이를 늘이거나 줄이고 `Amount`가 대상에 거는 양을 정한다. `Loop Mode`로 되풀이하는 방식을 고른다. 노트는 그대로 악기로 지나가는 것으로 본다 [미검증].

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 움직일 대상 고르기 | 없음 | - | 사용자가 장치 화면의 Map 버튼을 누르고 움직일 파라미터를 누른다. 오른쪽 위의 버튼으로 Map 칸을 더 펼치면 여덟 개까지 고른다. 옆의 버튼으로 푼다 |
| 움직이는 방식과 폭 | 없음 | - | 사용자가 장치 화면에서 고른다. Modulation(처음 값)은 대상의 지금 값을 기준으로 움직이고, 방향(Bipolar, Unipolar)과 양을 대상마다 정한다. Remote Control은 대상의 값을 통째로 맡고, 움직일 범위를 Min과 Max로 정한다 |
| 움직이는 양 | `Amount` | 0~100 (0~100 %, 처음 100 %) | 이어진 모든 대상에 거는 양. 0 %면 움직이지 않는다 |
| 오르는 시간 | `Attack` | 0.1~20000 (0.10 ms~20 s, 처음 5 ms, raw 5000이 약 78 ms, 10000이 1.25 s) | 노트가 시작한 뒤 꼭대기까지 오르는 시간 |
| 내려오는 시간 | `Decay` | 1~20000 (1 ms~20 s, 처음 333 ms, raw 5000이 약 79 ms, 10000이 1.25 s) | 꼭대기에서 `Sustain`까지 내려오는 시간 |
| 머무는 높이 | `Sustain` | -70~0 (-inf dB~0 dB, 처음 -6 dB, raw -35가 -7.3 dB) | 노트를 누르고 있는 동안 머무는 높이. 0 dB가 꼭대기와 같다. `db`로 쓴다 |
| 돌아가는 시간 | `Release` | 1~20000 (1 ms~20 s, 처음 333 ms, raw 5000이 약 79 ms, 10000이 1.25 s) | 노트가 끝난 뒤 0으로 돌아가는 시간 |
| 구간의 휘는 정도 | `Attack Slope`, `Decay Slope`, `Release Slope` | -100~100 (-100~100 %, 처음 0 %) | 각 구간의 선을 휜다. 0 %는 곧은 선으로 본다. 부호마다 어느 쪽으로 휘는지는 매뉴얼에 없다 [미검증] |
| 전체 길이 | `Time` | 0.01~4 (표시 0.01~4.00, 처음 1.00, raw 2가 0.92) | 엔벨로프 전체의 길이에 곱하는 값. 1.00이면 정한 시간 그대로다. 크면 늘어나고 작으면 줄어든다. raw 값과 표시가 다르므로 `text`로 쓴다. 장치 화면의 이름은 Global Time이다 |
| 벨로시티 따르기 | `Velocity` | Off/On (처음 On) | 켜면 약한 노트일수록 꼭대기가 낮아져서 대상이 덜 움직인다 |
| 누르는 동안 머물기 | `Sustain Mode` | Off/On (처음 On) | 켜면 노트를 떼기 전까지 `Sustain`에 머문다. 끄면 노트 길이와 상관없이 `Attack`과 `Decay`를 지나 바로 돌아간다. 장치 화면의 이름은 Sustain이다 |
| 되풀이 방식 | `Loop Mode` | Free, Sync, Loop, Echo (처음 Free) | Free는 노트마다 한 번 돈다. Sync는 `Sync Rate`의 박자마다 다시 돈다. Loop는 `Time`이 정한 길이로 되풀이한다. Echo는 `Echo Time`마다 메아리처럼 되풀이한다 |
| 박자 간격 | `Sync Rate` | 1/48, 1/32, 1/24, 1/16, 1/12, 1/8, 1/6, 1/4, 1/3, 1/2, 1, 2, 3, 4, 6, 8 (처음 1/2) | `Loop Mode`가 Sync일 때 다시 도는 간격 |
| 메아리 간격 | `Echo Time` | 0~1000 (0 ms~1 s, 처음 0 ms) | `Loop Mode`가 Echo일 때 되풀이하는 간격. 장치 화면의 이름은 Env Echo Time이다 |
| 메아리가 남는 정도 | `Env Feedback` | 0~100 (0~100 %, 처음 0 %) | `Loop Mode`가 Echo일 때 되풀이마다 다음으로 넘기는 양. 높일수록 오래 되풀이된다 |

## 헷갈리는 이름
- `Sustain`과 `Sustain Mode`는 다르다. `Sustain`은 높이(dB)이고 `Sustain Mode`는 머물지 정하는 스위치다. 장치 화면에서는 둘 다 Sustain이다.
- `Time`은 시간이 아니라 배율이다. 오르는 시간은 `Attack`이다.
- `Attack`, `Decay`, `Release`에 숫자만 쓰면 ms가 아니다. raw 5000이 약 78 ms다. `{"text": "50 ms"}`처럼 쓴다.
- 악기의 음량 엔벨로프가 아니다. 대상을 잇지 않으면 소리가 그대로다.
- 이 장치로 움직이는 파라미터는 방식에 따라 다르다. Modulation이면 `set_device`로 그 파라미터의 기준값을 계속 바꿀 수 있다. Remote Control이면 손으로 바꿀 수 없다. `set_device`로 쓰면 어떻게 되는지는 확인하지 못했다 [미검증].

## 레시피
움직일 대상을 먼저 사용자가 장치 화면의 Map 버튼으로 고른다. 대상이 없으면 아래 값을 써도 소리가 그대로다. 값은 매뉴얼과 파라미터 범위로 만든 시작점이고 소리는 확인하지 않았다 [미검증].

노트마다 열리는 필터
컷오프에 잇는다. 빠르게 열리고 천천히 닫힌다.

```json
{"Loop Mode": {"item": "Free"}, "Attack": {"text": "5 ms"}, "Decay": {"text": "400 ms"}, "Sustain": {"db": -18}, "Release": {"text": "300 ms"}, "Amount": {"text": "70 %"}}
```

천천히 부푸는 움직임
긴 코드에 쓴다. 벨로시티의 영향을 끈다.

```json
{"Loop Mode": {"item": "Free"}, "Attack": {"text": "2.00 s"}, "Decay": {"text": "1.00 s"}, "Sustain": {"db": -3}, "Release": {"text": "1.50 s"}, "Velocity": {"item": "Off"}}
```

박자마다 다시 돌기
누르고 있는 동안 1/8마다 다시 돈다.

```json
{"Loop Mode": {"item": "Sync"}, "Sync Rate": {"item": "1/8"}, "Attack": {"text": "2 ms"}, "Decay": {"text": "120 ms"}, "Sustain Mode": {"item": "Off"}}
```

메아리처럼 잦아들기
움직임이 250 ms마다 작아지며 되풀이된다.

```json
{"Loop Mode": {"item": "Echo"}, "Echo Time": {"text": "250 ms"}, "Env Feedback": {"text": "50 %"}, "Decay": {"text": "150 ms"}}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="Envelope MIDI"`의 `browser` 값을 보고 `browser_search`로 `Envelope MIDI`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 대상을 고르고 푸는 일, Modulation과 Remote Control의 선택, 대상마다의 방향·양·범위는 파라미터가 아니다. `set_device`로 바꿀 수 없으므로 사용자에게 부탁한다.
- 사용자가 Map을 할 수 없을 때는 이 장치 대신 대상 파라미터에 `set_automation`으로 클립 엔벨로프를 쓴다.
- 엔벨로프의 모양은 장치 화면에서도 끌어서 바꿀 수 있다. 그 결과는 위 파라미터에 나온다.
