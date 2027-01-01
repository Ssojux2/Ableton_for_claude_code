# Multiband Dynamics

## 식별
- 키: `MultibandDynamics`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 38개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.26 Multiband Dynamics, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 저역, 중역, 고역의 크기를 따로 다룬다. 큰 소리를 누르는 일과 작은 소리를 키우는 일을 함께 할 수 있다. 치찰음 줄이기, 마스터링, 세게 눌러 밀도를 높이는 데 쓴다.
- 놓는 자리: 트랙, 그룹, Main에 직접 넣는다. 피크를 막는 Limiter는 이 장치의 뒤에 둔다.
- 레벨: 누르거나 키운 만큼 바뀐다. 대역마다 `Output Gain (Low)`, `Output Gain (Mid)`, `Output Gain (High)`로, 전체는 `Output`으로 맞춘다.
- Dry/Wet: 없음. 처리의 세기는 `Amount`로 줄인다.

## 신호 흐름
들어온 소리를 두 경계 주파수에서 세 대역으로 나눈다. 대역마다 입력 게인을 지나고 크기를 잰다. 위쪽 기준보다 큰 소리에는 Above 비율이, 아래쪽 기준보다 작은 소리에는 Below 비율이 걸린다. 두 기준 사이의 소리는 건드리지 않는다. 그 뒤 대역마다 출력 게인을 지나 합쳐지고 `Output`에서 나간다. 처음 실으면 비율이 모두 1이라서 누르거나 키우지 않는다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 저역과 중역의 경계 | `Low-Mid Crossover` | 1.48~3.48 (30 Hz~3 kHz, 처음 120 Hz) | 이 주파수 아래가 저역이다 |
| 중역과 고역의 경계 | `Mid-High Crossover` | 2.48~4.18 (300 Hz~15 kHz, 처음 2.5 kHz) | 이 주파수 위가 고역이다. 두 경계 사이가 중역이다 |
| 대역 처리 켜기 | `Band Activator (Low)`, `Band Activator (Mid)`, `Band Activator (High)` | Off/On (처음 모두 On) | 끄면 그 대역은 다이내믹스와 게인을 건너뛰고 그대로 나간다. 대역이 사라지지 않는다 |
| 저역·고역 나누기 | 없음 | - | 화면의 Low와 High 버튼. 끄면 그 대역을 따로 나누지 않는다. 둘 다 끄면 중역 설정 하나로 전체를 처리한다. 파라미터 목록에 없다 |
| 대역 솔로 | 없음 | - | 화면의 S 버튼. 그 대역만 듣는다. 사용자가 누른다 |
| 대역 입력 게인 | `Input Gain (Low)`, `Input Gain (Mid)`, `Input Gain (High)` | -24~24 dB (처음 0 dB) | 크기를 재기 전에 그 대역을 키우거나 줄인다. 올리면 위쪽 기준을 더 자주 넘는다 |
| 대역 출력 게인 | `Output Gain (Low)`, `Output Gain (Mid)`, `Output Gain (High)` | -24~24 dB (처음 0 dB) | 처리한 뒤의 그 대역 크기 |
| 위쪽 기준 | `Above Threshold (Low)`, `Above Threshold (Mid)`, `Above Threshold (High)` | -80~0 dB (처음 -20 dB) | 이보다 큰 소리에 Above 비율이 걸린다 |
| 위쪽 비율 | `Above Ratio (Low)`, `Above Ratio (Mid)`, `Above Ratio (High)` | -1~1 (1:Inf~1:0.50, 처음 0 = 1:1. raw -0.5가 1:2, 0.5가 1:0.67) | raw가 음수면 큰 소리를 누른다. 보통의 컴프레서와 같다. 양수면 큰 소리를 더 키운다. 0이면 아무 일도 없다. raw는 1/비율 - 1이다(-0.75면 4:1) |
| 아래쪽 기준 | `Below Threshold (Low)`, `Below Threshold (Mid)`, `Below Threshold (High)` | -80~0 dB (처음 -60 dB) | 이보다 작은 소리에 Below 비율이 걸린다 |
| 아래쪽 비율 | `Below Ratio (Low)`, `Below Ratio (Mid)`, `Below Ratio (High)` | -3~1 (1:0.25~1:Inf, 처음 0 = 1:1. raw -1이 1:0.50, -2가 1:0.33) | raw가 음수면 작은 소리를 더 줄인다. 게이트와 비슷하다. 양수면 작은 소리를 키운다. raw는 1 - 1/비율이다(0.5면 1:2). 부호의 방향은 비율의 뜻으로 짐작했다 [미검증] |
| 걸리는 빠르기 | `Attack Time (Low)`, `Attack Time (Mid)`, `Attack Time (High)` | -1~3.7 (0.1 ms~5 s, 처음 50 ms, 10 ms, 5 ms) | 위쪽은 기준을 넘은 뒤, 아래쪽은 기준보다 작아진 뒤 처리가 다 걸리기까지의 시간 |
| 되돌아오는 빠르기 | `Release Time (Low)`, `Release Time (Mid)`, `Release Time (High)` | -1~3.7 (0.1 ms~5 s, 처음 300 ms, 200 ms, 100 ms) | 두 기준 사이로 돌아온 뒤 처리가 풀리기까지의 시간 |
| 경계의 부드러움 | `Soft Knee On/Off` | Off/On (처음 On) | 켜면 기준에 다가갈 때부터 서서히 걸린다. 끄면 기준에서 바로 걸린다 |
| 크기를 재는 방식 | `Peak/RMS Mode` | RMS, Peak (처음 RMS) | Peak는 짧은 피크에도 반응한다. RMS는 조금 더 이어진 소리에 반응한다 |
| 처리의 세기 | `Amount` | 0~1 (0~100 %, 처음 100 %) | 모든 대역의 비율을 한꺼번에 약하게 한다. 0 %면 비율이 모두 1이 된다 |
| 빠르기 한꺼번에 바꾸기 | `Time Scaling` | -1~1 (10~1000 %, 처음 0 = 100 %, raw -0.5가 32 %, 0.5가 316 %) | 모든 어택과 릴리스에 곱한다. 서로의 비례는 그대로다. 100 %보다 작으면 빨라진다. 장치 화면의 이름은 Time이다 |
| 전체 출력 음량 | `Output` | -24~24 dB (처음 0 dB) | 세 대역을 합친 뒤의 크기 |
| 외부 사이드체인 켜기 | `S/C On` | Off/On (처음 Off) | 켜면 고른 트랙의 소리로 크기를 잰다. 처리되는 것은 이 트랙의 소리다 |
| 사이드체인 입력 고르기 | 없음 | - | 어느 트랙의 어느 지점을 들을지 고른다. 장치 화면에서 사용자가 한다. 장치의 속성에도 없어서 도구로 할 수 없다 |
| 사이드체인 입력 크기 | `S/C Gain` | 0~1 (-inf dB~24 dB, 처음 0 dB, raw 0.5가 4 dB) | 크기를 재는 신호만 키우거나 줄인다. 이 소리는 믹스에 들리지 않는다 |
| 사이드체인 섞는 양 | `S/C Mix` | 0~1 (0~100 %, 처음 100 %) | 100 %면 고른 트랙에만 반응한다. 0 %면 사이드체인을 쓰지 않는 것과 같다. 장치 화면에서는 사이드체인 영역의 Dry/Wet이다 |
| 사이드체인 듣기 | 없음 | - | 화면의 헤드폰 버튼. 파라미터 목록에 없다. 사용자가 누른다 |
| 숫자 칸 바꾸기 | 없음 | - | 화면의 T, B, A 버튼. 시간, 아래쪽, 위쪽 가운데 무엇을 숫자로 보일지 고른다. 소리와 상관없다 |

