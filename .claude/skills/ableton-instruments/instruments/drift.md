# Drift

## 식별
- 키: `Drift`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 66개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.3 Drift(32.3.1~32.3.7), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
오실레이터 두 개와 노이즈가 소리를 만든다. 셋은 믹서에서 게인을 정하고, 각자 필터로 갈지 필터를 건너뛸지 고른다. 필터는 로우패스 하나와 하이패스 하나다. Env 1이 음량을 만든다. Env 2(또는 Cycling Envelope), LFO, 음높이, 벨로시티 같은 소스가 오실레이터의 음정, 오실레이터 1의 Shape, 로우패스 컷오프, 그리고 Mod 영역의 세 대상을 움직인다. 변조의 양은 LOM에 있지만, 어떤 소스를 쓰는지는 LOM 파라미터가 아니다. 처음 실으면 오실레이터 1은 Saw, 오실레이터 2는 한 옥타브 아래 Sine이고 노이즈 게인은 -inf dB다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~0 dB, 처음 -6 dB) | 악기 전체의 출력 |
| 벨로시티로 음량 바꾸기 | `Vel > Vol` | 0~1 (0~100 %) | 세게 칠수록 커지는 정도 |
| 전체 음정 옮기기 | `Transpose` | -48~48 st | 악기 전체를 반음 단위로 옮긴다 |
| 오실레이터·노이즈 켜기 | `Osc 1 On`, `Osc 2 On`, `Noise On` | Off/On | 믹서에서 각 소리를 켜고 끈다 |
| 오실레이터·노이즈 게인 | `Osc 1 Gain`, `Osc 2 Gain`, `Noise Gain` | 0~1 (-inf dB~6 dB, raw 0.5가 -7.9 dB) | 믹서의 게인. -6 dB보다 올리면 필터 앞이 찌그러지기 시작하고, 0 dB를 넘으면 필터 뒤도 찌그러진다 |
| 필터를 지날지 | `Osc 1 Flt On`, `Osc 2 Flt On`, `Noise Flt On` | Off/On | 끄면 그 소리는 필터를 건너뛴다 |
| 오실레이터 1 파형 | `Osc 1 Wave` | Sine, Triangle, Shark Tooth, Saturated, Saw, Pulse, Rectangle | 오실레이터 1의 파형 |
| 오실레이터 1 파형 변형 | `Osc 1 Shape` | 0~1 | 파형의 배음을 바꾼다. 펄스 폭을 움직이는 것과 비슷하고, 파형마다 결과가 다르다 |
| Shape를 변조하는 양 | `Osc 1 Shape Mod Amt` | 0~1 (-100~100 %, raw 0.5가 0 %) | 고른 소스가 Shape를 움직이는 양. Shape가 0이어도 양수면 파형이 움직인다 |
| 오실레이터 2 파형 | `Osc 2 Wave` | Sine, Triangle, Saturated, Saw, Rectangle | 오실레이터 2의 파형 |
| 오실레이터 옥타브 | `Osc 1 Oct`, `Osc 2 Oct` | -2~3, -3~2 (옥타브) | 오실레이터를 옥타브 단위로 옮긴다 |
| 오실레이터 2 디튠 | `Osc 2 Detune` | 0~1 (-7~7 st, raw 0.5가 0, 0.75가 0.88) | 오실레이터 2를 반음 단위로 어긋나게 한다. 가운데 부근이 촘촘하다 |
| 음정을 변조하는 양 | `Pitch Mod Amt 1`, `Pitch Mod Amt 2` | 0~1 (-100~100 %, raw 0.5가 0 %, 0.75가 9.9 %) | 고른 소스 두 개가 두 오실레이터의 음정을 움직이는 양 |
| 음마다 위상 다시 시작 | `Osc Retrig On` | Off/On | 켜면 음마다 두 오실레이터가 같은 위치에서 시작한다 |
| 로우패스 컷오프 | `LP Freq` | 0~1 (20 Hz~20 kHz, 처음 20 kHz) | 로우패스가 걸리는 주파수 |
| 로우패스 레조넌스 | `LP Res` | 0~1 | 컷오프 부근을 키운다 |
| 로우패스 종류 | `LP Type` | I, II | I은 12 dB/oct이고 안에서 찌그러짐이 돈다. II는 24 dB/oct이고 레조넌스가 부드럽게 눌린다 |
| 하이패스 컷오프 | `HP Freq` | 0~1 (10 Hz~20.5 kHz) | 하이패스가 걸리는 주파수 |
| 음높이로 컷오프 바꾸기 | `Key > LPF` | 0~1 | 1이면 낮은 음에서 컷오프가 내려가고 높은 음에서 올라간다 |
| 컷오프를 변조하는 양 | `LP Mod Amt 1`, `LP Mod Amt 2` | 0~1 (-100~100 %, raw 0.5가 0 %, 0.75가 9.9 %, 처음 80 %와 15 %) | 고른 소스 두 개가 로우패스 컷오프를 움직이는 양 |
| 음량 엔벨로프 | `Env 1 Attack`, `Env 1 Decay`, `Env 1 Sustain`, `Env 1 Release` | Attack 0~1 (0 ms~60 s), Decay 0~1 (5 ms~60 s), Sustain 0~1 (0~100 %), Release 0~1 (10 ms~60 s) | 음량의 어택, 디케이, 유지 레벨, 릴리스 |
| 변조용 엔벨로프 | `Env 2 Attack`, `Env 2 Decay`, `Env 2 Sustain`, `Env 2 Release` | Env 1과 같다 | 음량에는 이어져 있지 않다. 변조 소스로만 쓴다 |
| Env 2를 반복 엔벨로프로 바꾸기 | `Env 2 Cyc On` | Env, Cyc | Cyc면 Env 2 자리에 Cycling Envelope가 온다. 음마다 다시 시작하는 LFO처럼 움직인다 |
| 반복 엔벨로프의 속도 단위 | `Cyc Env Mode` | Freq, Time, Ratio, Sync | 속도를 Hz, 시간, 음높이에 대한 비율, 박자 중 무엇으로 정할지 |
| 반복 엔벨로프의 속도 | `Cyc Env Rate`, `Cyc Env Time`, `Cyc Env Ratio`, `Cyc Env Synced` | 0~1 (0.17 Hz~1.70 kHz), 0~1 (100 ms~60 s), 0~1 (0.25~16), 0~21 (8~1/64) | `Cyc Env Mode`에서 고른 단위의 파라미터만 듣는다 |
| 반복 엔벨로프의 모양 | `Cyc Env Tilt`, `Cyc Env Hold` | 0~1 | Tilt는 꼭짓점의 위치를 앞뒤로 옮긴다. Hold는 꼭대기에 머무는 길이다 |
| LFO 파형 | `LFO Wave` | Sine, Triangle, Saw Up, Saw Down, Square, Sample & Hold, Wander, Linear Env, Exponential Env | Wander는 무작위 값 사이를 부드럽게 잇는다. 두 Env는 한 번만 내려가는 엔벨로프다 |
| LFO의 속도 단위 | `LFO Mode` | Freq, Time, Ratio, Sync | `Cyc Env Mode`와 같은 뜻 |
| LFO 속도 | `LFO Freq`, `LFO Time`, `LFO Ratio`, `LFO Synced` | 0~1 (0.17 Hz~1.70 kHz), 0~1 (100 ms~60 s), 0~1 (0.25~16), 0~21 (8~1/64) | `LFO Mode`에서 고른 단위의 파라미터만 듣는다. Ratio로 음정을 변조하면 FM 소리가 난다 |
| LFO 깊이 | `LFO Amount` | 0~1 (0~100 %) | LFO 전체의 세기 |
| LFO 깊이를 변조하는 양 | `LFO Mod Amt` | 0~1 (-100~100 %, raw 0.5가 0 %) | 고른 소스가 LFO의 깊이를 움직이는 양 |
| 음마다 LFO 다시 시작 | `LFO Retrig On` | Off/On | 켜면 음마다 LFO가 같은 위치에서 시작한다 |
| Mod 영역의 변조량 | `Mod Matrix Amt 1`, `Mod Matrix Amt 2`, `Mod Matrix Amt 3` | 0~1 (-100~100 %, raw 0.5가 0 %, 0.75가 9.9 %) | Mod 영역 세 칸의 양. 칸마다 소스와 대상은 따로 고른다 |
| 음마다 조금씩 달라지게 | `Drift` | 0~1 (0~100 %, 처음 7.2 %) | 보이스마다 음정과 컷오프가 조금씩 달라진다. 올리면 음이 더 어긋난다 |
| 보이스 모드별 양 | `Thickness`, `Spread`, `Strength`, `Poly Voice Depth` | 0~1 (0~100 %) | `Thickness`는 Mono에서 겹치는 세 보이스의 음량, `Spread`는 Stereo에서 좌우로 벌리는 폭, `Strength`는 Unison에서 보이스끼리 음정이 어긋나는 정도다. `Poly Voice Depth`는 Poly에서 쓰는 양으로 짐작한다 [미검증] |
| 레가토 | `Legato On` | Off/On | Mono 모드에서 겹쳐 친 음이 엔벨로프를 다시 시작하지 않는다 |
| 글라이드 | `Glide Time` | 0~1 (0 ms~2 s) | 겹쳐 친 음 사이를 미끄러지는 시간 |
| 음마다 피치 벤드 받기 | `Note Pitch Bend On` | Off/On | MPE의 음별 피치 벤드를 따를지 |
| 변조 소스 고르기 | 없음 | - | Shape, Pitch, LP, LFO의 소스와 Mod 영역의 소스·대상은 장치 화면에서 고른다. 장치 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 보이스 모드·동시 발음 수 | 없음 | - | Poly, Mono, Stereo, Unison과 Voices는 장치 화면에서 고른다. 장치 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 피치 벤드 폭 | 없음 | - | 장치 화면의 PB Range에서 사용자가 정한다 |

