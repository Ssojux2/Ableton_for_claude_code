# Sampler

## 식별
- 키: `MultiSampler`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 70개). 처음 실은 상태의 목록이다. 스위치를 켜면 늘어난다
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.10 Sampler(32.10.1~32.10.11), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
Sampler는 샘플 여러 개를 건반에 나눠 놓고 연주하는 악기다. 노트가 들어오면 키 존, 벨로시티 존, 샘플 셀렉트 존이 모두 맞는 샘플 레이어가 울린다. 보이스마다 변조 오실레이터가 하나 있다. 이 오실레이터는 직접 들리지 않고 샘플의 주파수나 진폭을 변조한다. 샘플 소리는 필터와 셰이퍼를 지난다. 둘의 순서는 장치 화면에서 바꾼다. 음량 엔벨로프가 음의 윤곽을 만들고, 전체 음량과 팬을 거쳐 나간다. 피치 엔벨로프, 필터 엔벨로프, 보조 엔벨로프, LFO 세 개가 소리를 움직인다. LOM에는 음량 엔벨로프와 필터 엔벨로프의 값, LFO 1이 음량·팬·컷오프·음정에 가는 양이 있다. 나머지 변조는 처음에 켜고 끄는 스위치만 있다. 변조 오실레이터와 피치 엔벨로프는 켜면 나머지 값도 LOM에 생긴다. 처음 실으면 샘플이 없어서 소리가 나지 않는다. 필터는 켜져 있지만 컷오프가 22 kHz라서 열려 있다. 변조 오실레이터, 피치 엔벨로프, 셰이퍼, 보조 엔벨로프, LFO는 모두 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 전체 음량 | `Volume` | -36~36 dB (처음 -12 dB) | 악기 전체의 음량. 샘플 탭의 샘플별 Volume이 아니라 전체에 걸리는 것으로 짐작한다 [미검증] |
| 벨로시티로 음량 바꾸기 | `Vol < Vel` | 0~1 (0~100 %, 처음 0.0 %) | 세게 칠수록 커지는 정도. 매뉴얼은 변조 오실레이터의 Vol < Vel만 설명한다. 이 파라미터는 전체 음량의 것으로 짐작한다 [미검증] |
| 팬 | `Pan`, `Pan < Rnd` | -1~1 (50L~50R), 0~1 (0~100 %) | 모든 샘플에 걸리는 좌우 위치와, 그 위치를 무작위로 흔드는 정도 |
| 전체 음정 옮기기 | `Transpose`, `Detune` | -48~48 st, -50~50 ct | 악기 전체를 반음 단위와 센트 단위로 옮긴다 |
| 두 겹으로 벌리기 | `Spread` | 0~100 % | 음마다 살짝 어긋난 보이스 두 개를 낸다. CPU를 두 배로 쓴다 |
| 울릴 샘플만 옮기기 | `Key Zone Shift` | -48~48 st | 키 존을 찾을 때만 노트를 옮긴다. 들리는 음높이는 그대로이고 다른 샘플이 울린다 |
| 샘플 셀렉터 | `Sample Selector` | 0~127 | 이 값과 샘플 셀렉트 존이 겹치는 샘플 레이어만 울린다. 이미 울리는 음은 바뀌지 않는다 |
| 거꾸로 재생 | `Reverse` | Off/On | 멀티샘플 전체를 끝 지점에서 시작 지점 쪽으로 재생한다 |
| 지점을 0 교차점에 맞추기 | `Snap` | Off/On | 시작·끝 지점을 파형이 0을 지나는 곳에 붙여 딸깍 소리를 줄인다 |
| 글라이드 | `Glide Mode`, `Glide Time` | Off, Portamento, Glide / 0~1 (0.10 ms~10 s, raw 0.5가 31.6 ms, 처음 50 ms) | 음과 음 사이를 미끄러지게 잇는다. Glide는 모노로, Portamento는 폴리로 움직인다 |
| 모든 엔벨로프의 속도 | `Time`, `Time < Key` | -100~100 % | `Time`은 모든 엔벨로프의 길이를 같은 비율로 늘리거나 줄인다. `Time < Key`는 음높이에 따라 그 길이를 바꾼다 |
| 음량 엔벨로프 시간 | `Ve Attack`, `Ve Decay`, `Ve Release` | Attack 0~1 (0 ms~20 s, raw 0.5가 44.7 ms), Decay·Release 0~1 (1 ms~60 s, raw 0.5가 245 ms). 처음 0 ms, 600 ms, 50 ms | 음량의 어택, 디케이, 릴리스 |
| 음량 엔벨로프 레벨 | `Ve Init`, `Ve Peak`, `Ve Sustain` | 0~1 (-inf dB~0 dB, raw 0.5가 -20 dB). 처음 -inf dB, 0 dB, 0 dB | 시작 레벨, 어택 끝의 레벨, 유지 레벨 |
| 음량 엔벨로프 곡선 | `Ve A Slope`, `Ve D Slope`, `Ve R Slope` | -1~1 (-100~100 %) | 구간의 휘어짐. 0은 직선이다. 양수는 처음에 빠르고, 음수는 끝에서 빠르다 |
| 음량 엔벨로프 반복 방식 | `Ve Mode` | None, Loop, Beat, Sync, Trigger | Loop는 디케이가 끝나면 다시 시작한다. Beat와 Sync는 박자 간격으로 다시 시작하고, Sync는 곡의 박자에 맞춘다. Trigger는 Note Off를 무시한다 |
| Loop 모드의 되돌아가는 시간 | `Ve Loop` | 0~1 (0.20 ms~20 s, 처음 100 ms) | 누르고 있는 동안 유지 레벨에서 시작 레벨로 돌아가는 시간 |
| Beat·Sync 모드의 반복 간격 | `Ve Retrig` | 0~14 (1/48~4, 처음 1/16) | 엔벨로프가 다시 시작하는 박자 간격 |
| 벨로시티로 엔벨로프 속도 바꾸기 | `Ve R < Vel` | -100~100 % | 벨로시티가 엔벨로프 구간의 속도를 바꾸는 정도. Beat·Sync의 반복 간격은 바뀌지 않는다 |
| 페이드와 트리거 방식 | `Fade In`, `Fade Out`, `Trigger Mode` | 0~1 (0 ms~2 s, raw 0.5가 250 ms, 처음 0.10 ms) / Trigger, Gate | 매뉴얼의 Sampler 절에 없다. 이름으로 보면 음의 앞뒤 페이드 시간과, 노트를 떼도 끝까지 울릴지(Trigger) 떼면 멈출지(Gate)다. 어느 조건에서 듣는지 모른다 [미검증] |
| 필터 켜기 | `F On` | Off/On (처음 On) | 필터를 켜고 끈다. 매뉴얼에 이 스위치의 설명은 없다. 이름과 순서로 짐작했다 [미검증] |
| 필터 종류 | `Filter Type` | Lowpass, Highpass, Bandpass, Notch, Morph | 필터의 모양 |
| 필터 회로 | `Filter Circuit - LP/HP`, `Filter Circuit - BP/NO/Morph` | Clean, OSR, MS2, SMP, PRD / Clean, OSR | 필터의 성격. 종류가 Lowpass·Highpass면 앞의 파라미터를, 나머지면 뒤의 파라미터를 쓴다 |
| 필터 기울기 | `Filter Slope` | 12 dB, 24 dB (처음 24 dB) | 깎이는 가파르기 |
| 필터 컷오프 | `Filter Freq` | 0~1 (30 Hz~22 kHz, raw 0.5가 812 Hz, 처음 22 kHz) | 필터가 걸리는 주파수 |
| 필터 레조넌스 | `Filter Res` | 0~1.25 (0~125 %, 처음 9.1 %) | 컷오프 부근을 키운다 |
| 필터 모양을 연속으로 바꾸기 | `Filter Morph` | 0~1 (raw 0.25마다 lp/bp, bp/hp, hp/no, no/lp 구간이고 구간 안에서 0~100) | 종류가 Morph일 때 lowpass → bandpass → highpass → notch → lowpass로 움직인다. raw 숫자로 쓴다 |
| 필터 드라이브 | `Filter Drive` | 0~24 dB | 필터 앞에서 신호를 키워 찌그러뜨린다. Lowpass·Highpass·Bandpass이고 회로가 Clean이 아닐 때만 듣는다 |
| 음높이·벨로시티로 컷오프 바꾸기 | `Filt < Key`, `Filt < Vel` | 0~1 (0~100 %). 처음 100 %와 0 % | 높은 음일수록, 세게 칠수록 컷오프가 올라가는 정도. 매뉴얼에 설명이 없다 [미검증] |
| 필터 엔벨로프 켜기 | `Fe On` | Off/On (처음 On) | 필터 엔벨로프를 켜고 끈다 |
| 필터 엔벨로프의 깊이 | `Fe < Env` | -72~72 (처음 0) | 필터 엔벨로프가 컷오프를 움직이는 양. 0이면 엔벨로프가 들리지 않는다. 단위는 반음으로 짐작한다 [미검증] |
| 필터 엔벨로프 시간 | `Fe Attack`, `Fe Decay`, `Fe Release` | 음량 엔벨로프와 같다 | 필터 엔벨로프의 어택, 디케이, 릴리스 |
| 필터 엔벨로프 레벨 | `Fe Init`, `Fe Peak`, `Fe Sustain`, `Fe End` | 0~1 (0~100 %). 처음 0 %, 100 %, 0 %, 0 % | 시작, 어택 끝, 유지, 릴리스가 끝난 뒤의 값 |
| 필터 엔벨로프 곡선 | `Fe A Slope`, `Fe D Slope`, `Fe R Slope` | -1~1 (-100~100 %) | 음량 엔벨로프의 곡선과 같은 뜻 |
| 필터 엔벨로프 반복 | `Fe Mode`, `Fe Loop`, `Fe Retrig`, `Fe R < Vel` | 음량 엔벨로프와 같다 | `Ve Mode`, `Ve Loop`, `Ve Retrig`, `Ve R < Vel`과 같은 뜻 |
| 셰이퍼 켜기 | `Shaper On` | Off/On (처음 Off) | 필터 옆의 웨이브셰이퍼를 켠다. 켜면 `Shaper Type`, `Shaper Amt`, `Shaper Pre-Filter` 3개가 생긴다. 범위는 켠 뒤 `get_device`로 읽는다 |
| 변조 오실레이터 켜기 | `Osc On` | Off/On (처음 Off) | 샘플을 FM이나 AM으로 변조하는 오실레이터를 켠다. 켜면 방식, 파형, 세기 등 23개가 생긴다. 아래 "변조 오실레이터의 상세"를 본다 |
| 피치 엔벨로프 켜기 | `Pe On` | Off/On (처음 Off) | 피치 엔벨로프를 켠다. 켜면 깊이와 레벨, 시간 등 15개가 생긴다. 아래 "피치 엔벨로프의 값"을 본다 |
| 보조 엔벨로프 켜기 | `Ae On` | Off/On (처음 Off) | Modulation 탭의 보조 엔벨로프를 켠다. 매뉴얼에 이 스위치의 이름은 없다. Aux Envelope의 줄임으로 짐작했다 [미검증]. 켜면 `Ae Attack`, `Ae Init`, `Ae A Slope`, `Ae Decay`, `Ae Peak`, `Ae D Slope`, `Ae Sustain`, `Ae Release`, `Ae End`, `Ae R Slope`, `Ae Mode`, `Ae Loop`, `Ae Retrig`, `Ae R < Vel` 14개가 생긴다 |
| LFO 켜기 | `L 1 On`, `L 2 On`, `L 3 On` | Off/On (처음 Off) | LFO 1, 2, 3을 켠다. 켜면 그 LFO의 값이 생긴다. LFO 1은 `L 1 Wave`, `L 1 Sync`, `L 1 Rate`, `L 1 Sync Rate`, `L 1 R < Key`, `L 1 Attack`, `L 1 Retrig`, `L 1 Offset` 8개다. LFO 2와 3은 같은 이름에 `St Mode`, `Phase`, `Spin`, `Width`가 더해져 12개씩이다(`L 2 Wave`, `L 3 Spin` 꼴). 범위는 켠 뒤 `get_device`로 읽는다 |
| LFO 1이 흔드는 양 | `Vol < LFO`, `Pan < LFO`, `Filt < LFO`, `Pitch < LFO` | 0~1 (0~100 %), 0~1 (0~100 %), 0~24, 0~1 (0~100 %, raw 0.5가 25 %, 0.75가 56.2 %) | LFO 1이 전체 음량, 팬, 컷오프, 음정을 흔드는 깊이. `L 1 On`이 On이어야 듣는다 |
| 샘플 넣기와 존 나누기 | 없음 | - | 샘플을 넣고 키 존, 벨로시티 존, 샘플 셀렉트 존, Round Robin을 정하는 일은 사용자가 Zone 탭에서 한다. 이 프로젝트에 Sampler용 샘플 도구는 없다 |
| 샘플 시작·끝·루프 지점 | 없음 | - | Sample Start, Sample End, Sustain Mode, Loop Start, Loop End, Release Mode, Crossfade는 Sample 탭에서 샘플마다 정한다. 장치 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 샘플별 값 | 없음 | - | RootKey와 샘플별 Detune, Volume, Pan은 Sample 탭에서 사용자가 정한다 |
| 보간 품질과 RAM 모드 | 없음 | - | Interpol과 RAM은 Sample 탭에서 사용자가 고른다 |
| 변조 오실레이터의 상세 | 없음 | - | 처음에는 없고 `Osc On`을 켜면 생긴다: `O Mode`, `O Type`, `O Volume`, `O Vol < Vel`, `O Fix On`, `O Coarse`, `O Fine`, `O Fix Freq`, `O Fix Freq Mul`, `Oe Attack`, `Oe Init`, `Oe A Slope`, `Oe Decay`, `Oe Peak`, `Oe D Slope`, `Oe Sustain`, `Oe Release`, `Oe End`, `Oe R Slope`, `Oe Mode`, `Oe Loop`, `Oe Retrig`, `Oe R < Vel`. `O`로 시작하면 오실레이터, `Oe`로 시작하면 그 엔벨로프다. 범위는 카탈로그에 없다. 켠 뒤 `get_device`로 읽는다. 쓰는 것은 확인하지 못했다 [미검증] |
| 피치 엔벨로프의 값 | 없음 | - | 처음에는 없고 `Pe On`을 켜면 생긴다: `Pe < Env`, `Pe Attack`, `Pe Init`, `Pe A Slope`, `Pe Decay`, `Pe Peak`, `Pe D Slope`, `Pe Sustain`, `Pe Release`, `Pe End`, `Pe R Slope`, `Pe Mode`, `Pe Loop`, `Pe Retrig`, `Pe R < Vel`. `Pe < Env`가 깊이로 보인다. 범위는 켠 뒤 `get_device`로 읽는다. 쓰는 것은 확인하지 못했다 [미검증] |
| 셰이퍼의 곡선·양·순서 | 없음 | - | Type(Soft, Hard, Sine, 4bit), Amount, 필터와의 순서다. 처음 실은 상태에는 없다. 스위치를 켜면 생기는지는 확인하지 못했다 [미검증]. 켠 뒤 `get_device`에 이름이 있으면 쓴다. 없으면 Filter/Global 탭에서 사용자가 정한다 |
| 보조 엔벨로프의 값과 대상 | 없음 | - | 엔벨로프의 값, 대상 A·B와 그 양이다. 처음 실은 상태에는 없다. 스위치를 켜면 생기는지는 확인하지 못했다 [미검증]. 켠 뒤 `get_device`에 이름이 있으면 쓴다. 없으면 Modulation 탭에서 사용자가 고른다 |
| LFO의 파형·속도·대상 | 없음 | - | Type, Hz나 박자 단위의 속도, Attack, Retrig, Offset, Key, 스테레오 방식, LFO 2·3의 대상 A·B다. 처음 실은 상태에는 없다. 스위치를 켜면 생기는지는 확인하지 못했다 [미검증]. 켠 뒤 `get_device`에 이름이 있으면 쓴다. 없으면 Modulation 탭에서 사용자가 고른다 |
| MIDI 컨트롤러의 대상 | 없음 | - | 벨로시티, 애프터터치, 모드 휠, 피치 벤드 같은 소스의 대상과 피치 벤드 폭은 MIDI 탭에서 사용자가 정한다 |
| 동시 발음 수 | 없음 | - | Voices와 그 옆의 Retrigger는 Filter/Global 탭에서 고른다. 장치 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 다른 형식의 멀티샘플 가져오기 | 없음 | - | 사용자가 브라우저에서 파일을 세트로 끌어다 놓는다. 가져온 프리셋은 User Library의 Sampler/Imports에 생긴다 |

