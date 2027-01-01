# Analog

## 식별
- 키: `UltraAnalog`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 172개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.1 Analog(32.1.1~32.1.9), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
오실레이터 두 개와 노이즈가 소리를 만든다. 셋은 저마다 Balance로 필터 1과 필터 2에 나뉘어 들어간다. 필터 1은 앰프 1로, 필터 2는 앰프 2로 이어진다. `F1 To F2`는 필터 1의 출력을 필터 2로도 보낸다. 그래서 두 필터를 나란히 쓸 수도 있고 한 줄로 이을 수도 있다. 필터와 앰프에는 엔벨로프가 하나씩 있고(FEG1, FEG2, AEG1, AEG2), 오실레이터에는 피치 엔벨로프가 하나씩 있다. LFO 1은 오실레이터 1, 필터 1, 앰프 1을 움직이고 LFO 2는 2번 쪽을 움직인다. 비브라토는 따로 있는 LFO이고 두 오실레이터의 음정을 함께 흔든다. 이펙트는 없다. 처음 실으면 두 오실레이터가 Saw로 켜져 있고 둘 다 필터 1(Low-pass 24dB/oct, 컷오프 22.0k)로만 간다. 필터 2, 앰프 2, 노이즈, LFO 두 개, 비브라토, 유니즌, 글라이드는 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~6.0 dB, 처음 0.0 dB) | 악기 전체의 출력. 두 앰프의 합을 키우거나 줄인다 |
| 동시 발음 수 | `Voices` | Mono, 2, 4, 8, 12, 16, 20, 24, 28, 32 (처음 8) | 한 번에 울리는 음의 수. `item`으로 쓴다. raw 숫자는 항목 번호라서 8이 28이다 |
| 보이스가 모자랄 때 남길 음 | `Key Priority` | High, Low, Last (처음 Last) | High는 높은 음을 남기고 낮은 음부터 끊는다. Low는 반대다. Last는 나중에 친 음을 남긴다 |
| 전체 음정 옮기기 | `Octave`, `Semitone`, `Detune` | -3~3 옥타브, -12~12 st, 0~1 (-0.50~0.50, raw 0.5가 0.00) | 악기 전체를 옥타브, 반음, 센트 단위로 옮긴다. `Detune`의 끝은 위아래 50센트다 |
| 피치 벤드 폭 | `PB Range`, `Note PB Range` | 0~1 (0~12 반음, 처음 2.00), 0~48 st (처음 48 st) | `PB Range`는 피치 벤드 휠의 폭, `Note PB Range`는 MPE의 음별 피치 벤드 폭 |
| 건반 조율 | `Key Stretch`, `Key Error` | 0~1 (-100~100 %, raw 0.5가 0 %), 0~1 (0~100 %) | `Key Stretch`를 올리면 높은 음은 더 높게, 낮은 음은 더 낮게 조율된다. `Key Error`는 음마다 음정이 무작위로 어긋나는 정도 |
| 유니즌 | `Unison On/Off`, `Unison Voices`, `Unison Detune`, `Unison Delay` | Off/On, 2·4, 0~1 (0~100), 0~1 (0~100 ms, raw 0.5가 14 ms) | 한 음에 보이스를 2개나 4개 겹친다. Detune은 겹친 보이스끼리 음정이 어긋나는 정도, Delay는 겹친 보이스가 늦게 나오는 시간 |
| 비브라토 | `Vib On/Off`, `Vib Amount`, `Vib Speed` | Off/On, 0~1 (0~100 %), 0~1 (0.2~10 Hz, 처음 5.1 Hz) | 두 오실레이터의 음정을 함께 흔드는 전용 LFO. Amount가 깊이, Speed가 속도 |
| 비브라토 세부 | `Vib Delay`, `Vib Fade-In`, `Vib Error`, `Vib < ModWh` | Delay·Fade-In 0~1 (0 ms~5.00 s, raw 0.5가 509 ms), Error·ModWh 0~1 (0~100 %) | Delay는 음이 시작한 뒤 비브라토가 나올 때까지의 시간. Fade-In은 깊이가 다 찰 때까지의 시간(매뉴얼의 Attack). Error는 보이스마다 비브라토가 무작위로 달라지는 정도. `Vib < ModWh`는 모드 휠이 깊이를 키우는 정도 |
| 글라이드 | `Glide On/Off`, `Glide Time`, `Glide Mode`, `Glide Legato` | Off/On, 0~1 (0~100 %), Prop·Const, Off/On | 음과 음 사이를 미끄러지게 잇는다. Prop는 음정 간격이 넓을수록 오래 걸리고 Const는 늘 같은 시간이 걸린다. Legato를 켜면 앞 음을 떼기 전에 친 음에서만 미끄러진다 |
| MPE 압력·슬라이드의 대상 | `Press Dest A`, `Press Dest B`, `Slide Dest A`, `Slide Dest B` | 47개 항목(처음 No Destination) | 압력과 슬라이드가 움직일 대상을 두 개씩 고른다. 항목은 Vibrato Amount, Unison Detune, Noise Level, Osc 1 Pitch, Osc 1 Pulse Width, Filter 1 Cutoff, Filter 1 Q, Amp 1 Volume, Amp 1 Pan, LFO 1 Rate 등이고 2번 쪽에도 같은 항목이 있다 |
| MPE 압력·슬라이드의 양 | `Press Amt A`, `Press Amt B`, `Slide Amt A`, `Slide Amt B` | -1~1 (-100~100 %, 처음 50 %) | 위에서 고른 대상을 움직이는 양 |
| 노이즈 | `Noise On/Off`, `Noise Level`, `Noise Color`, `Noise Balance` | Off/On, 0~1 (-40 dB~9.5 dB, 처음 0.0 dB), 0~1 (20 Hz~22.0 kHz, 처음 682 Hz), 0~1 (오실레이터의 Balance와 같다) | 흰 노이즈. Color는 노이즈에 딸린 로우패스의 주파수라서 올리면 밝아진다. Balance는 두 필터에 나누는 비율 |
| 오실레이터 켜기 | `OSC1 On/Off`, `OSC2 On/Off` | Off/On (처음 둘 다 On) | 오실레이터를 켜고 끈다 |
| 오실레이터 레벨 | `OSC1 Level`, `OSC2 Level` | 0~1 (-40 dB~9.5 dB, raw 0.5가 -15 dB, 처음 0.0 dB) | 필터로 들어가기 전의 오실레이터 레벨 |
| 오실레이터를 어느 필터로 보낼지 | `OSC1 Balance`, `OSC2 Balance` | 0~1 (raw 0은 F2만, 0.5는 50/50, 1은 F1만. 처음 1) | 오실레이터의 소리를 필터 1과 필터 2에 나누는 비율. 좌우 팬이 아니다. raw 숫자로 쓴다 |
| 오실레이터 파형 | `OSC1 Shape`, `OSC2 Shape` | Sine, Saw, Rect, Noise (처음 Saw) | 사인, 톱니, 사각, 흰 노이즈 |
| 펄스 폭 | `OSC1 PW`, `OSC2 PW` | 0~1 (0~100 %, 처음 50 %) | Shape가 Rect일 때만 듣는다. 낮추면 폭이 좁아져 소리가 가늘어진다. 매뉴얼은 100 %가 정사각파라고 한다 |
| LFO로 펄스 폭 흔들기 | `O1 PW < LFO`, `O2 PW < LFO` | -1~1 | LFO가 펄스 폭을 움직이는 양. 같은 번호의 LFO가 켜져 있어야 듣는다 |
| 오실레이터 음정 | `OSC1 Octave`, `OSC2 Octave`, `OSC1 Semi`, `OSC2 Semi`, `OSC1 Detune`, `OSC2 Detune` | -3~3 옥타브, -12~12 st, 0~1 (-3.00~3.00 반음, raw 0.5가 0.00, 0.75가 0.75) | 오실레이터 하나를 옥타브, 반음, 센트 단위로 옮긴다. Detune은 가운데 부근이 촘촘하다 |
| LFO로 음정 흔들기 | `OSC1 < LFO`, `OSC2 < LFO` | -1~1 | LFO가 오실레이터의 음정을 움직이는 양. 같은 번호의 LFO가 켜져 있어야 듣는다 |
| 음높이를 따르는 정도 | `O1 Keytrack`, `O2 Keytrack` | 0~1 (0~200 %, 처음 100 %) | 100 %면 건반대로 울린다. 0 %면 어느 건반이든 같은 음정이다. C3는 값과 상관없이 같다 |
| 피치 엔벨로프 | `PEG1 Amount`, `PEG2 Amount`, `PEG1 Time`, `PEG2 Time` | -1~1 (-100~100 %, 처음 0 %), 0~1 (0~100 %) | Amount는 음이 시작할 때 음정이 어긋난 정도(매뉴얼의 Initial), Time은 제 음정으로 돌아오는 시간. 양수면 위에서 내려오는 것으로 짐작한다 [미검증] |
| 서브 오실레이터와 싱크 | `OSC1 Mode`, `OSC2 Mode`, `O1 Sub/Sync`, `O2 Sub/Sync` | Sub·Sync, 0~1 (0~100 %, 처음 0 %) | Mode가 Sub면 `O1 Sub/Sync`는 한 옥타브 아래 서브 오실레이터의 레벨이다. Sync면 하드 싱크의 비율이고, 올릴수록 배음이 바뀐다. Shape가 Noise면 서브가 나지 않는다 |
| 필터 켜기 | `F1 On/Off`, `F2 On/Off` | Off/On (처음 F1 On, F2 Off) | 필터를 켜고 끈다 |
| 필터 종류 | `F1 Type`, `F2 Type` | Low-pass 12dB/oct, Low-pass 24dB/oct, Band-pass 6dB/oct, Band-pass 12dB/oct, Notch 2-pole, Notch 4-pole, High-pass 12dB/oct, High-pass 24dB/oct, Formant 6dB/oct, Formant 12dB/oct | 필터의 모양. 처음에 F1은 Low-pass 24dB/oct, F2는 Low-pass 12dB/oct |
| 필터 컷오프 | `F1 Freq`, `F2 Freq` | 0~1 (30~22.0k Hz, raw 0.5가 834, 0.75가 4.3k, 처음 22.0k) | 필터가 걸리는 주파수. 표시에 Hz 글자가 없어서 `{"text": "400"}`이나 `{"text": "2k"}`로 쓴다 |
| 필터 레조넌스 | `F1 Resonance`, `F2 Resonance` | 0~1 (0~100 %) | 컷오프 부근을 키운다. 종류가 Formant면 모음이 바뀐다 |
| 필터 드라이브 | `F1 Drive`, `F2 Drive` | Off, Sym1, Sym2, Sym3, Asym1, Asym2, Asym3 (처음 Sym1) | 필터 출력을 찌그러뜨린다. Sym은 위아래가 같은 모양, Asym은 다른 모양이다. 숫자가 클수록 세다 |
| 필터 1의 출력을 필터 2로 보내기 | `F1 To F2` | 0~1 (0~100 %, 처음 100 %) | 필터 1의 출력 중 필터 2로 가는 양. 두 필터를 한 줄로 이을 때 쓴다. 처음 100 %지만 필터 2와 앰프 2가 꺼져 있다 |
| 필터 2의 컷오프가 필터 1을 따라가기 | `F2 Slave` | Off/On | 매뉴얼의 Follow. 켜면 `F2 Freq`는 필터 1의 컷오프와 벌어진 간격이 된다. 필터 1의 컷오프에 걸린 변조도 필터 2에 함께 걸린다 |
| 컷오프 변조 | `F1 Freq < Key`, `F2 Freq < Key`, `F1 Freq < LFO`, `F2 Freq < LFO`, `F1 Freq < Env`, `F2 Freq < Env` | -1~1 (Key·LFO는 표시 -4~4, Env는 표시 -16~16. raw 0.5가 1.00. Env는 처음 4.00) | 음높이, LFO, 필터 엔벨로프가 컷오프를 움직이는 양. 양수면 올리고 음수면 내린다 |
| 레조넌스 변조 | `F1 Reso < Key`, `F2 Reso < Key`, `F1 Res < LFO`, `F2 Res < LFO`, `F1 Res < Env`, `F2 Res < Env` | -1~1 (표시 -4~4, raw 0.5가 1.00) | 음높이, LFO, 필터 엔벨로프가 레조넌스를 움직이는 양 |
| 필터 엔벨로프 시간 | `FEG1 Attack`, `FEG2 Attack`, `FEG1 Decay`, `FEG2 Decay`, `FEG1 Rel`, `FEG2 Rel` | 0~1 (5 ms~15.0 s, raw 0.5가 283 ms. 처음 5 ms, 626 ms, 250 ms) | 컷오프와 레조넌스를 움직이는 엔벨로프의 어택, 디케이, 릴리스. 음량의 어택이 아니다 |
| 앰프 엔벨로프 시간 | `AEG1 Attack`, `AEG2 Attack`, `AEG1 Decay`, `AEG2 Decay`, `AEG1 Rel`, `AEG2 Rel` | 0~1 (5 ms~15.0 s, raw 0.5가 283 ms. 처음 5 ms, 626 ms, 500 ms) | 음량의 어택, 디케이, 릴리스 |
| 엔벨로프 유지 레벨 | `FEG1 Sustain`, `FEG2 Sustain`, `AEG1 Sustain`, `AEG2 Sustain` | 0~1 (처음 0.50) | 디케이가 끝난 뒤 건반을 누르는 동안 머무는 레벨. 0이면 유지 구간이 없고 1이면 디케이 구간이 없다 |
| 유지 레벨이 줄어드는 시간 | `FEG1 S Time`, `FEG2 S Time`, `AEG1 S Time`, `AEG2 S Time` | 0~1 (100 ms~inf s, raw 0.5가 10.4 s, 처음 inf s) | 건반을 누르고 있어도 유지 레벨이 내려가게 한다. 값이 작을수록 빨리 내려간다 |
| 벨로시티로 엔벨로프 세기 바꾸기 | `FEG1 < Vel`, `FEG2 < Vel`, `AEG1 < Vel`, `AEG2 < Vel` | 0~1 (표시 0~8, raw 0.5가 4.00. FEG는 처음 0.00, AEG는 처음 4.00) | 세게 칠수록 엔벨로프 전체가 커진다. AEG 쪽이 벨로시티에 따른 음량이다 |
| 벨로시티로 어택 시간 바꾸기 | `FEG1 A < Vel`, `FEG2 A < Vel`, `AEG1 A < Vel`, `AEG2 A < Vel` | 0~1 (표시 0~8) | 올리면 세게 칠수록 어택이 짧아진다 |
| 엔벨로프 곡선 | `FEG1 Exp`, `FEG2 Exp`, `AEG1 Exp`, `AEG2 Exp` | Off/On (처음 On) | 매뉴얼의 Slope. 구간의 모양을 직선과 지수 곡선 가운데서 고른다. On이 지수 곡선이라고 이름으로 짐작한다 [미검증] |
| 엔벨로프 레가토와 Free | `FEG1 Legato`, `FEG2 Legato`, `AEG1 Legato`, `AEG2 Legato`, `FEG1 Free`, `FEG2 Free`, `AEG1 Free`, `AEG2 Free` | Off/On | Legato를 켜면 겹쳐 친 음이 앞 음의 엔벨로프를 이어 쓴다. Free를 켜면 유지 구간을 건너뛰고 디케이에서 바로 릴리스로 간다. 그래서 건반을 누른 길이와 상관없이 음의 길이가 같다 |
| 엔벨로프 반복 | `FEG1 Loop`, `FEG2 Loop`, `AEG1 Loop`, `AEG2 Loop` | Off, AD-R, ADR-R, ADS-AR | AD-R은 누르는 동안 어택과 디케이를 되풀이하고 떼면 릴리스로 간다. ADR-R은 릴리스까지 되풀이한다. ADS-AR은 되풀이하지 않고, 뗄 때 어택과 릴리스를 한 번 더 낸다(매뉴얼의 ADS-R). AD-R과 ADR-R에서 Free를 켜면 건반을 계속 누른 것처럼 울린다 |
| 앰프 켜기 | `AMP1 On/Off`, `AMP2 On/Off` | Off/On (처음 AMP1 On, AMP2 Off) | 앰프를 켜고 끈다 |
| 앰프 레벨 | `AMP1 Level`, `AMP2 Level` | 0~1 (-inf dB~6.0 dB, raw 0.5가 -17 dB, 처음 -18 dB) | 앰프 하나의 출력 |
| 앰프 팬 | `AMP1 Pan`, `AMP2 Pan` | 0~1 (50L~50R, raw 0.5가 C) | 앰프 하나의 좌우 위치 |
| 앰프 레벨 변조 | `AMP1 < Key`, `AMP2 < Key`, `AMP1 < LFO`, `AMP2 < LFO` | -1~1 | `AMP1 < Key`가 양수면 높은 음일수록 커진다. C3는 값과 상관없이 같다. `AMP1 < LFO`는 LFO가 레벨을 흔드는 양 |
| 앰프 팬 변조 | `A1 Pan < Key`, `A2 Pan < Key`, `A1 Pan < LFO`, `A2 Pan < LFO`, `A1 Pan < Env`, `A2 Pan < Env` | -1~1 | 음높이, LFO, 앰프 엔벨로프가 팬을 움직이는 양 |
| LFO 켜기 | `LFO1 On/Off`, `LFO2 On/Off` | Off/On (처음 둘 다 Off) | LFO를 켜고 끈다. 꺼져 있으면 이름에 `< LFO`가 있는 양은 듣지 않는다 |
| LFO 파형 | `LFO1 Shape`, `LFO2 Shape` | Sine, Tri, Rect, Noise1, Noise2 | Noise1은 계단처럼 튀는 무작위 값, Noise2는 부드럽게 이어지는 무작위 값 |
| LFO 파형의 폭 | `LFO1 PW`, `LFO2 PW` | 0~1 (0~100 %, 처음 50 %) | 매뉴얼의 Width. Shape가 Tri나 Rect일 때만 듣는다. Tri에서 낮추면 올라가는 톱니, 높이면 내려가는 톱니가 된다 |
| LFO 속도의 단위 | `LFO1 Sync`, `LFO2 Sync` | Hertz, Beat (처음 Hertz) | 속도를 Hz로 정할지 박자로 정할지 고르는 스위치. 속도 값이 아니다 |
| LFO 속도 | `LFO1 Speed`, `LFO2 Speed`, `LFO1 SncRate`, `LFO2 SncRate` | 0~1 (0.1~17 Hz, raw 0.5가 0.9 Hz), 0~23 (4d~1/32t, 처음 13이 1/4) | 매뉴얼의 Rate. Sync가 Hertz면 Speed만, Beat면 SncRate만 듣는다. SncRate는 클수록 빠르고 점음표와 셋잇단이 섞여 있다 |
| 음마다 LFO 다시 시작 | `LFO1 Retrig`, `LFO2 Retrig`, `LFO1 Phase`, `LFO2 Phase` | Off/On, 0~1 (0~360°) | Retrig를 켜면 음마다 LFO가 같은 위치에서 시작한다. Phase는 그 위치다(매뉴얼의 Offset) |
| LFO가 늦게 나오기 | `LFO1 Delay`, `LFO2 Delay`, `LFO1 Fade In`, `LFO2 Fade In` | 0~1 (0 ms~5.00 s, raw 0.5가 1.01 s) | Delay는 음이 시작한 뒤 LFO가 나올 때까지의 시간. Fade In은 깊이가 다 찰 때까지의 시간(매뉴얼의 Attack) |
| Quick Routing 버튼 | 없음 | - | 라우팅을 한 번에 바꾸는 버튼 네 개는 LOM에 없다. 같은 모양은 `OSC1 Balance`, `OSC2 Balance`, `F1 To F2`와 필터·앰프의 On/Off로 만든다. 버튼이 쓰는 값은 확인하지 못했다 [미검증] |
| MPE 영역 보이기 | 없음 | - | 장치 화면의 MPE 스위치는 화면에 MPE 영역을 보이기만 한다. 사용자가 누른다 |

