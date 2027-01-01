# Operator

## 식별
- 키: `Operator`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 195개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.9 Operator(32.9.1~32.9.10), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
오실레이터 네 개(A, B, C, D)가 소리를 만든다. 알고리즘이 각 오실레이터를 밖으로 내보낼지, 다른 오실레이터의 주파수를 흔드는 데 쓸지 정한다. 밖으로 나가는 오실레이터를 캐리어, 다른 오실레이터를 흔드는 오실레이터를 모듈레이터라고 부른다. 오실레이터마다 음량 엔벨로프가 하나씩 있다. 오실레이터의 합은 필터를 지나고, 그다음 셰이퍼를 지나 출력으로 나간다. LFO와 피치 엔벨로프는 오실레이터의 음정, 필터, 그리고 따로 고르는 두 번째 대상을 움직인다. 기본 패치는 A만 0 dB이고 B, C, D의 레벨은 -inf dB다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~6 dB, 기본 -18 dB) | 악기 전체의 출력 |
| 전체 음정 옮기기 | `Transpose` | -48~48 st | 악기 전체를 반음 단위로 옮긴다. 울리고 있는 음에도 적용된다 |
| 피치 벤드 폭 | `PB Range` | 0~24 st | 피치 벤드가 움직이는 폭 |
| 팬 | `Panorama` | -1~1 (50L~50R) | 좌우 위치 |
| 팬을 음높이·무작위로 흔들기 | `Pan < Key`, `Pan < Rnd` | 0~100 | 음높이나 무작위 값이 팬을 바꾸는 정도 |
| 고역의 양 | `Tone` | 0~1 (0~100 %, 기본 70 %) | 오실레이터가 내는 고역 성분의 양. 높이면 밝아지고 앨리어싱이 는다 |
| 두 겹으로 벌리기 | `Spread` | 0~100 % | 살짝 어긋난 두 음을 좌우로 벌려 코러스처럼 만든다. CPU를 더 쓴다 |
| 글라이드 | `Glide On`, `Glide Time` | Off/On, 0~1 (0.10 ms~10 s) | 음과 음 사이를 미끄러지게 잇는다 |
| 모든 엔벨로프의 속도 | `Time` | -100~100 % | 엔벨로프 일곱 개의 시간을 한꺼번에 늘리거나 줄인다. Beat·Sync 모드의 반복 간격은 바뀌지 않는다 |
| 음높이에 따른 엔벨로프 속도 | `Time < Key` | -100~100 % | 높은 음일수록 엔벨로프가 빨라지는 정도 |
| 알고리즘 고르기 | `Algorithm` | 11개 항목(`Alg. 1`~`Alg. 11`) | 오실레이터를 잇는 방식. `Alg. 1`은 D→C→B→A로 한 줄로 이어져 A만 밖으로 나가고, `Alg. 11`은 네 개가 모두 밖으로 나가는 것으로 안다 [미검증] |
| 오실레이터 켜기 | `Osc-A On`, `Osc-B On`, `Osc-C On`, `Osc-D On` | Off/On | 오실레이터를 켜고 끈다 |
| 오실레이터 레벨 | `Osc-A Level`, `Osc-B Level`, `Osc-C Level`, `Osc-D Level` | 0~1 (-inf dB~0 dB) | 캐리어면 음량이고, 모듈레이터면 FM의 깊이라서 음색이 바뀐다 |
| 오실레이터 파형 | `Osc-A Wave`, `Osc-B Wave`, `Osc-C Wave`, `Osc-D Wave` | 23개 항목(Sine, Sine 4 Bit, Sine 8 Bit, Saw 3~64, Saw D, Square 3~64, Square D, Triangle, Noise Looped, Noise White, User) | 파형. Saw와 Square 뒤의 숫자는 배음 수다. 숫자가 작을수록 어둡고 앨리어싱이 적다 |
| 주파수 배수(정수) | `A Coarse`, `B Coarse`, `C Coarse`, `D Coarse` | 0~48 (raw 0은 0.5배, 1은 1배) | 연주한 음의 주파수에 곱하는 정수 배수. 모듈레이터의 배수가 음색을 정한다 |
| 주파수 배수(소수) | `A Fine`, `B Fine`, `C Fine`, `D Fine` | 0~1000 | 정수 배수에 더하는 소수 부분. 올리면 배음이 어긋난 소리가 된다 |
| 고정 주파수 모드 | `A Fix On `, `B Fix On `, `C Fix On `, `D Fix On ` | Off/On | 켜면 연주한 음과 상관없이 정해 둔 주파수로 울린다. 이름 끝에 공백이 있다 |
| 고정 주파수 | `A Fix Freq`, `B Fix Freq`, `C Fix Freq`, `D Fix Freq` | 0~1 (10 Hz~2 kHz) | 고정 주파수 모드의 주파수 |
| 고정 주파수의 배수 | `A Fix Freq Mul`, `B Fix Freq Mul`, `C Fix Freq Mul`, `D Fix Freq Mul` | 0~5 (표시 0.001~10) | 고정 주파수에 곱하는 값 |
| 벨로시티로 주파수 바꾸기 | `A Freq<Vel`, `B Freq<Vel`, `C Freq<Vel`, `D Freq<Vel` | -100~100 | 세게 칠수록 주파수가 올라가거나 내려간다 |
| 위 변화를 정수 배수로 맞추기 | `A Quantize`, `B Quantize`, `C Quantize`, `D Quantize` | Off/On | 벨로시티에 따른 주파수 변화를 정수 배수로만 움직이게 한다 |
| 자기 자신을 변조 | `Osc-A Feedb`, `Osc-B Feedb`, `Osc-C Feedb`, `Osc-D Feedb` | 0~100 % | 오실레이터가 자기 주파수를 흔든다. 다른 오실레이터가 변조하지 않는 오실레이터에만 듣는다 |
| 시작 위상 | `Osc-A Phase`, `Osc-B Phase`, `Osc-C Phase`, `Osc-D Phase` | 0~100 % | 파형이 시작하는 위치 |
| 음마다 위상 다시 시작 | `Osc-A Retrig`, `Osc-B Retrig`, `Osc-C Retrig`, `Osc-D Retrig` | Off/On | 켜면 음마다 파형이 같은 위치에서 시작한다 |
| 벨로시티·음높이로 레벨 바꾸기 | `Osc-A Lev < Vel`, `Osc-B Lev < Vel`, `Osc-C Lev < Vel`, `Osc-D Lev < Vel`, `Osc-A Lev < Key`, `Osc-B Lev < Key`, `Osc-C Lev < Key`, `Osc-D Lev < Key` | -100~100 % | 벨로시티나 음높이(C3 기준)가 레벨을 바꾸는 정도 |
| 피치 엔벨로프·LFO를 받을지 | `Osc-A < Pe`, `Osc-B < Pe`, `Osc-C < Pe`, `Osc-D < Pe`, `Osc-A < LFO`, `Osc-B < LFO`, `Osc-C < LFO`, `Osc-D < LFO` | Off/On | 이 오실레이터의 음정이 피치 엔벨로프나 LFO를 따르는지 |
| 음량 엔벨로프 시간 | `Ae Attack`, `Be Attack`, `Ce Attack`, `De Attack`, `Ae Decay`, `Be Decay`, `Ce Decay`, `De Decay`, `Ae Release`, `Be Release`, `Ce Release`, `De Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (1 ms~60 s) | 오실레이터마다 있는 음량 엔벨로프의 어택, 디케이, 릴리스 |
| 음량 엔벨로프 레벨 | `Ae Init`, `Be Init`, `Ce Init`, `De Init`, `Ae Peak`, `Be Peak`, `Ce Peak`, `De Peak`, `Ae Sustain`, `Be Sustain`, `Ce Sustain`, `De Sustain` | 0~1 (-inf dB~0 dB) | 시작 레벨, 어택 끝의 레벨, 유지 레벨 |
| 엔벨로프 반복 방식 | `Ae Mode`, `Be Mode`, `Ce Mode`, `De Mode` | None, Loop, Beat, Sync, Trigger | Loop는 누르고 있는 동안 반복한다. Beat와 Sync는 박자 간격으로 다시 시작한다(Sync는 16분음표에 맞춘다). Trigger는 Note Off를 무시한다 |
| Loop 모드의 되돌아가는 시간 | `Ae Loop`, `Be Loop`, `Ce Loop`, `De Loop` | 0~1 (0.20 ms~20 s) | Loop 모드에서 유지 레벨에서 시작 레벨로 돌아가는 시간. 장치 화면의 Loop Time이다 |
| Beat·Sync 모드의 반복 간격 | `Ae Retrig`, `Be Retrig`, `Ce Retrig`, `De Retrig` | 0~14 (1/48~4) | Beat·Sync 모드에서 엔벨로프가 다시 시작하는 간격. 장치 화면의 Repeat이다 |
| 벨로시티로 엔벨로프 속도 바꾸기 | `Ae R < Vel`, `Be R < Vel`, `Ce R < Vel`, `De R < Vel` | -100~100 % | 세게 칠수록 엔벨로프가 빨라지거나 느려진다 |
| 필터 켜기 | `Filter On` | Off/On | 필터를 켜고 끈다 |
| 필터 종류 | `Filter Type` | Lowpass, Highpass, Bandpass, Notch, Morph | 필터의 모양 |
| 필터 회로 | `Filter Circuit - LP/HP`, `Filter Circuit - BP/NO/Morph` | Clean, OSR, MS2, SMP, PRD / Clean, OSR | 필터의 성격. 종류가 Lowpass·Highpass면 앞의 파라미터를, 나머지면 뒤의 파라미터를 쓴다 |
| 필터 기울기 | `Filter Slope` | 12 dB, 24 dB | 깎이는 가파르기 |
| 필터 컷오프 | `Filter Freq` | 0~1 (30 Hz~18.5 kHz, 기본 12 kHz) | 필터가 걸리는 주파수 |
| 필터 레조넌스 | `Filter Res` | 0~1.25 (0~125 %) | Lowpass·Highpass에서는 컷오프 부근을 키운다. Bandpass·Notch에서는 대역의 폭이다 |
| 필터 모양을 연속으로 바꾸기 | `Filter Morph` | 0~1 | 종류가 Morph일 때 lowpass → bandpass → highpass → notch → lowpass로 움직인다 |
| 필터 드라이브 | `Filter Drive` | 0~24 dB | 필터 앞의 입력을 키워 찌그러뜨린다. Clean 회로와 Morph에서는 듣지 않는다 |
| 벨로시티·음높이로 컷오프 바꾸기 | `Filt < Vel`, `Filt < Key` | -100~100 %, -200~200 % | 세게 칠수록, 높은 음일수록 컷오프가 올라가는 정도. `Filt < Key` 100 %면 한 옥타브에 두 배다 |
| 필터 엔벨로프의 깊이 | `Fe Amount` | -100~100 % | 필터 엔벨로프가 컷오프를 움직이는 양. 기본 0 %라서 올려야 엔벨로프가 들린다 |
| LFO로 컷오프 흔들기 | `Filt < LFO` | Off/On | 켜면 LFO가 컷오프를 움직인다 |
| 필터 엔벨로프 시간 | `Fe Attack`, `Fe Decay`, `Fe Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (1 ms~60 s) | 필터 엔벨로프의 어택, 디케이, 릴리스 |
| 필터 엔벨로프 레벨 | `Fe Init`, `Fe Peak`, `Fe Sustain`, `Fe End` | 0~1 (0~100 %) | 시작, 어택 끝, 유지, 릴리스가 끝난 뒤의 값 |
| 필터 엔벨로프 곡선 | `Fe A Slope`, `Fe D Slope`, `Fe R Slope` | -1~1 (-100~100 %) | 구간의 휘어짐. 0은 직선, 양수는 처음에 빠르다 |
| 필터 엔벨로프 반복 | `Fe Mode`, `Fe Loop`, `Fe Retrig`, `Fe R < Vel` | 음량 엔벨로프와 같다 | 음량 엔벨로프의 Mode, Loop, Retrig, R < Vel과 같은 뜻 |
| 셰이퍼 | `Shaper Type`, `Shaper Drive`, `Shaper Mix` | Off, Soft, Hard, Sine, 4Bit / -12~12 dB / 0~100 % | 필터 뒤의 웨이브셰이퍼. Drive는 입력 크기, Mix는 원음과 섞는 비율이다 |
| LFO 켜기 | `LFO On` | Off/On | LFO를 켜고 끈다. 기본은 꺼져 있다 |
| LFO 파형 | `LFO Type` | Sine, Square, Triangle, SwUp, SwDown, S&H, Noise | LFO의 모양 |
| LFO 속도 범위 | `LFO Range` | Low, High, Sync | Low는 느린 범위(50초 주기~30 Hz), High는 가청 범위(8 Hz~12 kHz), Sync는 템포에 맞춘다 |
| LFO 속도 | `LFO Rate`, `LFO Sync` | 0~127 / 0~14 (1/48~4) | Range가 Low·High면 `LFO Rate`, Sync면 `LFO Sync`가 속도다 |
| 음높이에 따른 LFO 속도 | `LFO R < K` | 0~1 (0~100 %) | 100 %면 LFO가 음높이를 따라가 오실레이터처럼 움직인다 |
| 음마다 LFO 다시 시작 | `LFO Retrigger` | Off/On | 켜면 음마다 LFO가 처음부터 시작한다 |
| LFO 깊이 | `LFO Amt` | 0~1 (0~100 %) | LFO 전체의 깊이. 아래 두 대상의 양에 모두 곱해진다 |
| LFO가 오실레이터·필터를 흔드는 양 | `LFO Amt A` | -100~100 % | `Osc-A < LFO`~`Osc-D < LFO`와 `Filt < LFO`로 켠 대상에 가는 양. 장치 화면의 Dest. A 슬라이더다 |
| LFO의 두 번째 대상 | `LFO Dst B`, `LFO Amt B` | 24개 항목 / -100~100 % | 따로 고르는 대상 하나와 그 양. 항목은 Off, OSC Volume A~D, Filter Freq, Filter Res, Volume, Panorama, Tone, Time 등이다 |
| 벨로시티로 LFO 깊이 바꾸기 | `LFO < Vel` | -1~1 (-100~100 %) | 세게 칠수록 LFO가 깊어지거나 얕아진다 |
| 피치 엔벨로프가 LFO 속도를 움직일지 | `LFO < Pe` | Off/On | 켜면 LFO의 속도가 피치 엔벨로프를 따른다 |
| LFO 엔벨로프 | `Le Attack`, `Le Decay`, `Le Release`, `Le Init`, `Le Peak`, `Le Sustain`, `Le End`, `Le Mode`, `Le Loop`, `Le Retrig`, `Le R < Vel` | 음량 엔벨로프와 같다 | LFO의 깊이를 시간에 따라 바꾼다 |
| 피치 엔벨로프 켜기 | `Pe On` | Off/On | 피치 엔벨로프를 켜고 끈다. 기본은 꺼져 있다 |
| 피치 엔벨로프 깊이 | `Pe Amount` | -1~1 (-100~100 %) | 100 %면 아래 레벨 그대로 음정이 움직이고, 음수면 뒤집힌다 |
| 피치 엔벨로프 레벨 | `Pe Init`, `Pe Peak`, `Pe Sustain`, `Pe End` | -48~48 st | 시작, 어택 끝, 유지, 릴리스 뒤의 음정 변화 |
| 피치 엔벨로프 시간과 곡선 | `Pe Attack`, `Pe Decay`, `Pe Release`, `Pe A Slope`, `Pe D Slope`, `Pe R Slope` | 필터 엔벨로프와 같다 | 구간의 시간과 휘어짐 |
| 피치 엔벨로프 반복 | `Pe Mode`, `Pe Loop`, `Pe Retrig`, `Pe R < Vel` | 음량 엔벨로프와 같다 | 음량 엔벨로프의 Mode, Loop, Retrig, R < Vel과 같은 뜻 |
| 피치 엔벨로프가 오실레이터에 가는 양 | `Pe Amt A` | -100~100 % | `Osc-A < Pe`~`Osc-D < Pe`와 `LFO < Pe`로 켠 대상에 가는 양. 장치 화면의 Dest. A 슬라이더다 |
| 피치 엔벨로프의 두 번째 대상 | `Pe Dst B`, `Pe Amt B` | 24개 항목 / -100~100 % | 따로 고르는 대상 하나와 그 양. 항목은 `LFO Dst B`와 같다 |
| 동시 발음 수 | 없음 | - | 장치 화면의 Voices에서 사용자가 정한다 |
| 사용자 파형 그리기 | 없음 | - | 파형을 `User`로 고를 수는 있다. 배음은 장치 화면에서 사용자가 그린다 |
| 보간·안티앨리어스 | 없음 | - | 장치 화면에서 사용자가 켜고 끈다 |
| 벨로시티·애프터터치·모드 휠의 대상 | 없음 | - | 장치 화면의 전역 영역에서 사용자가 고른다 |