## 헷갈리는 이름
- 엔벨로프 이름의 앞 글자가 Operator와 다르다. Sampler에서 음량 엔벨로프는 `Ve`, 필터 엔벨로프는 `Fe`다. Operator에서는 `Ae`~`De`가 음량, `Fe`가 필터, `Pe`가 피치, `Le`가 LFO다. "어택을 느리게"는 Sampler에서 `Ve Attack`이다. `Ae Attack`이라는 이름은 Sampler에 없다.
- `Ae On`은 음량 엔벨로프가 아니다. 보조 엔벨로프의 스위치로 짐작한다 [미검증]. `Pe On`은 Operator처럼 피치 엔벨로프의 스위치다. 깊이는 Operator의 `Pe Amount`가 아니라 `Pe < Env`다. `Pe Init`, `Pe Decay` 같은 값은 `Pe On`을 켠 뒤에만 있다.
- 컷오프는 Operator와 같은 `Filter Freq`다. 필터 스위치의 이름은 다르다. Operator는 `Filter On`, Sampler는 `F On`이다. `F On`이 Off면 `Filter Freq`와 `Filter Res`를 바꿔도 소리가 변하지 않는다. 빈 Sampler는 On이지만 프리셋은 꺼져 있을 수 있다. 컷오프를 쓸 때 `F On`을 함께 1로 쓴다.
- 필터 엔벨로프의 깊이는 `Fe < Env`다. Operator의 `Fe Amount`와 같은 일을 한다. 처음 0이라서 `Fe Decay`나 `Fe Sustain`을 바꿔도 소리가 변하지 않는다. `Fe On`이 Off여도 마찬가지다.
- `Filt < Key`, `Filt < Vel`, `Filt < LFO`는 Operator와 이름이 같고 범위가 다르다. Sampler의 `Filt < Key`와 `Filt < Vel`은 raw 0~1이다(Operator는 -200~200 %와 -100~100 %). `Filt < LFO`는 Operator에서 Off/On 스위치이고 Sampler에서 0~24의 양이다. Operator에서 쓴 숫자를 그대로 가져오지 않는다.
- `Vol < LFO`, `Pan < LFO`, `Filt < LFO`, `Pitch < LFO`는 모두 LFO 1의 양이다. `L 1 On`이 Off(처음 상태)면 올려도 소리가 변하지 않는다. `L 2 On`과 `L 3 On`은 켜도 대상이 장치 화면에서 골라져 있어야 들린다. `Osc On`, `Pe On`, `Shaper On`, `Ae On`을 켰을 때 무엇이 바뀌는지는 프리셋에 저장된 값에 달렸다.
- 음정에 닿는 파라미터가 셋이다. `Transpose`는 반음, `Detune`은 센트로 악기 전체를 옮긴다. "옥타브 내려줘"는 `Transpose` -12다. `Key Zone Shift`는 음높이를 그대로 두고 울리는 샘플만 바꾼다. LOM의 `Detune`, `Volume`, `Pan`은 전체에 걸리는 값으로 짐작한다 [미검증]. Sample 탭에 있는 샘플별 Detune, Volume, Pan은 LOM에 없다.
- "디튠해서 두껍게"는 `Detune`이 아니라 `Spread`다. Sampler의 `Spread`는 Operator처럼 음마다 어긋난 보이스 두 개를 낸다. Drift의 `Spread`처럼 보이스 모드에 매이지 않는다. 리버브와 딜레이는 Sampler 안에 없다. 이펙트 장치를 따로 싣는다.
- `Time`은 모든 엔벨로프의 속도다. `Glide Time`은 글라이드 시간이고 `Ve Loop`는 Loop 모드에서 되돌아가는 시간이다. 서로 상관없다. `Ve Retrig`는 Beat·Sync 모드의 반복 간격이다. Voices 옆의 Retrigger와 LFO의 Retrig는 LOM에 없다.
- `Sample Selector`는 샘플을 이름으로 고르는 파라미터가 아니다. 샘플 셀렉트 존이 나뉘어 있는 프리셋에서만 소리가 바뀐다. `Trigger Mode`의 Trigger와 `Ve Mode`의 Trigger 항목도 다른 것이다. 앞의 것은 매뉴얼에 없고, 뒤의 것은 엔벨로프가 Note Off를 무시하게 한다.