## 헷갈리는 이름
- 컷오프는 `LP Freq`다. `Filter Freq`나 `Cutoff`라는 이름은 없다. `HP Freq`는 하이패스라서 올리면 저역이 깎인다.
- `Drift`라는 파라미터는 장치 이름과 같지만 보이스마다 어긋나는 양이다. 음량도 필터도 아니다.
- `Volume`은 악기 전체의 출력이고 `Osc 1 Gain`은 믹서의 게인이다. 게인을 올리면 커지기만 하는 것이 아니라 필터에서 찌그러진다. 소리가 작으면 `Volume`을 쓴다.
- 어택이 둘이다. `Env 1 Attack`이 음량의 어택이다. `Env 2 Attack`은 변조용이라서, 바꿔도 음량은 그대로다. "어택을 느리게"는 `Env 1 Attack`이다.
- Amt로 끝나는 변조량은 raw 0.5가 0 %다. raw 0은 꺼짐이 아니라 -100 %다. 가운데 부근이 촘촘해서 raw 0.75가 9.9 %밖에 안 된다. `{"text": "40 %"}`처럼 쓴다.
- `LP Mod Amt 1`은 양만 정한다. 무엇이 컷오프를 움직이는지는 장치 화면의 소스가 정한다. 처음 실은 상태에서는 `LP Mod Amt 1`이 80 %이고, 소스는 Env 2로 짐작한다 [미검증].
- 속도 파라미터가 넷씩 있다. `LFO Mode`가 Freq면 `LFO Freq`만, Time이면 `LFO Time`만, Ratio면 `LFO Ratio`만, Sync면 `LFO Synced`만 듣는다. Cycling Envelope도 `Cyc Env Mode`에 따라 하나만 듣는다. Hz 속도의 이름은 서로 다르다. LFO는 `LFO Freq`이고 Cycling Envelope는 `Cyc Env Rate`다.
- `LFO Amount`는 LFO의 세기이고 `LFO Mod Amt`는 다른 소스가 그 세기를 움직이는 양이다.
- `Spread`는 Stereo 모드에서만, `Thickness`는 Mono 모드에서만, `Strength`는 Unison 모드에서만 듣는다. 모드는 LOM 파라미터가 아니다. Operator의 `Spread`와 이름은 같지만 조건이 다르다.
- `Osc Retrig On`은 오실레이터의 위상을, `LFO Retrig On`은 LFO를 다시 시작한다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름). 옛 이름이 거부되지 않고 비슷한 이름에 들어갈 수 있다. `LFO Rate`를 쓰면 `LFO Ratio`가 바뀐다 [미검증].