## 헷갈리는 이름
- 이름 앞의 약어는 구역을 뜻한다. `OSC1`과 `O1`은 오실레이터 1, `F1`은 필터 1, `AMP1`과 `A1`은 앰프 1이다. `FEG1`은 필터 1의 엔벨로프, `AEG1`은 앰프 1의 엔벨로프, `PEG1`은 오실레이터 1의 피치 엔벨로프다. `LFO1`은 1번 쪽을 움직이는 저주파 오실레이터다. `PW`는 펄스 폭, `PB`는 피치 벤드, `Vib`는 비브라토, `SncRate`는 박자에 맞춘 속도다. 이름에 `<`가 있으면 오른쪽이 왼쪽을 변조하는 양이다. `A1 Pan < Key`의 A는 앰프이고 `FEG1 A < Vel`의 A는 어택이다.
- 줄임이 한결같지 않다. 레조넌스는 `F1 Resonance`, `F1 Reso < Key`, `F1 Res < LFO`로 세 가지로 적힌다. 릴리스는 `FEG1 Rel`이다. 반음은 전체가 `Semitone`, 오실레이터가 `OSC1 Semi`다. `LFO1 Fade In`에는 공백이, `Vib Fade-In`에는 붙임표가 있다. `FEG1 Sustain`은 레벨이고 `FEG1 S Time`은 그 레벨이 줄어드는 시간이다. 표의 글자 그대로 쓴다.
- 어택이 넷이다. `AEG1 Attack`과 `AEG2 Attack`이 음량의 어택이다. `FEG1 Attack`과 `FEG2 Attack`은 필터 엔벨로프의 어택이라서 컷오프가 열리는 빠르기만 바꾼다. "어택을 느리게"는 `AEG1 Attack`이고, 앰프 2도 켜져 있으면 `AEG2 Attack`도 같이 바꾼다. Operator에서는 `Ae Attack`, Drift에서는 `Env 1 Attack`이다.
- 컷오프는 `F1 Freq`다. `Filter Freq`라는 이름은 없다. `F2 Freq`는 필터 2가 꺼져 있는 처음 상태에서는 소리를 바꾸지 않는다. `F2 Slave`를 켜면 `F2 Freq`는 컷오프가 아니라 필터 1과 벌어진 간격이다. `F1 Freq < Env`가 처음부터 4.00이라서 컷오프를 낮추면 필터 엔벨로프가 바로 들린다. Operator의 `Fe Amount`가 0 %에서 시작하는 것과 다르다.
- 소리의 길을 정하는 파라미터는 둘이다. `OSC1 Balance`, `OSC2 Balance`, `Noise Balance`는 각 소리가 어느 필터로 가는지 정한다. `F1 To F2`는 필터 1의 출력을 필터 2로 잇는다. `F2 Slave`는 소리의 길이 아니라 컷오프를 묶는 스위치다. Balance는 좌우 팬이 아니다. 팬은 `AMP1 Pan`과 `AMP2 Pan`이다.
- 2번 쪽은 처음에 꺼져 있다. Balance를 F2 쪽으로 돌리거나 `F2`, `FEG2`, `AMP2`, `AEG2`로 시작하는 파라미터를 바꾸기 전에 `F2 On/Off`와 `AMP2 On/Off`를 켠다. 앰프 2가 꺼진 채로 Balance를 0으로 두면 소리가 나지 않을 것으로 짐작한다 [미검증].
- 음량이 세 군데다. `Volume`은 악기 전체, `AMP1 Level`은 앰프 하나, `OSC1 Level`은 필터 앞의 오실레이터 레벨이다. 소리가 작으면 `Volume`을 쓴다. 두 오실레이터의 비율은 `OSC1 Level`과 `OSC2 Level`로 맞춘다. 벨로시티에 따른 음량은 `AEG1 < Vel`이다.
- 음정을 옮기는 이름이 전체와 오실레이터에 따로 있다. `Octave`, `Semitone`, `Detune`은 악기 전체이고 `OSC1 Octave`, `OSC1 Semi`, `OSC1 Detune`은 오실레이터 하나다. `Transpose`라는 이름은 없다. "옥타브 내려줘"는 전체 `Octave`다. "디튠해서 두껍게"는 `OSC2 Detune`만 조금 옮기거나, `Unison On/Off`를 켜고 `Unison Detune`을 올린다. 전체 `Detune`은 두 오실레이터를 같이 옮겨서 두꺼워지지 않는다. `PB Range`와 `Glide Time`은 Operator와 이름이 같지만 값이 다르다. 여기서는 `PB Range`가 raw 0~1이고 `Glide Time`이 %다.
- 스위치가 꺼져 있으면 값을 바꿔도 소리가 그대로다. `< LFO` 양은 같은 번호의 LFO가 켜져 있어야 듣는다. 1번 쪽(`OSC1`, `O1`, `F1`, `AMP1`, `A1`)은 LFO 1만, 2번 쪽은 LFO 2만 받는다. `OSC1 PW`는 Shape가 Rect일 때만 듣는다. `Vib`, `Unison`, `Glide`, `Noise`로 시작하는 값은 각각의 On/Off를 켜야 듣는다. `O1 Sub/Sync`는 `OSC1 Mode`에 따라 서브의 레벨이거나 싱크의 비율이다.
- `LFO1 Sync`는 속도가 아니라 Hertz와 Beat를 고르는 스위치다. 속도는 Hertz일 때 `LFO1 Speed`, Beat일 때 `LFO1 SncRate`다. Operator의 `LFO Sync`는 속도 값이라서 뜻이 다르다. `Vib Speed`는 비브라토의 속도이고 LFO 1·2와 상관없다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증].

