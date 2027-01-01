# Erosion

## 식별
- 키: `Erosion2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 6개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.17 Erosion, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. Live에서 소리로 확인한 줄은 없다.

## 쓰임새
- 쓰는 곳: 소리에 디지털 기기가 망가진 듯한 거친 잡티를 입힌다. 하이햇이나 신스의 높은 쪽을 거칠게 할 때 쓴다.
- 놓는 자리: 거칠게 할 트랙에 직접 넣는다. 원음과 섞으려면 `Audio Effect Rack`에 체인을 둘 만들고 한쪽에만 넣는다.
- 레벨: 음량을 맞추는 파라미터가 없다. 달라지면 뒤에 `Utility`를 넣어 맞춘다.
- Dry/Wet: 없음

## 신호 흐름
들어온 소리가 아주 짧은 딜레이를 지난다. 그 딜레이 시간을 사인파와 필터를 거친 노이즈가 빠르게 흔든다. 흔들릴 때 생기는 일그러짐이 이 장치의 소리다. `Noise Blend`가 사인파와 노이즈의 비율을, `Frequency`가 흔드는 주파수를, `Amount`가 흔드는 깊이를 정한다. 노이즈는 `Filter Width` 폭의 필터를 먼저 지난다. 왜곡 장치처럼 입력을 키워 찌그러뜨리는 것이 아니다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 거칠게 하는 양 | `Amount` | 0~1 (0~100 %, 처음 20 %) | 딜레이를 흔드는 깊이. 높일수록 거칠다. 장치 화면에서는 디스플레이의 세로축이다 |
| 흔드는 주파수 | `Frequency` | 0~1 (20 Hz~18 kHz, 처음 500 Hz, raw 0.25가 110 Hz, 0.5가 600 Hz, 0.75가 3.29 kHz) | 사인파의 주파수이면서 노이즈 필터의 중심 주파수다. 디스플레이의 가로축이고 화면의 이름은 Freq다 |
| 노이즈의 폭 | `Filter Width` | 0~1 (표시 0.10~2.50, 처음 1.00, raw 0.5가 1.30) | 노이즈를 거르는 필터의 폭. 낮으면 좁은 대역만, 높으면 넓은 대역의 노이즈로 흔든다. 사인파에는 듣지 않는다 |
| 사인파와 노이즈의 비율 | `Noise Blend` | 0~1 (0~100 %, 처음 50 %) | 0 %는 사인파만, 100 %는 노이즈만 쓴다 |
| 좌우로 벌어지는 정도 | `Stereo Width` | 0~1 (0~100 %, 처음 25 %) | 흔드는 신호를 모노에서 스테레오로 옮긴다. 0 %면 좌우가 같이 흔들린다. 높이면 좌우가 달라져 소리가 조금 넓어진다 |

## 헷갈리는 이름
- `Frequency`는 컷오프가 아니다. 낮춰도 소리가 어두워지지 않고 거친 느낌이 달라진다. 어둡게 하려면 뒤에 `Auto Filter`를 넣는다.
- 폭이 둘이다. `Filter Width`는 노이즈의 주파수 폭, `Stereo Width`는 좌우의 폭이다. "넓게"는 보통 `Stereo Width`다.
- `Noise Blend`는 원음과 섞는 양이 아니다. "효과를 줄여줘"는 `Amount`를 낮춘다.
- `Noise Blend`가 0 %면 `Filter Width`를 바꿔도 소리가 그대로다.

## 레시피
하이햇에 모래 섞기
높은 대역의 노이즈로 얕게 흔든다.

```json
{"Noise Blend": {"norm": 1.0}, "Frequency": {"text": "8 kHz"}, "Filter Width": {"text": "1.00"}, "Amount": {"norm": 0.25}, "Stereo Width": {"norm": 0.5}}
```

신스에 금속성 일그러짐
사인파만으로 깊게 흔든다.

```json
{"Noise Blend": {"norm": 0.0}, "Frequency": {"text": "1.5 kHz"}, "Amount": {"norm": 0.5}, "Stereo Width": {"norm": 0.0}}
```

## 한계
- 12.4보다 먼저 만든 세트에서 쓰던 Erosion은 이전 판인 Erosion Legacy로 열린다. 파라미터가 다를 수 있다. 이 문서의 이름이 안 맞으면 `get_device`에 나온 이름을 쓴다.
- 디스플레이에 보이는 입력 스펙트럼은 읽을 수 없다.
