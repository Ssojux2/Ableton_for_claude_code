# Align Delay

## 식별
- 키: `Align Delay`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 15개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.2.1 Align Delay, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 쓰임새
- 쓰는 곳: 좌우 채널이나 트랙의 시간을 아주 조금 늦춰 맞춘다. 마이크나 스피커의 거리 차이를 맞추고, 좌우를 조금 벌리는 데도 쓴다.
- 놓는 자리: 늦출 트랙에 직접 넣는다. 리턴에는 보통 두지 않는다.
- 레벨: 바꾸지 않는다
- Dry/Wet: 없음

## 신호 흐름
들어온 소리를 왼쪽과 오른쪽 채널마다 정한 만큼 늦춰서 내보낸다. 늦추는 양은 `Mode`에 따라 시간, 샘플, 거리 가운데 하나로 정한다. 거리로 정하면 소리의 빠르기로 시간을 셈하고, 기온이 그 셈에 들어간다. `Link L/R`을 켜면 왼쪽 값이 오른쪽에도 쓰인다. 되먹임과 필터는 없다. 처음 실으면 `Mode`는 Time이고 늦추는 양은 모두 0이다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 양을 정하는 방식 | `Mode` | Time, Samples, Distance (처음 Time) | 늦추는 양을 무엇으로 정할지. 고른 방식의 파라미터만 듣는다. 장치 화면의 이름은 Delay Mode다 |
| 시간으로 늦추기 | `Left ms`, `Right ms` | 0~100 (표시 0.00~100.00, 단위 ms, 처음 0, raw 50이 25.00) | `Mode`가 Time일 때 채널마다 늦추는 시간. 영상 장비와 맞추거나 좌우를 조금 벌리는 데 쓴다. raw 값과 표시가 다르므로 `text`로 쓴다 |
| 샘플로 늦추기 | `Delay L Smp`, `Delay R smp` | 0~200 샘플 (처음 0) | `Mode`가 Samples일 때 채널마다 늦추는 샘플 수. 다른 장치가 만든 지연을 맞추는 데 쓴다. 오른쪽 이름의 smp는 소문자다 |
| 거리로 늦추기(미터) | `Left meter`, `Right meter` | 0~100 (표시 0.00~100.00, 단위 m, 처음 0, raw 50이 25.00) | `Mode`가 Distance이고 `DistUnit`이 m일 때 채널마다의 거리. 떨어진 스피커의 시간 차이를 맞추는 데 쓴다. `text`로 쓴다 |
| 거리로 늦추기(피트) | `Left Feet`, `Right Feet` | 0~328.08 (표시 0.00~328.08, 단위 ft, 처음 0, raw 164.04가 82.02) | `Mode`가 Distance이고 `DistUnit`이 ft일 때 채널마다의 거리. `text`로 쓴다 |
| 거리의 단위 | `DistUnit` | m, ft (처음 m) | 미터와 피트 가운데 고른다 |
| 기온 | `Celsius`, `Fahrenheit` | -20~60 (표시 -20.00~60.00, 처음 20.00), -4~140 (표시 -4.00~140.00, 처음 68.00) | `Mode`가 Distance일 때 쓰는 공기의 온도. 따뜻할수록 소리가 빨라서 같은 거리라도 덜 늦춘다. raw 값과 표시가 다르므로 `text`로 쓴다 |
| 기온의 단위 | `TempUnit` | C, F (처음 C) | 섭씨와 화씨 가운데 고른다 |
| 좌우 묶기 | `Link L/R` | Off/On (처음 Off) | 켜면 왼쪽 값이 오른쪽에도 쓰이고 오른쪽 파라미터는 듣지 않는다 |

## 헷갈리는 이름
- 늦추는 양의 파라미터가 여덟 개다. `Mode`와 `DistUnit`에 맞는 한 쌍만 듣는다. 다른 쌍에 쓰면 소리가 그대로다.
- `Left ms`에 숫자만 쓰면 생각한 시간이 아니다. raw 50은 25 ms다. `{"text": "10"}`처럼 쓴다.
- 한 단위를 바꿀 때 다른 단위의 값(`Left meter`와 `Left Feet`, `Celsius`와 `Fahrenheit`)이 따라 바뀌는지는 확인하지 못했다 [미검증]. 쓰는 단위의 값을 직접 쓴다.
- 메아리를 만드는 장치가 아니다. 되풀이가 필요하면 `Delay`나 `Echo`를 쓴다.
- 트랙 전체를 앞뒤로 미는 것은 트랙의 Track Delay다. 이 장치는 소리를 늦출 수만 있고 당길 수 없다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

좌우 벌리기
오른쪽만 조금 늦춰 넓게 들리게 한다. 모노로 들을 때 얇아지는지 확인한다.

```json
{"Mode": {"item": "Time"}, "Link L/R": {"item": "Off"}, "Left ms": {"text": "0"}, "Right ms": {"text": "12"}}
```

떨어진 스피커 맞추기
앞 스피커를 10 m 뒤의 스피커에 맞춘다.

```json
{"Mode": {"item": "Distance"}, "DistUnit": {"item": "m"}, "TempUnit": {"item": "C"}, "Celsius": {"text": "25"}, "Link L/R": {"item": "On"}, "Left meter": {"text": "10"}}
```

샘플 단위로 맞추기
두 채널을 64샘플 늦춘다.

```json
{"Mode": {"item": "Samples"}, "Link L/R": {"item": "On"}, "Delay L Smp": 64}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="Align Delay"`의 `browser` 값을 보고 `browser_search`로 `Align Delay`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 시간은 100 ms, 샘플은 200개까지다.
- 원음과 섞는 파라미터가 없다. 늦춘 소리를 원음과 겹치려면 `Audio Effect Rack`에서 체인을 나눈다.
- 템포에 맞춘 시간은 고를 수 없다.