- 스위치를 켜서 파라미터가 생기면 그 뒤에 있는 파라미터의 인덱스가 밀린다. 예를 들어 `Spread`는 처음에 5이고 `Osc On`을 켜면 28이다. Sampler에서는 인덱스가 아니라 이름을 키로 쓴다. 생긴 파라미터는 스위치를 다시 꺼도 남는다. 처음 70개에서 `Osc On`이 23개, `Pe On`이 15개, `Shaper On`이 3개, `L 1 On`이 8개, `L 2 On`과 `L 3 On`이 12개씩, `Ae On`이 14개를 더해 모두 켜면 157개다. `F On`과 `Fe On`은 처음부터 On이라 더 생기는 것이 없다(Live 12.4.17에서 스위치를 이름으로 하나씩 켜서 확인했다).

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. Sampler는 샘플이 있어야 소리가 난다. 그래서 레시피는 샘플이 든 프리셋 위에 쓴다고 보고, 프리셋에서 꺼져 있을 수 있는 스위치를 함께 쓴다.

느린 패드. 어택과 릴리스를 길게 하고 Spread로 벌린다. 고역은 로우패스로 조금 덮는다.

```json
{"Ve Attack": {"text": "800 ms"}, "Ve Sustain": {"db": 0}, "Ve Release": {"text": "2 s"}, "Spread": 40, "F On": 1, "Filter Type": {"item": "Lowpass"}, "Filter Freq": {"text": "3 kHz"}}
```

