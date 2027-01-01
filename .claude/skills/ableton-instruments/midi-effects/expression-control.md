# Expression Control

## 식별
- 키: `Expression Control`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 86개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.3.2 Expression Control, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 쓰임새
- 쓰는 곳: 세게 칠수록 밝아지거나 휠로 이펙트를 여는 것처럼, 연주 정보를 파라미터의 움직임으로 바꾼다.
- 놓는 자리: 악기 앞에 넣는다. 움직일 대상은 보통 그 악기나 뒤의 이펙트다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
벨로시티, 모듈레이션 휠, 압력 같은 연주 정보로 사용자가 고른 파라미터를 움직인다. 칸이 다섯이고 칸마다 소스 하나를 고른다. 들어온 값은 칸마다 곡선을 지나 고쳐지고, 범위에 맞춰지고, `Rise`와 `Fall`로 부드러워져서 그 칸에 이은 대상으로 간다. 처음 실으면 칸의 소스는 차례로 Velocity, Pressure, Slide, Random, Increment다. 노트는 그대로 악기로 지나가는 것으로 본다 [미검증].

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 움직일 대상 고르기 | 없음 | - | 사용자가 장치 화면에서 칸을 고르고 Map 버튼을 누른 뒤 움직일 파라미터를 누른다. 칸마다 따로 잇는다 |
| 움직이는 방식 | 없음 | - | 사용자가 장치 화면에서 고른다. Modulate는 대상의 지금 값을 기준으로 움직이고, Bipolar와 Unipolar 가운데 방향을 고른다. Remote Control은 대상의 값을 통째로 맡는다 |
| 칸마다의 소스 | `Source 1`, `Source 2`, `Source 3`, `Source 4`, `Source 5` | Velocity, Modwheel, Pitchbend, Pressure, Keytrack, Expression, Random, Increment, Slide, Sustain (처음 차례로 Velocity, Pressure, Slide, Random, Increment) | 그 칸이 따를 연주 정보. Keytrack은 음높이, Random은 노트마다 무작위, Increment는 노트마다 한 단씩 오르는 값이다 |
| Modulate의 양 | `Mod Amount` | -100~100 (-100~100 %, 처음 50 %). 인덱스 46~50 | Modulate일 때 대상을 움직이는 양. 음수면 거꾸로 움직인다. 매뉴얼에 이 이름이 없어 이름으로 짐작했다 [미검증] |
| 나가는 범위 | `Range Min` | 0~100 (0~100 %, 처음 1 %). 인덱스 61~65 | Remote Control일 때 대상이 움직이는 아래쪽 끝. 장치 화면의 이름은 Output Range의 Min이다 |
| 나가는 범위의 위쪽 | `Range Max` | 0~100 (0~100 %, 처음 100 %). 인덱스 56~60 | 대상이 움직이는 위쪽 끝. 들어오는 값이 가장 클 때 이 값이 된다. 장치 화면의 이름은 Output Range의 Max다. Modulate에서 이것과 `Mod Amount` 가운데 어느 것이 듣는지는 확인하지 못했다 [미검증] |
| 곡선의 종류 | `Curve Type` | Straight, S-Curve (처음 Straight). 인덱스 26~30 | Straight는 점 두 개, S-Curve는 점 세 개로 곡선을 그린다 |
| 곡선의 휨 | `Curve A` | -1~1 (표시 -1.00~1.00, 처음 0.00). 인덱스 1~5 | Straight에서는 곡선 전체를, S-Curve에서는 위쪽 구간을 휜다. 부호의 방향은 매뉴얼에 없다 [미검증] |
| 아래쪽 구간의 휨 | `Curve B` | -1~1 (표시 -1.00~1.00, 처음 0.00). 인덱스 6~10 | S-Curve의 아래쪽 구간을 휜다. Straight에서는 듣지 않는다 |
| 두 구간 묶기 | `Link` | Off/On (처음 On). 인덱스 11~15 | S-Curve에서 켜면 `Curve A` 하나로 두 구간을 서로 반대 방향으로 휜다. `Curve B`를 따로 쓰려면 끈다 |
| 가운데 점의 자리 | `Mid X`, `Mid Y` | 1~126 (처음 64). `Mid X`는 인덱스 36~40, `Mid Y`는 인덱스 41~45 | S-Curve에서 두 구간이 만나는 점. `Mid X`는 들어오는 값, `Mid Y`는 나가는 값이다. Straight에서는 듣지 않는다 |
| 곡선의 아래와 위 | `Min`, `Max` | 0~127 (처음 0과 127). `Min`은 인덱스 21~25, `Max`는 인덱스 16~20 | 곡선의 아래쪽 끝과 위쪽 끝. 좁히면 나오는 값이 그 사이에만 있다 |
| Increment의 단 수 | `Steps` | 1~32 (처음 8, 다섯째 칸은 10). 인덱스 31~35 | 소스가 Increment일 때 노트를 몇 번 쳐야 범위를 다 지나는지. 재생을 멈추면 처음부터 센다. 다른 소스에서는 듣지 않는다. 장치 화면의 이름은 Increment Steps다 |
| Random의 정도 | `Random Amt` | 1~100 (1~100 %, 처음 50 %). 인덱스 51~55 | 소스가 Random일 때 노트마다 달라지는 폭. 다른 소스에서는 듣지 않는다. 장치 화면의 이름은 Random Amount다 |
| 오를 때의 시간 | `Rise` | 0~1000 ms (처음 0 ms). 인덱스 71~75 | 값이 커질 때 새 값에 닿기까지의 시간 |
| 내릴 때의 시간 | `Fall` | 0~1000 ms (처음 0 ms). 인덱스 66~70 | 값이 작아질 때 새 값에 닿기까지의 시간 |
| 부드러움의 모양 | `Smooth Type` | Log, Lin (처음 Log). 인덱스 76~80 | `Rise`와 `Fall`이 값을 옮기는 모양. Log는 로그, Lin은 직선이다 |