## 헷갈리는 이름
- `Volume`은 악기 전체의 출력이다. `Osc-A Level`은 오실레이터 하나의 세기다. 소리가 작으면 `Volume`을, 음색을 바꾸려면 모듈레이터의 Level을 바꾼다.
- 같은 Level이라도 캐리어의 Level은 음량이고 모듈레이터의 Level은 음색이다. 어느 오실레이터가 캐리어인지는 `Algorithm`이 정한다.
- 컷오프는 `Filter Freq`다. `A Fix Freq`는 오실레이터의 고정 주파수이고 필터와 상관없다.
- 음정을 옮기는 파라미터가 셋이다. `Transpose`는 악기 전체를 반음으로 옮긴다. `A Coarse`는 오실레이터 하나의 주파수 배수다(2는 한 옥타브 위). `Pe Init` 같은 피치 엔벨로프 레벨은 시간에 따라 움직이는 음정이다.
- `Time`은 모든 엔벨로프의 속도다. `Glide Time`은 글라이드 시간이고, `Ae Loop`는 Loop 모드에서 되돌아가는 시간이다. 서로 상관없다.
- `Tone`은 필터가 아니다. 오실레이터가 내는 고역의 양이다. 어둡게 하려면 먼저 `Filter Freq`를 쓴다.
- Retrig가 셋이다. `Osc-A Retrig`는 오실레이터의 위상을 다시 시작한다. `LFO Retrigger`는 LFO를 다시 시작한다. `Ae Retrig`는 Beat·Sync 모드의 반복 간격이다.
- 엔벨로프 이름의 앞 글자가 주인을 뜻한다. `Ae`, `Be`, `Ce`, `De`는 오실레이터 A~D의 음량, `Fe`는 필터, `Pe`는 피치, `Le`는 LFO다. "어택을 느리게"는 대개 캐리어의 음량 엔벨로프(`Ae Attack`)를 뜻한다.
- 필터 엔벨로프를 움직여도 `Fe Amount`가 0 %면 소리가 바뀌지 않는다. 피치 엔벨로프는 `Pe On`, LFO는 `LFO On`을 먼저 켠다.
- `A Fix On `, `B Fix On `, `C Fix On `, `D Fix On `은 이름 끝에 공백이 있다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증].