플럭. 컷오프를 낮추고 필터 엔벨로프로 짧게 연다. 음량도 유지 없이 빨리 줄인다.

```json
{"F On": 1, "Filter Type": {"item": "Lowpass"}, "Filter Slope": {"item": "24 dB"}, "Filter Freq": {"text": "400 Hz"}, "Filter Res": {"text": "30 %"}, "Fe On": 1, "Fe < Env": 36, "Fe Decay": {"text": "250 ms"}, "Fe Sustain": {"text": "0 %"}, "Ve Decay": {"text": "400 ms"}, "Ve Sustain": {"text": "-inf dB"}, "Ve Release": {"text": "150 ms"}}
```

글라이드 베이스. 한 옥타브 내리고 모노 글라이드를 켠다. MS2 회로와 드라이브로 거칠게 만든다. 드라이브만큼 커지므로 음량을 내린다.

```json
{"Transpose": -12, "Glide Mode": {"item": "Glide"}, "Glide Time": {"text": "80 ms"}, "F On": 1, "Filter Type": {"item": "Lowpass"}, "Filter Circuit - LP/HP": {"item": "MS2"}, "Filter Freq": {"text": "800 Hz"}, "Filter Drive": {"db": 9}, "Volume": {"db": -15}}
```

컷오프가 흔들리는 소리. LFO 1을 켜고 컷오프에 보낸다. LFO의 속도와 파형은 LOM에 없어서 프리셋에 저장된 대로 돈다.