- `LFO Time Mode` → `LFO Mode`
- `LFO Rate` → `LFO Freq`
- `LFO Amt` → `LFO Amount`
- `Cyc Env Time Mode` → `Cyc Env Mode`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. 변조 소스는 처음 실은 상태 그대로라고 보고 썼다.

사인 서브 베이스. 오실레이터 1만 사인으로 쓰고 컷오프 변조를 끈다.

```json
{"Osc 1 Wave": {"item": "Sine"}, "Osc 1 Oct": -1, "Osc 2 On": 0, "Noise On": 0, "LP Freq": {"text": "500 Hz"}, "LP Mod Amt 1": {"text": "0.0 %"}, "LP Mod Amt 2": {"text": "0.0 %"}, "Env 1 Sustain": {"text": "100 %"}, "Env 1 Release": {"text": "100 ms"}}
```

플럭. 컷오프를 낮추고 Env 2로 짧게 연다. `LP Mod Amt 1`의 소스가 Env 2가 아니면 사용자에게 소스를 확인받는다.

```json
{"Osc 1 Wave": {"item": "Saw"}, "LP Type": {"item": "II"}, "LP Freq": {"text": "300 Hz"}, "LP Res": 0.3, "LP Mod Amt 1": {"text": "60 %"}, "Env 2 Decay": {"text": "250 ms"}, "Env 2 Sustain": 0, "Env 1 Decay": {"text": "400 ms"}, "Env 1 Sustain": 0, "Env 1 Release": {"text": "150 ms"}}
```