사인 서브 베이스. 기본 패치에서 A만 쓰고 한 옥타브 내린다.

```json
{"Algorithm": {"item": "Alg. 1"}, "Osc-A Wave": {"item": "Sine"}, "Osc-B Level": 0, "Osc-C Level": 0, "Osc-D Level": 0, "Transpose": -12, "Ae Release": {"text": "80 ms"}, "Volume": {"db": -12}}
```

FM 일렉트릭 피아노. B가 A를 변조한다. B의 배수를 높이고 B의 엔벨로프를 짧게 해서 타건 순간에만 금속성이 나게 한다.

```json
{"Algorithm": {"item": "Alg. 1"}, "Osc-A Wave": {"item": "Sine"}, "Osc-B Wave": {"item": "Sine"}, "B Coarse": 14, "Osc-B Level": {"db": -14}, "Be Decay": {"text": "300 ms"}, "Be Sustain": 0, "Ae Decay": {"text": "2 s"}, "Ae Sustain": 0, "Ae Release": {"text": "300 ms"}}
```

플럭. 톱니파에 로우패스를 걸고 필터 엔벨로프로 짧게 연다.

```json
{"Osc-A Wave": {"item": "Saw 32"}, "Filter On": 1, "Filter Type": {"item": "Lowpass"}, "Filter Slope": {"item": "24 dB"}, "Filter Freq": {"text": "400 Hz"}, "Filter Res": 0.3, "Fe Amount": 60, "Fe Decay": {"text": "250 ms"}, "Fe Sustain": 0, "Ae Decay": {"text": "400 ms"}, "Ae Sustain": 0, "Ae Release": {"text": "150 ms"}}
```

느린 패드. 어택과 릴리스를 길게 하고 Spread로 벌린다.

```json
{"Osc-A Wave": {"item": "Saw 16"}, "Ae Attack": {"text": "800 ms"}, "Ae Release": {"text": "2 s"}, "Spread": 40, "Filter Freq": {"text": "2 kHz"}, "Filter Res": 0.2}
```

## 한계
- 알고리즘 11개의 연결 모양은 매뉴얼에 그림으로만 있다. `Alg. 1`과 `Alg. 11` 말고는 이 문서에 적지 않았다. 다른 알고리즘을 쓸 때는 사용자에게 장치 화면의 그림을 확인받는다.
- 동시 발음 수, 사용자 파형의 배음, 보간, 안티앨리어스, 벨로시티·애프터터치·모드 휠의 대상은 LOM에 없다. 사용자가 장치 화면에서 한다.
- 프리셋은 `browser_search`와 `load_browser_item`으로 싣는다. 프리셋이 랙으로 실리면 Operator는 체인 안에 있다.