```json
{"L 1 On": 1, "F On": 1, "Filter Type": {"item": "Lowpass"}, "Filter Freq": {"text": "1 kHz"}, "Filter Res": {"text": "40 %"}, "Filt < LFO": 12}
```

## 한계
- 이 프로젝트에는 Sampler에 샘플을 넣는 도구가 없다. `simpler_set_sample`은 Simpler 전용이다. `insert_device`로 실은 빈 Sampler는 소리가 나지 않는다. 그래서 샘플이 든 프리셋을 `browser_search`와 `load_browser_item`으로 싣거나, 사용자가 샘플을 넣은 뒤에 파라미터를 만진다. 샘플 하나만 쓸 일이면 Simpler를 쓴다.
- 존 나누기, 샘플의 시작·끝·루프 지점, MIDI 탭, Voices는 LOM 파라미터가 아니다.
- 장치 객체에 이 기능들의 속성이 있는지는 Live에서 확인하지 않았다. `lom_describe`에 속성이 나오면 `lom_set`으로 쓸 수 있다.
- 스위치를 켜야 생기는 파라미터는 스위치와 같은 `set_device`에 넣지 않는다. 도구는 이름을 모두 찾은 뒤에 쓰기 때문에, 아직 없는 이름이 있으면 전체가 거부된다. 먼저 스위치를 켜고, `get_device`로 이름과 범위를 읽고, 그다음 `set_device`로 쓴다.
- `Fade In`, `Fade Out`, `Trigger Mode`, `F On`, `Filt < Key`, `Filt < Vel`, 전체 음량의 `Vol < Vel`은 매뉴얼의 Sampler 절에 설명이 없다. 쓴 뒤에 `get_device`로 값을 다시 읽고 소리는 사용자가 확인한다.
- 프리셋이 랙으로 실리면 Sampler는 체인 안에 있다. 다른 형식에서 가져온 멀티샘플은 Sampler 여러 개가 든 랙이 되기도 한다.