느린 패드. 어택과 릴리스를 길게 하고 보이스를 더 어긋나게 한다.

```json
{"Osc 1 Wave": {"item": "Saw"}, "Osc 2 Wave": {"item": "Saw"}, "Osc 2 Oct": 0, "Env 1 Attack": {"text": "800 ms"}, "Env 1 Sustain": {"text": "80 %"}, "Env 1 Release": {"text": "2 s"}, "LP Freq": {"text": "2 kHz"}, "Drift": {"text": "20 %"}}
```

거친 베이스. 게인을 올려 필터를 찌그러뜨린다.

```json
{"Osc 1 Wave": {"item": "Saturated"}, "Osc 1 Oct": -1, "Osc 1 Gain": {"db": 3}, "LP Type": {"item": "I"}, "LP Freq": {"text": "800 Hz"}, "LP Res": 0.4, "Volume": {"db": -9}}
```

## 한계
- 변조 소스(Shape, Pitch, LP, LFO)와 Mod 영역의 소스·대상은 LOM 파라미터가 아니다. 양만 쓸 수 있다. 소스를 바꿔야 하면 사용자가 장치 화면에서 고른다.
- 보이스 모드, 동시 발음 수, 피치 벤드 폭도 LOM 파라미터가 아니다. 모노 리드나 유니즌이 필요하면 사용자가 Mode를 바꾸거나, 그 모드로 저장된 프리셋을 `browser_search`로 찾아 싣는다.
- 장치 객체에 이 기능들의 속성이 있는지는 Live에서 확인하지 않았다. `lom_describe`에 속성이 나오면 `lom_set`으로 쓸 수 있다.
- 프리셋이 랙으로 실리면 Drift는 체인 안에 있다.
