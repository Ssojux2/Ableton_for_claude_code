# Phaser-Flanger

## 식별
- 키: `PhaserNew`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 31개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.29 Phaser-Flanger, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 움직이는 골로 소리를 휘젓는다(Phaser), 짧은 딜레이로 금속성 소리를 만든다(Flanger), 여러 번 녹음해 겹친 것처럼 두껍게 한다(Doubler).
- 놓는 자리: 기타, 신스, 패드, 드럼 버스에 직접 넣는다. 배음이 많은 소리에서 잘 들린다.
- 레벨: `Feedback`이 크면 음량이 갑자기 튈 수 있다. 먼저 볼륨을 낮추고 `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 처음 값은 100 %다. 리턴에서도 100 %로 둔다.

## 신호 흐름
들어온 소리가 `Mode`가 고른 처리로 들어간다. Phaser는 올패스 필터로 골을 만들고, Flanger와 Doubler는 흔들리는 딜레이를 만든다. LFO 둘과 엔벨로프 팔로어가 골의 위치나 딜레이 시간을 움직인다. 두 LFO의 비율은 `LFO Blend`, 깊이는 `LFO Amount`가 정한다. 출력은 `Feedback`으로 입력에 돌아간다. 낮은 소리는 `Safe Freq`로 덜 건드린다. 끝에서 `Warmth`와 `Output`을 지나 `Dry/Wet`에서 원음과 섞인다. 처음 실으면 Phaser, 골 2, LFO 0.15 Hz, 75 %다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 모드 | `Mode` | Phaser, Flanger, Doubler (처음 Phaser) | 효과의 종류 |
| 깊이 | `LFO Amount` | 0~1 (0~100 %, 처음 75 %) | 두 LFO가 움직이는 폭. 장치 화면의 이름은 Amount다 |
| 골의 수 | `Notches` | 1~42 (처음 2) | Phaser의 골을 만드는 필터의 수. 많을수록 촘촘하다 |
| 골의 가운데 | `Center Freq` | 0~1 (70 Hz~18.5 kHz, 처음 400 Hz, raw 0.5가 1.14 kHz) | Phaser에서 골이 모이는 주파수. 장치 화면의 이름은 Center다 |
| 골의 간격 | `Spread` | 0~1 (0~100 %, 처음 35 %) | Phaser에서 골 사이의 거리 |
| 움직일 대상 | `Mod Blend` | 0~1 (0~1, 처음 0) | Phaser에서 변조가 `Center Freq`로 갈지(0) `Spread`로 갈지(1) 정한다. 장치 화면의 이름은 Blend다 |
| 플랜저 딜레이 시간 | `Flanger Time` | 0~1 (0.10~20 ms, 처음 2.5 ms, raw 0.5가 1.41 ms) | Flanger의 기본 딜레이 시간. 장치 화면의 이름은 Time이다 |
| 더블러 딜레이 시간 | `Doubler Time` | 0~1 (20~150 ms, 처음 80 ms, raw 0.5가 54.8 ms) | Doubler의 기본 딜레이 시간. 이 값을 중심으로 길어졌다 짧아졌다 한다. 장치 화면의 이름은 Time이다 |
| 되먹임 | `Feedback` | 0~1 (0~99 %, 처음 0 %) | 출력을 입력으로 돌려보내는 양. 크면 울림이 강해진다. Doubler에서는 재생을 멈춰도 메아리가 남을 수 있다 |
| 되먹임 뒤집기 | `FB Invert` | Off/On (처음 Off) | 되먹임의 위상을 뒤집는다. `Feedback`이 크면 속이 빈 듯한 소리가 난다. 장치 화면에서는 Ø 버튼이다 |
| LFO 1 파형 | `LFO Wave` | Sine, Triangle, Triangle Analog, Triangle 8, Triangle 16, Saw Up, Saw Down, Rectangle, Random, Random S&H (처음 Triangle) | LFO 1의 모양. Triangle 8과 16은 계단으로 나뉜 삼각파다. Triangle Analog는 속도에 따라 모양과 크기가 달라진다 |
| LFO 1 속도 | `LFO 1 Sync`, `LFO 1 Freq`, `LFO 1 Synced` | Off/On (처음 Off), 0~1 (0.01~40 Hz, 처음 0.15 Hz, raw 0.5가 0.63 Hz), 0~21 (8~1/64, 처음 2) | Off면 `LFO 1 Freq`, On이면 `LFO 1 Synced`만 쓴다 |
| LFO 2 속도 | `LFO 2 Sync`, `LFO 2 Freq`, `LFO 2 Synced` | Off/On (처음 Off), 0~1 (0.01~40 Hz, 처음 0.5 Hz, raw 0.5가 0.63 Hz), 0~21 (8~1/64, 처음 2) | LFO 2는 늘 삼각파다. Off면 `LFO 2 Freq`, On이면 `LFO 2 Synced`만 쓴다 |
| 두 LFO의 비율 | `LFO Blend` | 0~1 (0~100 %, 처음 0 %) | 0 %는 LFO 1만, 100 %는 LFO 2만 쓴다. 장치 화면의 이름은 LFO2 Mix다 |
| LFO 파형 치우침 | `LFO Morph` | 0~1 (-100~100 %, 처음 10 %, raw 0.5가 0 %) | 양수면 파형이 주기의 앞쪽으로, 음수면 뒤쪽으로 몰린다. Random과 Random S&H에서는 듣지 않는다. 장치 화면의 이름은 Duty Cycle이다 |
| LFO 좌우 관계 | `LFO Stereo Mode` | Off/On (처음 Off) | 좌우 LFO의 시점을 어긋나게 할지 빠르기를 어긋나게 할지. 다른 장치의 항목은 Phase와 Spin인데 이 장치만 Off/On이다. On이 Spin, 곧 빠르기인 것으로 본다 [미검증] |
| LFO 좌우 시점 차이 | `LFO Phase` | 0~1 (0~360°, 처음 0°) | 180°면 좌우가 정반대로 움직인다. `LFO Stereo Mode`가 Off일 때 쓰는 것으로 본다 [미검증] |
| LFO 좌우 빠르기 차이 | `LFO Spin` | 0~1 (0~50 %, 처음 0 %) | 좌우 LFO가 서로 다른 빠르기로 돈다. `LFO Stereo Mode`가 On일 때 쓰는 것으로 본다 [미검증] |
| 엔벨로프 켜기와 양 | `Env Enabled`, `Env Amount` | Off/On (처음 On), 0~1 (-1~1, 처음 0, raw 0.5가 0) | 입력의 크기로 효과를 움직인다. 양이 0이면 켜져 있어도 듣지 않는다. 음수면 거꾸로 움직인다. 장치 화면의 이름은 Env Fol이다 |
| 엔벨로프 빠르기 | `Env Attack`, `Env Release` | 0~1 (0.10~30 ms, 처음 1 ms), 0~1 (0.10~400 ms, 처음 120 ms) | 소리가 커질 때와 작아질 때 따라가는 시간 |
| 저역 지키기 | `Safe Freq` | 0~1 (5 Hz~3 kHz, 처음 80 Hz, raw 0.5가 122 Hz) | 이 주파수보다 낮은 소리에는 효과가 덜 걸린다. 베이스에서는 올린다. 장치 화면의 이름은 Safe Bass다 |
| 따뜻함 | `Warmth` | 0~1 (0~100 %, 처음 0 %) | 약한 찌그러짐과 필터를 더한다 |
| 출력 음량 | `Output` | 0~1 (-inf~6 dB, 처음 0 dB, raw 0.5가 -6 dB) | 처리된 소리의 크기 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %면 처리된 소리만 나간다 |

## 헷갈리는 이름
- 시간이 둘이다. Flanger에서는 `Flanger Time`, Doubler에서는 `Doubler Time`을 쓴다. Phaser에는 시간이 없고 `Center Freq`와 `Spread`가 있다.
- 섞는 이름이 셋이다. `LFO Blend`는 두 LFO의 비율, `Mod Blend`는 변조가 갈 곳, `Dry/Wet`은 원음과의 비율이다.
- "더 천천히 돌게"는 `LFO 1 Freq`를 내리는 것이다. `LFO 1 Sync`가 On이면 `LFO 1 Synced`를 바꾼다.
- `LFO Wave`는 LFO 1의 파형이다. LFO 2의 파형은 고를 수 없다.
- `Env Amount`와 `LFO Morph`는 raw 0.5가 0이다. `{"norm": 0}`은 음수 끝이다.
- `Spread`는 골의 간격이다. 좌우 폭은 `LFO Phase`나 `LFO Spin`으로 만든다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름). 옛 이름이 거부되지 않고 비슷한 이름에 들어갈 수 있다. `Spin Enabled`를 쓰면 `Env Enabled`가 바뀐다 [미검증].

- `Amount` → `LFO Amount`
- `Mod Wave` → `LFO Wave`
- `Mod Freq` → `LFO 1 Freq`
- `Mod Freq 2` → `LFO 2 Freq`
- `Mod Sync` → `LFO 1 Sync`
- `Mod Sync 2` → `LFO 2 Sync`
- `Mod Rate` → `LFO 1 Synced`
- `Mod Rate 2` → `LFO 2 Synced`
- `Mod Phase` → `LFO Phase`
- `Spin Enabled` → `LFO Stereo Mode`
- `Spin` → `LFO Spin`
- `Duty Cycle` → `LFO Morph`
- `Lfo Blend` → `LFO Blend`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증].

느린 페이저
일렉트릭 피아노나 패드를 천천히 휘젓는다.

```json
{"Mode": {"item": "Phaser"}, "Notches": 4, "Center Freq": {"text": "800 Hz"}, "Spread": {"text": "40 %"}, "LFO 1 Freq": {"text": "0.2 Hz"}, "LFO Amount": {"text": "60 %"}, "Feedback": {"text": "20 %"}, "Dry/Wet": {"text": "50 %"}}
```

제트기 플랜저
네 마디에 한 번 크게 지나간다. 먼저 볼륨을 낮추고 듣는다.

```json
{"Mode": {"item": "Flanger"}, "Flanger Time": {"text": "3 ms"}, "LFO 1 Sync": {"item": "On"}, "LFO 1 Synced": {"text": "4"}, "LFO Amount": {"text": "80 %"}, "Feedback": {"text": "60 %"}, "Output": {"db": -3}, "Dry/Wet": {"text": "50 %"}}
```

보컬 더블링
겹쳐 부른 것처럼 만든다. 좌우의 움직임을 반대로 둔다.

```json
{"Mode": {"item": "Doubler"}, "Doubler Time": {"text": "35 ms"}, "LFO 1 Freq": {"text": "0.3 Hz"}, "LFO Amount": {"text": "20 %"}, "LFO Phase": {"text": "180°"}, "Feedback": {"text": "0 %"}, "Safe Freq": {"text": "150 Hz"}, "Dry/Wet": {"text": "35 %"}}
```

## 한계
- 모드마다 쓰지 않는 파라미터도 목록에 그대로 있고 값도 써진다. `Mode`를 먼저 읽는다.
- 카탈로그의 default 값이 처음 실었을 때의 값과 다른 파라미터가 11개다(`LFO Amount`, `LFO 1 Freq`, `LFO 2 Freq`, `LFO Phase`, `LFO Morph`, `Env Attack`, `Env Release`, `Notches`, `Center Freq`, `Spread`, `Safe Freq`). 처음 상태로 돌릴 때 `{"default": true}`를 쓰지 않고 표의 처음 값을 쓴다.
- 엔벨로프는 이 트랙의 소리만 듣는다. 외부 사이드체인은 매뉴얼과 파라미터 목록에 없다.
- 매뉴얼은 `Safe Freq`가 모든 모드에서 듣는지 적지 않는다.