## 헷갈리는 이름
- 이름 열여섯 개가 다섯 번씩 나온다. 이름으로 쓰면 첫째 칸에 들어간다. n번째 칸의 인덱스는 표에 적은 첫 인덱스에 n-1을 더한 값이다. 예를 들어 셋째 칸의 `Rise`는 73이다.
- 인덱스의 차례가 칸의 차례와 같다는 근거는 카탈로그다. 처음 상태에서 `Steps`는 다섯째(Increment)만, `Random Amt`는 넷째(Random)만 활성이다. 나머지 이름은 같은 차례로 짐작했다 [미검증]. 쓴 뒤에 사용자가 맞는 칸이 바뀌었는지 본다.
- `Min`, `Max`와 `Range Min`, `Range Max`는 다르다. 앞의 둘은 곡선의 끝이고 0~127이다. 뒤의 둘은 대상이 움직이는 범위이고 단위가 %다.
- 소스의 Expression은 MIDI의 익스프레션(CC 11)으로 짐작한다 [미검증]. Sustain은 페달이고 엔벨로프의 서스테인이 아니다.
- 이 장치로 움직이는 파라미터는 방식에 따라 다르다. Modulate면 `set_device`로 그 파라미터의 기준값을 계속 바꿀 수 있다. Remote Control이면 손으로 바꿀 수 없다. `set_device`로 쓰면 어떻게 되는지는 확인하지 못했다 [미검증].

## 레시피
움직일 대상을 먼저 사용자가 장치 화면의 Map 버튼으로 고른다. 대상이 없으면 아래 값을 써도 소리가 그대로다. 값은 매뉴얼과 파라미터 범위로 만든 시작점이고 소리는 확인하지 않았다 [미검증].

모듈레이션 휠을 부드럽게
첫째 칸을 휠에 맞춘다.

```json
{"Source 1": {"item": "Modwheel"}, "Curve Type": {"item": "Straight"}, "Rise": {"text": "50 ms"}, "Fall": {"text": "150 ms"}}
```

노트마다 조금씩 다르게
넷째 칸의 무작위 폭을 줄인다. 54는 넷째 칸의 `Random Amt`다.

```json
{"Source 4": {"item": "Random"}, "54": {"text": "20 %"}}
```

열여섯 번에 걸쳐 열기
다섯째 칸에서 노트를 칠 때마다 한 단씩 오른다. 35는 `Steps`, 75는 `Rise`다.

```json
{"Source 5": {"item": "Increment"}, "35": 16, "75": {"text": "80 ms"}}
```

압력에 S자 곡선
둘째 칸의 두 구간을 따로 휜다. 27은 `Curve Type`, 12는 `Link`, 2는 `Curve A`, 7은 `Curve B`다.

```json
{"Source 2": {"item": "Pressure"}, "27": {"item": "S-Curve"}, "12": {"item": "Off"}, "2": 0.4, "7": -0.4}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="Expression Control"`의 `browser` 값을 보고 `browser_search`로 `Expression Control`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 대상을 고르고 푸는 일, Modulate와 Remote Control의 선택, Bipolar와 Unipolar의 선택은 파라미터가 아니다. 사용자에게 부탁한다. 양(`Mod Amount`)과 범위(`Range Min`, `Range Max`)는 파라미터다.
- 사용자가 Map을 할 수 없을 때는 이 장치 대신 대상 파라미터에 `set_automation`으로 클립 엔벨로프를 쓴다.
- 소스는 열 가지뿐이다. 다른 CC로 움직이는 것은 사용자가 Live의 MIDI 매핑으로 한다.
- Slide와 음마다의 Pressure는 MPE를 보내는 건반이나 클립이 있어야 움직인다.
