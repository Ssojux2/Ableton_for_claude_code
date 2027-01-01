# Chorus-Ensemble

## 식별
- 키: `Chorus2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 16개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.8 Chorus-Ensemble, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 지연 시간이 흔들리는 복사본을 더해 소리를 두껍고 넓게 만든다. Vibrato 모드는 음정만 흔든다.
- 놓는 자리: 기타, 베이스, 일렉트릭 피아노, 패드 트랙에 직접 넣는다. 리턴에 두고 보내도 된다.
- 레벨: 복사본이 더해져 음량이 달라질 수 있다. `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 처음 값은 50 %다. 리턴에서는 100 %로 둔다. Vibrato 모드에서는 쓰지 않는다.

## 신호 흐름
들어온 소리가 짧은 딜레이 여러 개로 들어가고, 딜레이의 시간이 `Rate`의 빠르기와 `Amount`의 폭으로 흔들린다. Chorus는 딜레이 둘, Ensemble은 흔들리는 시점이 고르게 나뉜 딜레이 셋을 쓴다. Vibrato는 겹치는 소리 없이 흔들린 소리만 낸다. 딜레이의 출력 일부는 `Feedback`으로 입력에 돌아간다. 처리된 소리는 `Width`로 폭을, `Warmth`로 색을, `Output`으로 크기를 정하고 `Dry/Wet`에서 원음과 섞인다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 모드 | `Mode` | Chorus, Ensemble, Vibrato (처음 Chorus) | Chorus는 두꺼운 소리, Ensemble은 1970년대식의 더 풍성한 코러스, Vibrato는 음정이 흔들리는 소리다 |
| 흔들리는 속도 | `Rate` | 0~1 (0.10~15 Hz, 처음 0.90 Hz, raw 0.25가 0.25 Hz, 0.5가 1.58 Hz) | 딜레이 시간이 흔들리는 빠르기. 세 모드에서 모두 쓴다 |
| 흔들리는 폭 | `Amount` | 0~1 (0~100 %, 처음 50 %) | 클수록 딜레이 시간이 많이 움직이고 음정이 더 어긋난다 |
| 되먹임 | `Feedback` | 0~1 (0~99 %, 처음 0 %) | 출력을 입력으로 돌려보내는 양. 크면 소리가 극단적으로 바뀌고 재생을 멈춰도 메아리가 남을 수 있다. Vibrato에서는 쓰지 않는다 |
| 되먹임 뒤집기 | `FB Invert` | Off/On (처음 Off) | 되먹임의 위상을 뒤집는다. `Feedback`이 크면 속이 빈 듯한 소리가 난다 |
| 딜레이 시간 | `Delay Time` | Auto, 7 ms, 10 ms, 20 ms, 35 ms, 50 ms (처음 20 ms) | Chorus에서만 쓴다. Auto는 흔들리는 폭에 맞춰 시간이 바뀐다. 고정 값은 위상 간섭과 음정 흔들림을 줄여서 베이스와 기타에 맞는다 |
| 딜레이 수 | `Delay Taps` | 1, 2 (처음 2) | Chorus에서만 쓴다. 1은 더 단순하고 넓은 질감이다 |
| 저역 지키기 | `HP On`, `HP Freq` | Off/On (처음 Off), 0~1 (20 Hz~2 kHz, 처음 50 Hz, raw 0.5가 217 Hz) | 켜면 `HP Freq`보다 낮은 소리가 덜 흔들린다. 저역을 잘라 없애는 필터가 아니다 |
| 좌우 폭 | `Width` | 0~1 (0~200 %, 처음 100 %, raw 0.5가 100 %) | 처리된 소리의 폭. 0 %는 모노, 100 %는 가운데와 옆이 같은 크기, 200 %는 옆이 가운데의 두 배다. 매뉴얼은 Chorus와 Ensemble의 컨트롤로 설명한다 |
| 비브라토 좌우 어긋남 | `Offset` | 0~1 (0~180°, 처음 0°) | Vibrato에서만 쓴다. 좌우의 흔들리는 시점을 어긋나게 한다. 180°면 정반대로 움직인다 |
| 비브라토 파형 | `Shape` | 0~1 (0~100 %, 처음 0 %) | Vibrato에서만 쓴다. 0 %는 사인, 100 %는 삼각파다 |
| 따뜻함 | `Warmth` | 0~1 (0~100 %, 처음 0 %, raw 0.5가 9.9 %, 0.75가 38 %) | 약한 찌그러짐과 필터를 더한다. 크게 올리면 거칠어진다 |
| 출력 음량 | `Output` | 0~1 (-inf~6 dB, 처음 0 dB, raw 0.5가 -6 dB) | 처리된 소리의 크기 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 50 %) | 100 %면 처리된 소리만 나간다. Vibrato에서는 쓰지 않는다 |

## 헷갈리는 이름
- 깊이는 `Amount`이고 섞는 양은 `Dry/Wet`이다. "코러스 더 세게"는 `Amount`를, "코러스 더 들리게"는 `Dry/Wet`을 올린다.
- `Shape`와 `Offset`은 Vibrato에서만 쓴다. Chorus에서 바꿔도 소리가 그대로다. 다른 장치의 LFO 파형이나 위상처럼 늘 듣는 값이 아니다.
- "더 넓게"는 `Width`다. Vibrato에서 좌우를 벌리려면 `Offset`을 올린다.
- `HP Freq`는 로우컷이 아니다. 저역을 자르려면 EQ를 쓴다.
- `Width`의 `{"norm": 1.0}`은 200 %다. 처음 상태인 100 %는 raw 0.5다. `text`로 쓴다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증].

은은한 코러스
기타나 일렉트릭 피아노를 조금 넓힌다.

```json
{"Mode": {"item": "Chorus"}, "Rate": {"text": "0.6 Hz"}, "Amount": {"text": "35 %"}, "Delay Time": {"item": "20 ms"}, "Dry/Wet": {"text": "35 %"}}
```

넓은 앙상블 패드
딜레이 셋으로 두껍게 하고 폭을 벌린다.

```json
{"Mode": {"item": "Ensemble"}, "Rate": {"text": "0.4 Hz"}, "Amount": {"text": "70 %"}, "Width": {"text": "150 %"}, "Warmth": {"text": "10 %"}, "Dry/Wet": {"text": "50 %"}}
```

베이스 코러스
저역은 덜 흔들리게 하고 딜레이 시간을 고정한다.

```json
{"Mode": {"item": "Chorus"}, "HP On": {"item": "On"}, "HP Freq": {"text": "200 Hz"}, "Delay Time": {"item": "10 ms"}, "Amount": {"text": "30 %"}, "Dry/Wet": {"text": "30 %"}}
```

테이프처럼 흔들리는 음정
Vibrato로 음정만 천천히 흔든다.

```json
{"Mode": {"item": "Vibrato"}, "Rate": {"text": "0.5 Hz"}, "Amount": {"text": "25 %"}, "Shape": {"text": "0 %"}, "Offset": {"text": "0°"}}
```

## 한계
- `Rate`는 Hz로만 정한다. 박자에 맞추는 파라미터가 없다. 박자에 맞는 움직임은 Phaser-Flanger나 Auto Pan-Tremolo로 한다.
- 모드마다 쓰지 않는 파라미터도 목록에 그대로 있고 값도 써진다. 쓰기 전에 `Mode`를 읽는다.
- 매뉴얼은 `Delay Time`의 시간 값을 적지 않는다. 표의 값은 카탈로그의 항목이다.
