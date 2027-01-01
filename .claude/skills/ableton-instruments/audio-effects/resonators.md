# Resonators

## 식별
- 키: `Resonator`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 37개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.31 Resonators, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어온 소리로 정해 둔 음 다섯 개를 울린다. 드럼이나 잡음에 음정을 붙이거나 화음 같은 여운을 만들 때 쓴다.
- 놓는 자리: 음정을 붙일 트랙에 직접 넣는다. 여러 트랙이 같은 화음으로 울리게 하려면 리턴에 둔다.
- 레벨: 공명이 쌓이면 커질 수 있다. `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 처음은 50 %다. 리턴에 두면 100 %로 한다.

## 신호 흐름
들어온 소리가 먼저 필터 하나를 지난다. 그다음 나란히 놓인 공명기 다섯 개로 간다. I은 왼쪽과 오른쪽 입력을 모두 받는다. II와 IV는 왼쪽, III과 V는 오른쪽을 받는다. I의 음이 기준이고 나머지 넷은 거기서 얼마나 떨어졌는지로 음을 정한다. 공명기마다 음량을 맞춘 뒤 `Width`와 `Output`을 지나고 `Dry/Wet`에서 원음과 섞여 나간다. 처음 실으면 다섯 개가 모두 켜져 있고 모두 C2로 울린다. 화음을 만들려면 II~V의 음을 옮겨야 한다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 입력 필터 켜기 | `Filter On` | Off/On (처음 On) | 공명기로 들어가기 전의 소리를 필터로 거른다 |
| 입력 필터 주파수 | `Frequency` | 0~1 (50 Hz~8 kHz, 처음 500 Hz, raw 0.25가 178 Hz, 0.75가 2.25 kHz) | 필터가 걸리는 주파수. 공명의 음정이 아니다 |
| 입력 필터 종류 | `Filter Type` | low pass, high pass, band pass, notch (처음 band pass) | 어느 대역이 공명기를 울릴지 정한다 |
| 공명 방식 | `Mode` | Mode B, Mode A (raw 0이 Mode B, 처음 Mode A) | Mode A는 실제 물체에 가까운 울림이다. Mode B는 `I Note`가 낮을 때 차이가 크다 |
| 울리는 길이 | `Decay` | 0~100 (처음 50) | 입력이 끝난 뒤 울림이 사라지기까지의 시간. 길수록 음정이 또렷하다. 시간 단위로 표시되지 않는다 |
| 길이를 음정과 떼기 | `Const` | Off/On (처음 On) | On이면 음 높이와 상관없이 같은 시간 동안 울린다. Off면 낮은 음이 더 오래 울린다 |
| 밝기 | `Color` | 0~100 (처음 90) | 울림의 밝기. 높일수록 밝은 것으로 본다 [미검증] |
| 좌우 폭 | `Width` | 0~1 (0~100 %, 처음 100 %) | 공명 소리의 좌우 폭. 0 %면 II~V가 모노로 모인다. 원음은 바꾸지 않는다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 50 %) | 100 %는 공명 소리만, 0 %는 원음만 나간다 |
| 공명 소리의 음량 | `Output` | -15~15 dB (처음 0 dB) | 공명 소리의 크기. `Dry/Wet`이 0 %면 듣지 않는다. 장치 화면의 이름은 Gain이다 |
| 클립의 스케일 따르기 | `Use Current Scale` | Off/On (처음 Off) | On이면 음을 반음 대신 클립 스케일의 음도로 정한다. 이때 `Scale Degrees`가 붙은 파라미터를 쓴다 |
| 공명기 켜기 | `I On`, `II On`, `III On`, `IV On`, `V On` | Off/On (처음 모두 On) | 꺼진 공명기는 CPU를 쓰지 않는다. I을 꺼도 나머지 넷의 음은 그대로다 |
| 기준 음 | `I Note` | 12~84 (C-1~C5, 처음 raw 48이 C2) | 다섯 공명기의 기준 음. raw가 MIDI 음 번호다. 60이 C3이다 |
| 기준 음(스케일) | `I Note Scale Degrees` | -21~21 sd (처음 0 sd) | `Use Current Scale`이 On일 때의 기준 음. 스케일의 음도로 옮긴다 |
| 나머지 음 | `II Pitch`, `III Pitch`, `IV Pitch`, `V Pitch` | -24~24 st (처음 0 st) | I의 음에서 반음으로 얼마나 떨어졌는지. raw가 반음 수다 |
| 나머지 음(스케일) | `II Pitch Scale Degrees`, `III Pitch Scale Degrees`, `IV Pitch Scale Degrees`, `V Pitch Scale Degrees` | -21~21 sd (처음 0 sd) | `Use Current Scale`이 On일 때 I의 음에서 떨어진 음도 |
| 미세 조율 | `I Tune`, `II Tune`, `III Tune`, `IV Tune`, `V Tune` | -50~50 (처음 0) | 센트 단위로 음을 조금 옮긴다 |
| 공명기별 음량 | `I Gain`, `II Gain`, `III Gain`, `IV Gain`, `V Gain` | 0~1 (-inf~6 dB, 처음 0 dB, raw 0.5가 -14 dB, 0.75가 -4 dB) | 공명기 하나하나의 크기 |

## 헷갈리는 이름
- `Frequency`는 입력 필터의 주파수다. 울리는 음을 바꾸려면 `I Note`를 쓴다.
- `I Note`는 절대 음이고 `II Pitch`~`V Pitch`는 I에서 떨어진 거리다. `I Note`를 옮기면 다섯 음이 함께 옮겨진다.
- `I Note`에 음 이름을 `text`로 쓰지 않는다. bridge가 "C2"를 숫자 2로 읽어서 엉뚱한 음이 된다. MIDI 음 번호를 숫자로 쓴다.
- 반음 파라미터와 음도 파라미터가 따로 있다. `Use Current Scale`이 Off면 `Scale Degrees`가 붙은 다섯 개는 듣지 않는다(카탈로그의 state가 1이다).
- `Mode`에 숫자를 쓰면 0이 Mode B, 1이 Mode A다. `item`으로 쓴다.
- 음량이 둘이다. `Output`은 공명 전체, `I Gain`~`V Gain`은 공명기 하나다.
- `Decay`는 길이이고 `Color`는 밝기다. "울림을 어둡게"는 `Color`를 낮춘다.

## 레시피
음과 섞는 양은 시작점이다. 곡의 키에 맞춰 `I Note`를 바꾼다.

A 마이너 화음
A1을 기준으로 5도, 옥타브, 단3도, 5도를 쌓는다. 드럼이나 잡음에 걸면 화음이 울린다.

```json
{"Mode": {"item": "Mode A"}, "I Note": 45, "II Pitch": 7, "III Pitch": 12, "IV Pitch": 15, "V Pitch": 19, "Decay": 60, "Dry/Wet": {"norm": 0.35}}
```

한 음으로 조율하기
타악기에 음정 하나를 붙인다. 옥타브와 작은 어긋남으로 두께를 낸다.

```json
{"I Note": 48, "II Pitch": 12, "III Pitch": 12, "II Tune": -6, "III Tune": 6, "IV On": {"item": "Off"}, "V On": {"item": "Off"}, "Decay": 40, "Dry/Wet": {"norm": 0.3}}
```

낮고 긴 드론
입력의 저역만 넣고 오래 울린다. 커지기 쉬우므로 `Output`을 내린다.

```json
{"Mode": {"item": "Mode B"}, "Filter Type": {"item": "low pass"}, "Frequency": {"text": "400 Hz"}, "I Note": 33, "II Pitch": 7, "III Pitch": 12, "IV Pitch": 0, "V Pitch": 19, "Decay": 90, "Color": 50, "Output": -6, "Dry/Wet": {"norm": 0.6}}
```

## 한계
- 들어오는 MIDI 노트로 음을 바꿀 수 없다. 코드 진행을 따라가려면 `I Note`와 `II Pitch`~`V Pitch`에 클립 엔벨로프를 쓴다. MIDI를 따라가는 공명은 `Spectral Resonator`가 한다.
- `Decay`는 시간으로 표시되지 않는다. 길이는 듣고 맞춘다.
- 매뉴얼은 `Color`가 밝기를 맞춘다고만 하고 방향을 말하지 않는다.