모노 서브 베이스. 오실레이터 1만 사인으로 쓰고 전체를 한 옥타브 내린다. 드라이브와 필터 엔벨로프를 꺼서 사인이 그대로 나가게 한다.

```json
{"OSC1 Shape": {"item": "Sine"}, "OSC2 On/Off": 0, "Octave": -1, "Voices": {"item": "Mono"}, "F1 Drive": {"item": "Off"}, "F1 Freq < Env": {"text": "0.00"}, "AEG1 Sustain": 1, "AEG1 Rel": {"text": "100 ms"}}
```

플럭. 컷오프를 낮추고 필터 엔벨로프로 짧게 연다. 음량도 짧게 줄어들게 한다.

```json
{"F1 Freq": {"text": "400"}, "F1 Resonance": {"text": "30 %"}, "F1 Freq < Env": {"text": "8.00"}, "FEG1 Decay": {"text": "250 ms"}, "FEG1 Sustain": 0, "AEG1 Decay": {"text": "400 ms"}, "AEG1 Sustain": 0, "AEG1 Rel": {"text": "150 ms"}}
```

느린 패드. 오실레이터 2를 조금 어긋나게 하고 어택과 릴리스를 길게 한다. LFO 1을 켜서 컷오프를 천천히 흔든다.

```json
{"OSC2 Detune": {"text": "0.10"}, "AEG1 Attack": {"text": "800 ms"}, "AEG1 Sustain": 0.8, "AEG1 Rel": {"text": "2 s"}, "F1 Freq": {"text": "2k"}, "F1 Freq < Env": {"text": "0.00"}, "LFO1 On/Off": 1, "LFO1 Speed": {"text": "0.5 Hz"}, "F1 Freq < LFO": {"text": "0.50"}}
```

