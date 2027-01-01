# Wavetable

## 식별
- 키: `InstrumentVector`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 93개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.13 Wavetable(32.13.1~32.13.9), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
웨이브테이블 오실레이터 두 개와 서브 오실레이터가 소리를 만든다. 웨이브테이블은 짧은 파형을 여러 개 늘어놓은 것이다. 오실레이터는 그 안의 한 위치를 읽고, 위치를 옮기면 음색이 바뀐다. 오실레이터마다 이펙트(FM, Classic, Modern) 하나로 파형을 더 바꿀 수 있다. 유니즌을 켜면 오실레이터 하나가 여러 겹으로 울린다. 오실레이터의 소리는 필터 두 개를 지난다. 두 필터를 잇는 방식은 라우팅(Serial, Parallel, Split)이 정한다. Amp 엔벨로프가 음량을 만든다. Env 2, Env 3, LFO 1, LFO 2와 MIDI 소스(벨로시티, 음높이, 피치 벤드 등)는 변조 매트릭스에서 이어 준 대상만 움직인다. 웨이브테이블, 이펙트 종류, 유니즌 모드, 라우팅, 매트릭스는 파라미터 목록에 없다. 처음 실으면 오실레이터 1만 켜져 있다. 필터 1은 Lowpass이고 20.5 kHz로 열려 있다. 필터 2, 오실레이터 2, 서브는 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~0 dB, raw 0.5가 -12 dB, 처음 -9 dB) | 악기 전체의 출력 |
| 전체 음정 옮기기 | `Transpose` | -48~48 st | 악기 전체를 반음 단위로 옮긴다. 오실레이터와 서브가 모두 따라간다 |
| 글라이드 | `Glide` | 0~1 (0 ms~20 s, raw 0.25가 78.1 ms, 0.5가 1.25 s) | 겹쳐 친 음 사이를 미끄러지는 시간. Mono일 때만 듣는다 |
| 유니즌의 양 | `Unison Amount` | 0~1 (0~100 %, 처음 30 %) | 유니즌 효과의 세기. 하는 일은 유니즌 모드마다 다르다. 모드가 None이면 듣지 않는다 |
| 엔벨로프와 LFO의 속도 | `Time` | 0~1 (-100~100 %, raw 0.5가 0 %) | 엔벨로프와 LFO의 시간을 한꺼번에 바꾼다. 음수면 빨라지고 양수면 느려진다 |
| 변조 전체의 양 | `Global Mod Amount` | 0~1 (0~200 %, raw 0.5가 100 %) | 변조 매트릭스에 있는 모든 변조량에 곱하는 값 |
| 오실레이터 켜기 | `Osc 1 On`, `Osc 2 On` | Off/On (처음 On, Off) | 오실레이터를 켜고 끈다 |
| 오실레이터 음정(반음) | `Osc 1 Transp`, `Osc 2 Transp` | -24~24 st | 오실레이터 하나를 반음 단위로 옮긴다. 매뉴얼에서는 Semi다. `Transpose`에 더해진다 |
| 오실레이터 음정(센트) | `Osc 1 Detune`, `Osc 2 Detune` | 0~1 (-50~50 ct, raw 0.5가 0 ct) | 오실레이터 하나를 센트 단위로 옮긴다 |
| 웨이브테이블 위치 | `Osc 1 Pos`, `Osc 2 Pos` | 0~1 (0~100 %) | 테이블 안에서 읽는 위치. 옮기면 음색이 바뀐다. 어떤 소리가 나는지는 고른 테이블에 달렸다 |
| 오실레이터 이펙트의 첫째 값 | `Osc 1 Effect 1`, `Osc 2 Effect 1` | 0~1 (-100~100 %, raw 0.5가 0 %) | 이펙트 종류에 따라 뜻이 바뀐다. FM이면 Tune(변조 오실레이터의 음정, 50 %가 한 옥타브 위, 100 %가 두 옥타브 위), Classic이면 PW(펄스 폭), Modern이면 Warp로 짐작한다. 범위가 양쪽으로 열려 있어서 그렇게 이었다 [미검증] |
| 오실레이터 이펙트의 둘째 값 | `Osc 1 Effect 2`, `Osc 2 Effect 2` | 0~1 (0~100 %) | FM이면 Amt(변조의 세기), Classic이면 Sync, Modern이면 Fold로 짐작한다 [미검증]. 종류를 바꿔도 두 값은 그대로 남는다 |
| 오실레이터 팬 | `Osc 1 Pan`, `Osc 2 Pan` | 0~1 (50L~50R, raw 0.5가 C) | 오실레이터의 좌우 위치 |
| 오실레이터 게인 | `Osc 1 Gain`, `Osc 2 Gain` | 0~1 (-inf dB~0 dB, raw 0.5가 -6 dB, 처음 0 dB) | 오실레이터 하나의 출력 |
| 서브 오실레이터 켜기 | `Sub On` | Off/On (처음 Off) | 서브 오실레이터를 켜고 끈다 |
| 서브 음색 | `Sub Tone` | 0~1 (0~100 %) | 0 %면 사인파다. 올리면 배음이 는다 |
| 서브 게인 | `Sub Gain` | 0~1 (-inf dB~0 dB, raw 0.5가 -6 dB, 처음 -6 dB) | 서브 오실레이터의 출력 |
| 서브 옥타브 | `Sub Transpose` | 항목 0, -1, -2 (처음 -1) | 연주한 음과 `Transpose`를 따른 음정에서 서브를 0, 1, 2옥타브 내린다 |
| 필터 켜기 | `Flt 1 On`, `Flt 2 On` | Off/On (처음 On, Off) | 필터를 켜고 끈다 |
| 필터 종류 | `Flt 1 Type`, `Flt 2 Type` | Lowpass, Highpass, Bandpass, Notch, Morph (처음 Lowpass, Highpass) | 필터의 모양 |
| 필터 회로 | `Flt 1 LP/HP`, `Flt 2 LP/HP`, `Flt 1 BP/NO/MO`, `Flt 2 BP/NO/MO` | Clean, OSR, MS2, SMP, PRD / Clean, OSR | 필터의 성격. 종류가 Lowpass·Highpass면 앞의 두 파라미터를, Bandpass·Notch·Morph면 뒤의 두 파라미터를 쓴다. Clean은 깨끗하고 CPU를 적게 쓴다. 나머지는 아날로그 회로를 본떠서 레조넌스가 찌그러지는 모양이 서로 다르다 |
| 필터 기울기 | `Flt 1 Slope`, `Flt 2 Slope` | 항목 12, 24 (dB) | 깎이는 가파르기 |
| 필터 컷오프 | `Flt 1 Freq`, `Flt 2 Freq` | 0~1 (20 Hz~20.5 kHz, raw 0.5가 640 Hz, 처음 20.5 kHz와 20 Hz) | 필터가 걸리는 주파수 |
| 필터 레조넌스 | `Flt 1 Res`, `Flt 2 Res` | 0~1 (0~125 %) | 컷오프 부근을 키운다 |
| 필터 드라이브 | `Flt 1 Drive`, `Flt 2 Drive` | 0~1 (0~24 dB) | 필터 앞의 입력을 키워 찌그러뜨린다. 종류가 Lowpass·Highpass·Bandpass이고 회로가 Clean이 아닐 때만 듣는다 |
| 필터 모양을 연속으로 바꾸기 | `Flt 1 Morph`, `Flt 2 Morph` | 0~1 (raw 0이 lowpass, 0.25가 bandpass, 0.5가 highpass, 0.75가 notch, 1이 다시 lowpass) | 종류가 Morph일 때 필터의 모양을 이어서 바꾼다 |
| Amp 엔벨로프 시간 | `Amp Attack`, `Amp Decay`, `Amp Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (1.5 ms~20 s). raw 0.25가 약 80 ms, 0.5가 1.25 s. 처음 1 ms, 600 ms, 600 ms | 음량의 어택, 디케이, 릴리스 |
| Amp 엔벨로프 유지 레벨 | `Amp Sustain` | 0~1 (-inf dB~0 dB, raw 0.5가 -12 dB, 처음 -6 dB) | 디케이가 끝난 뒤 머무는 음량 |
| Amp 엔벨로프 곡선 | `Amp A Slope`, `Amp D Slope`, `Amp R Slope` | 0~1 (-100~100 %, raw 0.5가 0 %, 처음 0 %, 50 %, 50 %) | 구간의 휘어짐. 0 %는 직선이다. 양수는 처음에 빠르고, 음수는 끝에 빠르다 |
| Amp 엔벨로프 반복 | `Amp Loop Mode` | None, Trigger, Loop | None은 Note Off까지 유지 레벨에 머문다. Trigger는 음의 길이와 상관없이 모든 구간을 한 번 지난다. Loop는 유지하지 않고 보이스가 끝날 때까지 엔벨로프를 되풀이한다 |
| 변조용 엔벨로프 시간 | `Env 2 Attack`, `Env 2 Decay`, `Env 2 Release`, `Env 3 Attack`, `Env 3 Decay`, `Env 3 Release` | Amp 엔벨로프와 같다 | Env 2와 Env 3의 어택, 디케이, 릴리스. 매트릭스에서 이어 준 대상만 움직인다 |
| 변조용 엔벨로프 값 | `Env 2 Initial`, `Env 2 Peak`, `Env 2 Sustain`, `Env 2 Final`, `Env 3 Initial`, `Env 3 Peak`, `Env 3 Sustain`, `Env 3 Final` | 0~1 (0~100 %, 처음 0 %, 100 %, 50 %, 0 %) | 시작 값, 어택 끝의 값, 유지 값, 릴리스가 끝난 뒤의 값. Amp 엔벨로프에는 Initial, Peak, Final이 없다 |
| 변조용 엔벨로프 곡선 | `Env 2 A Slope`, `Env 2 D Slope`, `Env 2 R Slope`, `Env 3 A Slope`, `Env 3 D Slope`, `Env 3 R Slope` | Amp 엔벨로프와 같다 | 구간의 휘어짐 |
| 변조용 엔벨로프 반복 | `Env 2 Loop Mode`, `Env 3 Loop Mode` | None, Trigger, Loop | `Amp Loop Mode`와 같은 뜻 |
| LFO 파형 | `LFO 1 Wave`, `LFO 2 Wave` | Sine, Triangle, Sawtooth, Rectangle, Noise | LFO의 모양. 매뉴얼의 Square가 Rectangle, Random이 Noise다 |
| LFO 파형 변형 | `LFO 1 Morph`, `LFO 2 Morph` | 0~1 (-100~100 %, raw 0.5가 0 %) | 고른 파형을 비튼다. Sine·Sawtooth는 기울기가, Triangle은 좌우 대칭이, Rectangle은 펄스 폭이, Noise는 큰 값이 나오는 빈도가 바뀐다. 매뉴얼에서는 Shape 슬라이더다 |
| LFO 속도 단위 | `LFO 1 Sync`, `LFO 2 Sync` | Free, Tempo | Free는 Hz, Tempo는 곡의 템포에 맞춘 박자 |
| LFO 속도(Hz) | `LFO 1 Freq`, `LFO 2 Freq` | 0~1 (0.01~30 Hz, raw 0.5가 3.76 Hz, 처음 1 Hz) | Sync가 Free일 때의 속도 |
| LFO 속도(박자) | `LFO 1 Synced`, `LFO 2 Synced` | 0~21 (8~1/64, raw 15가 1/8) | Sync가 Tempo일 때의 속도. 숫자가 클수록 빠르다 |
| LFO 깊이 | `LFO 1 Amount`, `LFO 2 Amount` | 0~1 (0~100 %, 처음 100 %) | LFO 출력의 세기. 매트릭스의 변조량에 곱해진다 |
| LFO 시작 위상 | `LFO 1 Offset`, `LFO 2 Offset` | 0~1 (0~360°) | LFO가 시작하는 위치 |
| LFO가 서서히 들어오는 시간 | `LFO 1 Attack`, `LFO 2 Attack` | 0~1 (0 ms~20 s, raw 0.25가 78.1 ms) | Note On 뒤에 LFO가 커지는 데 걸리는 시간 |
| 음마다 LFO 다시 시작 | `LFO 1 Retrig On`, `LFO 2 Retrig On` | Off/On (처음 On) | 켜면 음마다 LFO가 시작 위상에서 다시 시작한다 |
| 웨이브테이블 고르기 | 없음 | - | 카테고리와 그 안의 테이블을 장치 화면에서 고른다. Max의 LOM 문서에는 장치 객체에 `oscillator_wavetable_categories`, `oscillator_1_wavetable_category`, `oscillator_1_wavetable_index`, `oscillator_1_wavetables` 속성이 있다(오실레이터 2는 숫자만 다르다). 이 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 오실레이터 이펙트 종류 | 없음 | - | None, FM, Classic, Modern을 장치 화면에서 고른다. LOM 문서에는 `oscillator_1_effect_mode`, `oscillator_2_effect_mode` 속성이 있다(0 None, 1 FM, 2 Classic, 3 Modern). `lom_describe`로 확인한다 [미검증] |
| 유니즌 모드와 겹 수 | 없음 | - | 모드(None, Classic, Shimmer, Noise, Phase Sync, Position Spread, Random Note)와 Voices를 장치 화면에서 고른다. LOM 문서에는 `unison_mode`(0~6, 앞의 순서)와 `unison_voice_count` 속성이 있다. `lom_describe`로 확인한다 [미검증] |
| 필터 라우팅 | 없음 | - | Serial은 모든 오실레이터가 필터 1을 지나 필터 2로 간다. Parallel은 두 오실레이터가 두 필터로 함께 간다. Split은 오실레이터 1이 필터 1로, 오실레이터 2가 필터 2로 간다. 장치 화면에서 고른다. LOM 문서에는 `filter_routing` 속성이 있다(0 Serial, 1 Parallel, 2 Split). `lom_describe`로 확인한다 [미검증] |
| Mono·Poly와 동시 발음 수 | 없음 | - | Poly/Mono와 Poly Voices를 장치 화면에서 고른다. LOM 문서에는 `mono_poly`(0 Mono, 1 Poly)와 `poly_voices` 속성이 있다. `lom_describe`로 확인한다 [미검증] |
| 변조 매트릭스 | 없음 | - | Amp, Env 2, Env 3, LFO 1, LFO 2가 어느 파라미터를 얼마나 움직이는지 Matrix 탭에서 정한다. LOM 문서에는 장치 객체에 `get_modulation_value`, `set_modulation_value`, `add_parameter_to_modulation_matrix` 함수가 있다. `lom_call`은 허용 목록에 있는 함수만 부르는데 이 함수들은 목록에 없다. 그래서 매트릭스는 쓸 수 없다 |
| MIDI 소스의 대상 | 없음 | - | 벨로시티, 음높이, 피치 벤드, 애프터터치, 모드 휠, 무작위 값이 움직일 대상을 MIDI 탭에서 사용자가 정한다. 음높이를 컷오프에 100 %로 이으면 컷오프가 음을 따라간다 |
| 샘플을 웨이브테이블로 쓰기 | 없음 | - | 브라우저의 WAV·AIFF 파일을 파형 그림 위에 끌어다 놓는다. Raw 스위치도 장치 화면에서 사용자가 켠다 |
| Hi-Quality 모드 | 없음 | - | 장치의 컨텍스트 메뉴에서 사용자가 켜고 끈다. 끄면 CPU를 덜 쓰고 소리가 조금 달라질 수 있다 |

## 헷갈리는 이름
- 컷오프는 `Flt 1 Freq`다. `Filter Freq`나 `Cutoff`라는 이름은 없다. `Flt 2 Freq`는 두 번째 필터의 컷오프다. 필터 2는 처음에 꺼져 있어서 `Flt 2 On`을 켜기 전에는 `Flt 2`로 시작하는 파라미터를 바꿔도 소리가 그대로다. 필터 2는 처음에 Highpass 20 Hz라서, 켜고 컷오프를 올리면 저역이 깎인다.
- `Flt 1 LP/HP`와 `Flt 1 BP/NO/MO`는 필터 종류가 아니라 회로다. 종류는 `Flt 1 Type`이다. `Flt 1 Type`이 Lowpass·Highpass면 `Flt 1 LP/HP`만 듣고, Bandpass·Notch·Morph면 `Flt 1 BP/NO/MO`만 듣는다. `Flt 1 Morph`는 종류가 Morph일 때만, `Flt 1 Drive`는 회로가 Clean이 아닐 때만 듣는다. 처음 회로는 Clean이다.
- 어택이 넷이다. 음량의 어택은 `Amp Attack`이다. "어택을 느리게"는 이것이다. `Env 2 Attack`과 `Env 3 Attack`은 변조용이라서 음량은 그대로다. `LFO 1 Attack`은 LFO가 서서히 들어오는 시간이다.
- Amp 엔벨로프와 Env 2·Env 3은 이름이 같아도 단위가 다르다. `Amp Sustain`은 dB이고 `Env 2 Sustain`은 %다. `Env 2 Initial`, `Env 2 Peak`, `Env 2 Final`에 해당하는 것은 Amp 엔벨로프에 없다.
- Env 2, Env 3, LFO 1, LFO 2의 파라미터는 매트릭스에서 대상에 이어져 있을 때만 소리를 바꾼다. 매트릭스는 파라미터 목록에 없다. 처음 실은 상태에서 무엇이 이어져 있는지는 확인하지 못했다 [미검증]. 값을 바꿨는데 소리가 그대로면 사용자에게 Matrix 탭을 확인받는다.
- 음정을 옮기는 이름이 넷이다. `Transpose`는 악기 전체다. "옥타브 내려줘"는 `Transpose`를 -12로 한다. `Osc 1 Transp`는 오실레이터 하나를 반음으로 옮긴다. `Osc 1 Detune`은 센트다. `Sub Transpose`는 서브의 옥타브이고 항목이 0, -1, -2다. raw 값은 항목의 번호라서 raw 1이 -1옥타브다. `{"item": "-1"}`처럼 쓴다.
- "디튠해서 두껍게"는 `Osc 1 Detune` 하나로는 안 된다. 오실레이터가 하나만 켜져 있으면 음이 조금 높아지거나 낮아질 뿐이다. `Osc 2 On`을 켜고 두 오실레이터를 반대쪽으로 어긋나게 하거나 유니즌을 쓴다. `Unison Amount`는 유니즌 모드가 None이면 듣지 않는다. 모드와 겹 수는 파라미터 목록에 없다.
- Amount가 셋이다. `Global Mod Amount`는 매트릭스 전체의 변조량이고 raw 0.5가 100 %다. `LFO 1 Amount`는 LFO 하나의 세기다. `Unison Amount`는 유니즌의 세기다. 음량은 `Volume`이다. `Osc 1 Gain`과 `Sub Gain`은 소리끼리의 비율이고, `Amp Sustain`은 엔벨로프의 유지 레벨이다.
- `LFO 1 Wave`는 파형을 고르고 `LFO 1 Morph`는 그 파형을 비튼다. 속도도 둘이다. `LFO 1 Sync`가 Free면 `LFO 1 Freq`만, Tempo면 `LFO 1 Synced`만 듣는다. `Time`은 LFO 하나의 속도가 아니라 엔벨로프와 LFO 전체의 속도다. Operator의 `Time`은 엔벨로프만 바꾼다.
- `Osc 1 Effect 1`과 `Osc 1 Effect 2`는 이름에 뜻이 없다. 이펙트 종류가 뜻을 정하고, 종류가 None이면 바꿔도 소리가 그대로다. 리버브나 딜레이 같은 이펙트는 이 악기에 없다. "리버브"는 Reverb 장치를 따로 싣는다. 유니즌의 Shimmer 모드는 울림 비슷한 소리를 내지만 리버브가 아니다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름).

- `LFO 1 Retrigger` → `LFO 1 Retrig On`
- `LFO 1 Shape` → `LFO 1 Wave`
- `LFO 1 Shaping` → `LFO 1 Morph`
- `LFO 1 Phase Offset` → `LFO 1 Offset`
- `LFO 1 Rate` → `LFO 1 Freq`
- `LFO 1 S. Rate` → `LFO 1 Synced`
- `LFO 1 Attack Time` → `LFO 1 Attack`
- `LFO 2 Retrigger` → `LFO 2 Retrig On`
- `LFO 2 Shape` → `LFO 2 Wave`
- `LFO 2 Shaping` → `LFO 2 Morph`
- `LFO 2 Phase Offset` → `LFO 2 Offset`
- `LFO 2 Rate` → `LFO 2 Freq`
- `LFO 2 S. Rate` → `LFO 2 Synced`
- `LFO 2 Attack Time` → `LFO 2 Attack`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. 웨이브테이블, 이펙트 종류, 유니즌 모드, 라우팅, 매트릭스는 처음 실은 상태 그대로라고 보고 썼다. `Osc 1 Pos`가 내는 음색은 실린 테이블에 달렸으니 사용자가 듣고 맞춘다.

사인 서브 베이스. 오실레이터 1을 끄고 서브만 쓴다. `Sub Tone`이 0 %라서 사인파다. 서브는 처음부터 한 옥타브 아래다.

```json
{"Osc 1 On": 0, "Sub On": 1, "Sub Gain": {"db": 0}, "Amp Sustain": {"db": 0}, "Amp Release": {"text": "100 ms"}}
```

두 오실레이터 패드. 두 오실레이터를 반대쪽으로 어긋나게 하고 어택과 릴리스를 길게 한다.

```json
{"Osc 2 On": 1, "Osc 1 Detune": {"text": "-8 ct"}, "Osc 2 Detune": {"text": "8 ct"}, "Osc 1 Pos": {"text": "40 %"}, "Osc 2 Pos": {"text": "60 %"}, "Amp Attack": {"text": "800 ms"}, "Amp Sustain": {"db": -3}, "Amp Release": {"text": "2 s"}, "Flt 1 Freq": {"text": "2 kHz"}, "Flt 1 Res": {"text": "20 %"}}
```

플럭. Amp 엔벨로프를 짧게 하고 유지 레벨을 없앤다. `Amp Sustain`의 0은 raw 최솟값(-inf dB)이다. 컷오프가 엔벨로프를 따라 열리게 하려면 사용자가 매트릭스에서 Env 2를 필터 1의 컷오프에 잇는다.

```json
{"Osc 1 Pos": {"text": "50 %"}, "Flt 1 Slope": {"item": "24"}, "Flt 1 Freq": {"text": "1.2 kHz"}, "Flt 1 Res": {"text": "25 %"}, "Amp Decay": {"text": "300 ms"}, "Amp Sustain": 0, "Amp Release": {"text": "150 ms"}}
```

거친 베이스. 한 옥타브 내리고 서브를 같은 옥타브에 더한다. 회로를 MS2로 바꾸고 드라이브로 필터를 찌그러뜨린다.

```json
{"Transpose": {"text": "-12 st"}, "Osc 1 Pos": {"text": "50 %"}, "Sub On": 1, "Sub Transpose": {"item": "0"}, "Flt 1 LP/HP": {"item": "MS2"}, "Flt 1 Slope": {"item": "24"}, "Flt 1 Freq": {"text": "500 Hz"}, "Flt 1 Res": {"text": "40 %"}, "Flt 1 Drive": {"db": 9}}
```

## 한계
- 웨이브테이블 고르기, 오실레이터 이펙트 종류, 유니즌 모드와 겹 수, 필터 라우팅, Mono·Poly, 동시 발음 수는 파라미터 목록에 없다. `set_device`로는 못 바꾼다.
- 위 기능의 속성 이름은 Max의 LOM 문서(WavetableDevice, https://docs.cycling74.com/apiref/lom/wavetabledevice/)에서 가져왔다. Live에서 확인하지 않았다. `lom_describe`에 그 이름이 나오면 `lom_get`과 `lom_set`으로 쓴다. 나오지 않으면 사용자가 장치 화면에서 고르거나, 그렇게 저장된 프리셋을 `browser_search`로 찾아 싣는다.
- 변조 매트릭스와 MIDI 탭의 연결은 파라미터가 아니고, 매트릭스의 함수는 `lom_call`의 허용 목록에 없다. 컷오프나 웨이브테이블 위치를 시간에 따라 움직여야 하면 `set_automation`으로 `Flt 1 Freq`나 `Osc 1 Pos`를 직접 움직인다. 매트릭스가 꼭 필요하면 사용자가 Matrix 탭에서 잇는다.
- `Osc 1 Effect 1`과 `Osc 1 Effect 2`가 이펙트의 어느 슬라이더인지는 범위로 짐작했다. 쓴 뒤에 사용자가 소리로 확인한다.
- 처음 실은 상태의 웨이브테이블, 이펙트 종류, 유니즌 모드, 라우팅, 매트릭스 연결은 카탈로그와 매뉴얼에 없다.
- `Volume`과 `Flt 2 Freq`는 카탈로그의 default 값(-6 dB, 20.5 kHz)이 처음 실었을 때의 값(-9 dB, 20 Hz)과 다르다. 이 둘에는 `{"default": true}`를 쓰지 않는다.
- 샘플 파일을 웨이브테이블로 쓰기, Raw 모드, Hi-Quality 모드는 사용자가 장치 화면에서 한다.
- 프리셋이 랙으로 실리면 Wavetable은 체인 안에 있다.