## 헷갈리는 이름
- 이름 끝의 대역은 괄호까지 글자 그대로 쓴다. `Above Ratio (Low)`처럼 쓴다. `Above Ratio`만 쓰면 어느 것인지 몰라 거부된다.
- 비율은 raw 숫자로 쓴다. 표시가 `1 : 2.00` 꼴이라 `text`로 쓰면 앞의 1로 읽힌다.
- 누르는 쪽의 부호가 위와 아래에서 다르다. 음량 차이를 좁히려면 `Above Ratio (Mid)`는 음수, `Below Ratio (Mid)`는 양수다. 넓히려면 반대다. 아래쪽의 부호는 짐작이다 [미검증].
- `Amount`는 Dry/Wet이 아니다. 비율만 약해진다. 대역 게인과 `Output`은 0 %에서도 그대로 걸린다고 본다 [미검증].
- `Band Activator (Low)`를 꺼도 저역은 들린다. EQ Three의 `LowOn`은 끄면 저역이 사라진다.
- 경계와 시간의 raw 값은 로그다. 숫자 2는 100 Hz나 100 ms를 뜻한다. `{"text": "120 Hz"}`, `{"text": "20 ms"}`로 쓴다.
- 음량이 셋이다. `Input Gain (Low)`는 처리 전, `Output Gain (Low)`는 처리 뒤, `Output`은 전체다.

