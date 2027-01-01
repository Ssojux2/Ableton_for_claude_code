# Vinyl Distortion

## 식별
- 키: `Vinyl`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 14개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.41 Vinyl Distortion, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 레코드판을 틀 때 바늘과 홈 때문에 생기는 왜곡과 지글거리는 잡음을 더한다. 로파이 드럼, 키, 샘플에 쓴다.
- 놓는 자리: 로파이로 만들 트랙이나 그룹의 뒤쪽에 넣는다.
- 레벨: 출력 음량 파라미터가 없다. 왜곡과 잡음을 더한 만큼 달라진다. 뒤에 `Utility`를 넣어 맞춘다.
- Dry/Wet: 없음

## 신호 흐름
들어온 소리에 두 가지 왜곡이 더해진다. Tracing은 짝수 배음을, Pinch는 홀수 배음을 더한다. Pinch의 배음은 좌우의 위상이 반대라서 소리가 넓어진다. 둘 다 고른 대역에만 걸리고, `Global Drive`가 둘의 양을 함께 줄이거나 늘린다. 여기에 지글거리는 잡음이 섞여 나간다. 처음 실으면 `Tracing Drive`, `Pinch Drive`, `Crackle Volume`이 모두 0이라서 달라지는 것이 거의 없다. 쓸 것의 값을 반드시 올린다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| Tracing 켜기 | `Tracing On` | Off/On (처음 On) | 짝수 배음을 더하는 쪽을 켜고 끈다. 매뉴얼에 스위치 설명이 없어 이름으로 짐작했다 [미검증] |
| Tracing의 양 | `Tracing Drive` | 0~1 (표시 0.00~1.00, 처음 0.00) | 더하는 짝수 배음의 양. 디스플레이의 세로축이다 |
| Tracing의 대역 | `Tracing Freq.` | 0~1 (50 Hz~18 kHz, 처음 684 Hz, raw 0.25가 218 Hz, 0.5가 949 Hz, 0.75가 4.13 kHz) | 왜곡이 걸리는 대역의 중심. 디스플레이의 가로축이다 |
| Tracing의 폭 | `Tracing Width` | 0~1 (표시 0.10~3.00, 처음 0.32, raw 0.5가 0.55) | 그 대역의 폭. 매뉴얼은 Q라고 부른다. 값이 클수록 넓은지는 이름으로 짐작했다 [미검증] |
| Pinch 켜기 | `Pinch On` | Off/On (처음 On) | 홀수 배음을 더하는 쪽을 켜고 끈다. 매뉴얼에 스위치 설명이 없어 이름으로 짐작했다 [미검증] |
| Pinch의 양 | `Pinch Drive` | 0~1 (표시 0.00~1.00, 처음 0.00) | 더하는 홀수 배음의 양. 올리면 좌우로도 넓어진다 |
| Pinch의 대역 | `Pinch Freq.` | 0~1 (50 Hz~18 kHz, 처음 7.5 kHz, raw 0.25가 218 Hz, 0.5가 949 Hz, 0.75가 4.13 kHz) | 왜곡이 걸리는 대역의 중심 |
| Pinch의 폭 | `Pinch Width` | 0~1 (표시 0.10~3.00, 처음 3.00, raw 0.5가 0.55) | 그 대역의 폭. 값이 클수록 넓은지는 이름으로 짐작했다 [미검증] |
| 두 왜곡의 전체 양 | `Global Drive` | 0~1 (표시 0.00~1.00, 처음 1.00) | Tracing과 Pinch의 양을 함께 바꾼다. 장치 화면의 이름은 Drive다 |
| 왜곡의 성격 | `Pinch Soft On` | Soft, Hard (raw 0이 Soft, 처음 Soft) | Soft는 부드러운 아세테이트 판, Hard는 보통 레코드판에 가깝다. LOM 이름에는 Pinch가 붙지만 매뉴얼은 두 왜곡의 공통 모드처럼 설명한다. Tracing에도 걸리는지는 확인하지 않았다 [미검증] |
| Pinch의 좌우 | `Pinch Mono On` | Stereo, Mono (raw 0이 Stereo, 처음 Stereo) | Pinch를 스테레오로 걸지 모노로 걸지. 실제 레코드판에 가까운 것은 Stereo다 |
| 잡음의 양 | `Crackle Density` | 0~50 (처음 10) | 지글거림이 얼마나 촘촘한지. 장치 화면의 이름은 Density다 |
| 잡음의 크기 | `Crackle Volume` | 0~1 (표시 0.00~1.00, 처음 0.00) | 지글거림의 음량. 0이면 들리지 않는다. 장치 화면의 이름은 Volume이다 |

## 헷갈리는 이름
- `Pinch Soft On`은 On/Off가 아니다. raw 0이 Soft이고 1이 Hard다. 1이나 `true`를 쓰면 Hard가 된다. `{"item": "Soft"}`로 쓴다.
- `Pinch Mono On`은 raw 0이 Stereo, 1이 Mono다. 마찬가지로 `{"item": "..."}`로 쓴다.
- "지글거림을 넣어줘"는 `Crackle Volume`이다. `Crackle Density`만 올리면 아무것도 들리지 않는다.
- 드라이브가 셋이다. `Global Drive`는 처음부터 최대다. 왜곡이 없을 때 올릴 것은 `Tracing Drive`와 `Pinch Drive`다.
- `Crackle Volume`은 잡음의 크기다. 트랙의 음량은 뒤의 `Utility`나 트랙 볼륨으로 바꾼다.
- `Tracing Freq.`와 `Pinch Freq.`는 이름 끝에 마침표가 있다. 글자 그대로 쓴다.
- `Crackle Density`는 raw가 0~50이다. 숫자 0.5는 거의 0이다.

## 레시피
잡음만 얇게
왜곡 없이 레코드판의 지글거림만 깐다.

```json
{"Crackle Volume": {"norm": 0.2}, "Crackle Density": 12}
```

로파이 키·샘플
짝수 배음으로 따뜻하게 하고 잡음을 조금 더한다.

```json
{"Tracing On": {"item": "On"}, "Tracing Drive": {"norm": 0.4}, "Tracing Freq.": {"text": "700 Hz"}, "Pinch Drive": {"norm": 0.15}, "Pinch Freq.": {"text": "5 kHz"}, "Pinch Soft On": {"item": "Soft"}, "Crackle Volume": {"norm": 0.15}, "Crackle Density": 10}
```

닳은 레코드판
왜곡을 세게 하고 잡음을 촘촘하게 한다.

```json
{"Tracing Drive": {"norm": 0.7}, "Pinch Drive": {"norm": 0.5}, "Pinch Soft On": {"item": "Hard"}, "Pinch Mono On": {"item": "Stereo"}, "Global Drive": {"norm": 0.9}, "Crackle Volume": {"norm": 0.3}, "Crackle Density": 30}
```

## 한계
- 원음과 섞는 파라미터가 없다. 섞으려면 `Audio Effect Rack`의 체인으로 나누거나 세 양(`Tracing Drive`, `Pinch Drive`, `Crackle Volume`)을 줄인다.
- 잡음의 음색을 고를 수 없다.
- 잡음은 소리가 들어오지 않을 때도 날 수 있다 [미검증]. 곡의 빈 곳에서 멈춰야 하면 `set_automation`으로 `Crackle Volume`을 내린다.
- 판이 휘어 음정이 흔들리는 효과는 없다.