필터 두 개를 한 줄로. 필터 1은 하이패스로 저역을 덜고 필터 2는 로우패스로 고역을 던다. `F1 To F2`는 처음부터 100 %다. 앰프 1을 꺼서 필터 2를 지난 소리만 나가게 한다.

```json
{"F2 On/Off": 1, "AMP2 On/Off": 1, "AMP1 On/Off": 0, "F1 Type": {"item": "High-pass 12dB/oct"}, "F1 Freq": {"text": "200"}, "F1 Freq < Env": {"text": "0.00"}, "F2 Type": {"item": "Low-pass 24dB/oct"}, "F2 Freq": {"text": "2k"}, "F2 Freq < Env": {"text": "0.00"}}
```

## 한계
- `F1 To F2`를 올리면 앰프 1로 가는 소리가 줄어드는지는 확인하지 못했다. 처음 상태는 100 %인데도 소리가 앰프 1로 난다. 다만 이것은 필터 2가 꺼져 있을 때의 일이다. 필터 2를 켰을 때는 어떤지 모른다 [미검증]. 한 줄로 이을 때는 `AMP1 On/Off`를 끄고 사용자에게 소리를 확인받는다.
- Quick Routing 버튼은 LOM에 없다. 위의 라우팅 파라미터로 같은 모양을 만든다.
- `< Key`, `< LFO`, `< Env` 양의 표시(-4~4, -16~16, -1~1)는 단위가 매뉴얼에 없다. 쓴 뒤에 `get_device`로 값을 읽고 소리는 사용자가 확인한다.
- `LFO1 SncRate`는 카탈로그에서 raw 0이 4d, 13이 1/4, 23이 1/32t인 것만 확실하다. 다른 박자는 쓴 뒤에 돌아온 표시를 확인한다.
- Balance의 표시(F1, 50/50, F2)는 `text`로 쓸 수 없다. raw 숫자로 쓴다.
- 이펙트가 없다. 리버브, 딜레이, 코러스는 트랙에 장치를 따로 싣는다.
- MPE의 압력과 슬라이드는 MPE 데이터가 들어올 때만 움직인다.
- 프리셋이 랙으로 실리면 Analog는 체인 안에 있다.