## 레시피
기준은 들어오는 크기에 따라 다르다. 아래 값은 시작점이다. 사용자가 화면의 막대를 보고 맞춘다.

세 대역 가볍게 누르기
위쪽만 써서 대역마다 2:1로 누른다.

```json
{"Above Threshold (Low)": -24, "Above Threshold (Mid)": -24, "Above Threshold (High)": -28, "Above Ratio (Low)": -0.5, "Above Ratio (Mid)": -0.5, "Above Ratio (High)": -0.5, "Amount": {"norm": 0.7}}
```

치찰음 줄이기
5 kHz 위만 빠르게 누른다. 저역과 중역은 처리하지 않는다.

```json
{"Band Activator (Low)": {"item": "Off"}, "Band Activator (Mid)": {"item": "Off"}, "Band Activator (High)": {"item": "On"}, "Mid-High Crossover": {"text": "5 kHz"}, "Above Threshold (High)": -30, "Above Ratio (High)": -0.67, "Attack Time (High)": {"text": "1 ms"}, "Release Time (High)": {"text": "50 ms"}}
```

위아래로 눌러 밀도 높이기
큰 소리는 누르고 작은 소리는 키운다. 잡음도 함께 커지므로 `Amount`를 낮게 시작한다.

```json
{"Above Threshold (Low)": -30, "Above Threshold (Mid)": -30, "Above Threshold (High)": -32, "Above Ratio (Low)": -0.8, "Above Ratio (Mid)": -0.8, "Above Ratio (High)": -0.8, "Below Threshold (Low)": -42, "Below Threshold (Mid)": -42, "Below Threshold (High)": -42, "Below Ratio (Low)": 0.5, "Below Ratio (Mid)": 0.5, "Below Ratio (High)": 0.5, "Amount": {"norm": 0.3}, "Output": -3}
```

눌린 소리에 타격 되살리기
입력을 내려 자리를 만들고 큰 소리를 조금 더 키운다.

```json
{"Input Gain (Low)": -6, "Input Gain (Mid)": -6, "Input Gain (High)": -6, "Above Threshold (Low)": -24, "Above Threshold (Mid)": -24, "Above Threshold (High)": -24, "Above Ratio (Low)": 0.15, "Above Ratio (Mid)": 0.15, "Above Ratio (High)": 0.15, "Attack Time (Mid)": {"text": "1 ms"}}
```

## 한계
- 사이드체인 입력은 파라미터가 아니다. `S/C On`만 켜고 입력을 고르지 않으면 원하는 대로 처리되지 않는다. 사용자에게 어느 트랙을 고를지 알려 준다.
- 대역 솔로와 Low·High 버튼은 장치 화면에만 있다. 치찰음을 찾을 때는 사용자에게 고역 솔로를 부탁한다.
- 사이드체인 EQ는 없다.
- 대역마다 얼마나 눌렸는지 읽을 수 없다. 사용자에게 화면의 막대를 물어본다.
