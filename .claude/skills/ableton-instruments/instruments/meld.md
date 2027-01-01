# Meld

## 식별
- 키: `InstrumentMeld`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 129개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.8 Meld(32.8.1~32.8.11), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 장치가 실리는 것, 파라미터 목록, 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
엔진 두 개(A, B)가 각각 오실레이터 하나로 소리를 만든다. 엔진마다 필터, 음량 엔벨로프, 변조 엔벨로프, LFO 두 개, 변조 매트릭스가 따로 있다. 엔진의 소리는 자기 필터를 지나 믹스 영역의 톤 필터, 팬, 음량을 거친다. 두 엔진을 섞은 뒤 보이스마다 드라이브와 리미터를 지나고, 장치 음량을 지나 나간다. 오실레이터, 필터, LFO 1에는 노브가 둘씩 있고, LFO 1 FX에는 칸마다 하나씩 있다. 이 노브의 뜻은 고른 종류에 따라 바뀐다. 종류를 고르는 것은 LOM 파라미터다. 변조 엔벨로프와 LFO는 변조 매트릭스에서 대상에 이어야 소리를 바꾼다. 매트릭스는 LOM 파라미터가 아니다. 처음 실으면 두 엔진이 모두 켜져 있다. 둘 다 오실레이터는 Basic Shapes, 필터는 SVF 12dB이고 컷오프는 20.5 kHz다.

## 기능 → 파라미터
파라미터는 `A …`와 `B …`로 쌍을 이룬다. 종류별 행에는 A 이름만 적었다. B도 같다.

| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~6 dB, 처음 -6 dB) | 악기 전체의 출력 |
| 엔진 켜기 | `A On`, `B On` | Off/On (처음 둘 다 On) | 엔진을 켜고 끈다. 엔진을 끄면 그 엔진의 필터도 꺼진다 |
| 엔진 음량 | `A Volume`, `B Volume` | 0~1 (-50 dB~24 dB, raw 0.5가 -13 dB, 처음 -3 dB) | 엔진 하나의 출력. 끝까지 내려도 -50 dB다 |
| 엔진 팬 | `A Pan`, `B Pan` | 0~1 (50L~50R, raw 0.5가 가운데) | 엔진의 좌우 위치 |
| 엔진 톤 필터 | `A Tone Filter`, `B Tone Filter` | 0~1 (-1~1, raw 0.5가 0) | 양수면 저역이 줄고 음수면 고역이 준다 |
| 엔진 B 늦추기 | `Engine B Delay` | 0~1 (0 ms~10 s) | 엔진 B가 A보다 늦게 시작하는 시간으로 짐작한다. 매뉴얼에 없다 [미검증] |
| 드라이브 | `Drive` | 0~1 (0~100 %) | 두 엔진을 섞은 뒤 보이스마다 소리를 찌그러뜨린다. 리미터 앞에 있다 |
| 리미터 | `Limiter On` | Off/On (처음 Off) | 드라이브 뒤에 보이스마다 거는 리미터. 두 엔진을 같이 쓸 때 레벨을 잡는다 |
| 옥타브 | `A Octave`, `B Octave` | -3~3 oct (정수로 쓴다) | 엔진을 옥타브 단위로 옮긴다 |
| 반음 | `A Transpose`, `B Transpose` | -12~12 st | 엔진을 반음 단위로 옮긴다 |
| 스케일 도수로 옮기기 | `A Transp Scale`, `B Transp Scale` | -48~48 sd | `Scale Aware`가 On이면 반음 대신 스케일 도수로 옮긴다. 그때 이 값이 쓰이는 것으로 짐작한다 [미검증] |
| 디튠 | `A Detune`, `B Detune` | 0~1 (-50~50 ct, raw 0.5가 0) | 엔진을 센트 단위로 어긋나게 한다 |
| 음높이 따라가기 | `A Keytracking`, `B Keytracking` | Off/On (처음 On) | 끄면 어떤 음을 쳐도 C3으로 울린다. 스케일을 쓰면 C3 옥타브의 으뜸음이다. 드론이나 타악기 소리에 쓴다 |
| 오실레이터 종류 | `A Osc Type`, `B Osc Type` | 25개 항목(이름은 아래 종류별 행에 있다) | 소리를 만드는 방식. 스케일을 따르는 종류는 항목 이름 끝에 공백 두 칸과 (♭♯)가 붙는다. 예: `Swarm Saw  (♭♯)` |
| 오실레이터의 두 노브 | `A Osc Shape`, `A Osc Tone`, `B Osc Shape`, `B Osc Tone` | 0~1 (표시 0~100) | 인덱스 8, 9, 68, 69다. 이름과 뜻이 오실레이터 종류를 따라 바뀐다. 적힌 이름은 처음 종류(Basic Shapes)일 때의 것이다. 예를 들어 Harmonic Fm에서는 인덱스 8이 `A Osc Amount`, 인덱스 9가 `A Osc Ratio`가 된다. 이름 대신 인덱스를 키로 쓴다. 아래 행에서 첫째는 인덱스 8, 둘째는 인덱스 9다. 행에 적은 노브 이름 앞에 `A Osc`를 붙인 것이 그때의 이름이다 |
| Basic Shapes의 노브 | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째 Shape는 파형을 사인, 삼각, 톱니, 사각 순서로 바꾼다. 둘째 Tone은 펄스 폭이다 |
| Dual Basic Shapes, Noisy Shapes | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째는 둘 다 Shape다. 둘째는 Dual에서 Detune(어긋난 복사본을 더한다), Noisy에서 Rough(잡음 섞인 찌그러짐)다 |
| Square Sync, Square 5th | `A Osc Shape`, `A Osc Tone` | 위와 같다 | Square Sync는 Freq 1과 Freq 2로 싱크된 두 사각파의 주파수를 바꾼다. Square 5th는 5th Amt(완전 5도 위 사각파로 넘어가는 양)와 P Width(펄스 폭)다 |
| Sub | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째 Tone은 사인을 사각파 쪽으로 바꾼다. 둘째 Aux는 더 낮은 사인을 더한다 |
| Swarm Sine, Swarm Triangle, Swarm Saw, Swarm Square | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 여러 겹의 파형이다. 첫째 Motion은 겹들에 움직임을 준다. 둘째 Spacing은 올릴수록 더 복잡한 화음으로 벌어진다 |
| Harmonic Fm, Simple Fm | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째 Amount는 FM 변조량이다. 둘째 Ratio는 변조 비율이다. Simple Fm의 Ratio는 매뉴얼 설명이 분명하지 않다 [미검증] |
| Fold Fm, Squelch | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째는 둘 다 Amount(변조량)다. 둘째는 Fold Fm에서 Shape(캐리어 파형), Squelch에서 Feedback(되먹이는 양)이다 |
| Chip | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째 Tone은 음높이와 펄스 폭을 바꾼다. 둘째 Rate는 칩 음정 간격이 되풀이되는 속도다 |
| Shepard's Pi | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째 Rate는 50에서 멈추고, 50보다 작으면 내려가고 크면 올라간다. 둘째 Width는 쓰는 옥타브 수다 |
| Tarp, Extratone | `A Osc Shape`, `A Osc Tone` | 위와 같다 | Tarp는 Decay(감쇠)와 Tone(음색)이다. Extratone은 Pitch(음높이)와 Env Amt(엔벨로프의 양)다 |
| Noise Loop, Filtered Noise | `A Osc Shape`, `A Osc Tone` | 위와 같다 | Noise Loop는 Rate(노이즈 조각이 나오는 빠르기, 높으면 노이즈가 된다)와 Fade(거칠기)다. Filtered Noise는 Freq(필터 주파수)와 Narrow(폭)다. 매뉴얼에서는 둘째가 Width다. Narrow를 올리면 좁아지는지는 확인하지 못했다 [미검증] |
| Bitgrunge | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 첫째 Freq는 사각파의 주파수다. 둘째 Mult는 아래 옥타브의 수다. 최대면 아래 옥타브가 없고 최소면 많다 |
| Crackle, Bubble, Rain | `A Osc Shape`, `A Osc Tone` | 위와 같다 | Crackle은 Density(빈도)와 Intensity(세기와 밝기의 분포)다. Bubble은 Density(빈도)와 Spread(크기의 무작위 폭)다. Rain은 Tone(공명, 올리면 친 음의 음높이가 들린다)과 Rate(빗방울의 빈도)다 |
| Chord | `A Osc Shape`, `A Osc Tone` | 위와 같다 | 톱니파 네 개로 화음을 만든다. 첫째 Shape는 음 사이의 간격, 둘째 Inversion은 자리바꿈이다. `Scale Aware`가 On이면 스케일의 음을 쓴다 |
| 음마다 위상 다시 시작 | `A Reset`, `B Reset` | Off/On (처음 On) | 켜면 음마다 오실레이터가 같은 위상에서 시작한다 |
| 시작 위상 벌리기 | `A Reset To Voice Offset`, `B Reset To Voice Offset` | Off/On (처음 On) | 매뉴얼의 Phase Spread로 짐작한다. 켜면 시작 위상이 Spread 소스만큼 벌어지고 끄면 0이다. `A Reset`이 On일 때만 쓴다 [미검증] |
| 스케일 따르기(전체) | `Scale Aware` | Off/On (처음 Off) | 제목 줄의 Use Current Scale이다. 켜면 Live의 스케일을 따르고, 음정을 옮기는 값이 반음이 아니라 스케일 도수가 된다 |
| 오실레이터의 스케일 인식 | `A Osc Scale Aware`, `B Osc Scale Aware` | Off/On (처음 On) | (♭♯)가 붙은 오실레이터 종류가 만드는 음정을 스케일에 맞춘다. 카탈로그에서 (♭♯)가 붙은 종류는 Dual Basic Shapes, Swarm Sine, Swarm Triangle, Swarm Saw, Swarm Square, Chip, Chord다 |
| 필터의 스케일 인식 | `A Filter Filter Scale Aware`, `B Filter Filter Scale Aware` | Off/On (처음 On) | Plate Resonator와 Membrane Resonator의 공진 주파수를 스케일에 맞춘다 |
| 글라이드 | `A Glide Mode`, `B Glide Mode`, `A Glide Time`, `B Glide Time` | Portamento, Glissando / 0~1 (0 ms~20 s, 처음 0 ms) | 겹쳐 친 음 사이를 잇는다. Portamento는 매끄럽게, Glissando는 계단으로 움직인다. Time이 0이면 들리지 않는다 |
| 필터 켜기 | `A Filter On`, `B Filter On` | Off/On (처음 On) | 엔진의 필터를 켜고 끈다 |
| 필터 종류 | `A Filter Type`, `B Filter Type` | 17개 항목(이름은 아래 종류별 행에 있다) | 필터의 모양. Plate Resonator와 Membrane Resonator는 항목 이름 끝에 공백 두 칸과 (♭♯)가 붙는다 |
| 필터 컷오프 | `A Filter Freq`, `B Filter Freq` | 0~1 (20 Hz~20.5 kHz, raw 0.5가 640 Hz, 처음 20.5 kHz) | 필터가 걸리는 주파수 |
| 필터의 두 노브 | `A Filter Q`, `A Filter L-B-H-N`, `B Filter Q`, `B Filter L-B-H-N` | 0~1 (표시 0~100) | 인덱스 16, 17, 76, 77이다. 이름과 뜻이 필터 종류를 따라 바뀐다. 적힌 이름은 처음 종류(SVF 12dB)일 때의 것이다. 이름 대신 인덱스를 키로 쓴다. 아래 행에서 첫째는 인덱스 16, 둘째는 인덱스 17이다. 행에 적은 노브 이름 앞에 `A Filter`를 붙인 것이 그때의 이름이다 |
| SVF 12dB, SVF 24dB | `A Filter Q`, `A Filter L-B-H-N` | 위와 같다 | 첫째 Q는 레조넌스다. 둘째 L-B-H-N은 로우패스, 밴드패스, 하이패스, 노치 순서로 모양을 바꾼다. 0이 로우패스인 것으로 짐작한다 [미검증] |
| LP 12dB MS2, HP 12dB MS2, BP 12dB OSR, LP Crunch 12dB, Filther, LP Switched Res | `A Filter Q`, `A Filter L-B-H-N` | 위와 같다 | 아날로그 회로를 본뜬 필터다. MS2는 레조넌스가 부드럽게 눌리고, OSR은 거칠게 잘린다. LP Crunch와 Filther는 찌그러짐이 세다. 첫째는 모두 Q다. 둘째는 Drive(필터 앞에서 찌그러뜨린다)이고, LP Switched Res에서만 Lofi(올리면 더 부서진다)다 |
| Eq Peak, Eq Notch, Vowel | `A Filter Q`, `A Filter L-B-H-N` | 위와 같다 | Eq Peak의 첫째는 Boost(컷오프 부근을 키운다), Eq Notch의 첫째는 Cut(깎는다)이다. 이 둘에서는 Q가 둘째다. Vowel의 첫째는 Q, 둘째는 Morph(모음 사이를 옮긴다)다 |
| Phaser, Redux, Comb +, Comb - | `A Filter Q`, `A Filter L-B-H-N` | 위와 같다 | Phaser는 Feedb(되먹임)와 Spread(노치 간격)다. Redux는 Crush(비트 깊이)와 Lofi(다운샘플 잡음을 섞는 비율)다. Comb는 Feedb(되먹임)와 Damp(고역 줄이기)다 |
| Plate Resonator, Membrane Resonator | `A Filter Q`, `A Filter L-B-H-N` | 위와 같다 | 판이나 막의 공진을 입힌다. 첫째는 둘 다 Q다. 둘째는 Plate에서 Ratio(판의 비율), Membrane에서 Damp(고역 감쇠)다. Q가 울림의 길이인지는 확인하지 못했다 [미검증] |
| 음량 엔벨로프 시간 | `A Amp Attack`, `A Amp Decay`, `A Amp Release`, `B Amp Attack`, `B Amp Decay`, `B Amp Release` | Attack 0~1 (0 ms~40 s, 처음 1 ms), Decay·Release 0~1 (1.5 ms~40 s, 처음 600 ms와 50 ms) | 엔진 음량의 어택, 디케이, 릴리스 |
| 음량 엔벨로프의 유지 레벨 | `A Amp Sustain`, `B Amp Sustain` | 0~1 (-inf dB~0 dB, raw 0.5가 -12 dB, 처음 0 dB) | 누르고 있는 동안의 레벨. 단위가 dB다 |
| 음량 엔벨로프 곡선 | `A Amp A Slope`, `A Amp D Slope`, `A Amp R Slope`, `B Amp A Slope`, `B Amp D Slope`, `B Amp R Slope` | 0~1 (-100~100 %, raw 0.5가 0 %, 처음 A 0 %, D·R 50 %) | 구간의 휘어짐 |
| 엔벨로프 반복 방식 | `A Amp Loop Mode`, `B Amp Loop Mode`, `A Mod Loop Mode`, `B Mod Loop Mode` | None, Trigger, Loop, AD Loop | Trigger는 유지 레벨을 무시하고 끝까지 한 번 간다. Loop는 엔벨로프 전체를 되풀이한다. AD Loop는 어택과 디케이만 되풀이한다 |
| 두 엔진의 엔벨로프 묶기 | `Link Envelopes` | Off/On (처음 Off) | 두 엔진의 엔벨로프를 묶어 한 악기처럼 쓴다. LOM으로 A에 쓴 값이 B에도 가는지는 모른다 [미검증] |
| 변조 엔벨로프 시간 | `A Mod Attack`, `A Mod Decay`, `A Mod Release`, `B Mod Attack`, `B Mod Decay`, `B Mod Release` | 음량 엔벨로프와 같다 | 변조 소스로 쓰는 엔벨로프의 시간. 음량에는 이어져 있지 않다 |
| 변조 엔벨로프 레벨 | `A Mod Initial`, `A Mod Peak`, `A Mod Sustain`, `A Mod Final`, `B Mod Initial`, `B Mod Peak`, `B Mod Sustain`, `B Mod Final` | 0~1 (0~100 %, 처음 Peak만 100 %) | 시작, 어택 끝, 유지, 릴리스 뒤의 값. 단위가 %다 |
| 변조 엔벨로프 곡선 | `A Mod A Slope`, `A Mod D Slope`, `A Mod R Slope`, `B Mod A Slope`, `B Mod D Slope`, `B Mod R Slope` | 음량 엔벨로프 곡선과 같다 | 구간의 휘어짐 |
| LFO 1 종류 | `A LFO 1 Wave`, `B LFO 1 Wave` | Basic Shapes, Ramp, Wander, Alternate, Euclid, Pulsate | LFO 1의 파형 종류 |
| LFO 1의 두 노브 | `A LFO 1 Shape`, `A LFO 1 Fold`, `B LFO 1 Shape`, `B LFO 1 Fold` | 0~1 (표시 0~100) | 인덱스 25, 26, 85, 86이다. 파형을 다듬는다. 이름이 LFO 1 종류를 따라 바뀐다. Basic Shapes는 Shape와 Fold, Ramp는 Shape와 Slope, Wander는 Morph와 Step, Alternate는 L1과 L2, Euclid는 Steps와 Pulses, Pulsate는 Chance와 Length다. 앞에 `A LFO 1`이 붙는다. 이름 대신 인덱스를 키로 쓴다. 종류별 뜻은 매뉴얼에 없다 [미검증] |
| LFO 속도 단위 | `A LFO 1 Sync`, `A LFO 2 Sync`, `B LFO 1 Sync`, `B LFO 2 Sync` | Free, Tempo | Free면 Hz, Tempo면 박자로 속도를 정한다 |
| LFO 속도(Hz) | `A LFO 1 Freq`, `A LFO 2 Freq`, `B LFO 1 Freq`, `B LFO 2 Freq` | 0~1 (0.01 Hz~200 Hz, 처음 1 Hz와 6 Hz) | Sync가 Free일 때의 속도 |
| LFO 속도(박자) | `A LFO 1 Synced`, `A LFO 2 Synced`, `B LFO 1 Synced`, `B LFO 2 Synced` | 0~21 (8~1/64, raw 12가 1/4, 15가 1/8) | Sync가 Tempo일 때의 속도 |
| 음마다 LFO 다시 시작 | `A LFO 1 Retrig On`, `A LFO 2 Retrig On`, `B LFO 1 Retrig On`, `B LFO 2 Retrig On` | Off/On (처음 LFO 1은 On, LFO 2는 Off) | 켜면 음마다 LFO가 아래 위상에서 다시 시작한다 |
| LFO 시작 위상 | `A LFO 1 Offset`, `A LFO 2 Offset`, `B LFO 1 Offset`, `B LFO 2 Offset` | 0~1 (0~360°) | LFO의 위상을 민다 |
| LFO 1 FX 종류 | `A LFO 1 FX 1 Type`, `A LFO 1 FX 2 Type`, `B LFO 1 FX 1 Type`, `B LFO 1 FX 2 Type` | 19개 항목(None, Offset, Attenuverter, Gate, Quantizer, S&H, Fade In, Slew Up, Trig Env 등. 처음 Attenuverter와 Fade In) | LFO 1의 출력에 차례로 거는 두 가공이다. 가공한 신호는 LFO 1과 별개의 변조 소스다 |
| LFO 1 FX의 양 | `A LFO 1 FX 1 Scale`, `A LFO 1 FX 2 Ramp`, `B LFO 1 FX 1 Scale`, `B LFO 1 FX 2 Ramp` | 0~1 (표시 0~100) | 인덱스 28, 30, 88, 90이다. 칸마다 하나씩 있는 노브다. 이름과 뜻이 FX 종류를 따라 바뀐다. 적힌 이름은 처음 종류(Attenuverter와 Fade In)일 때의 것이다. 예를 들어 S&H면 끝이 Rate, Quantizer면 Amount, Trig Env면 Decay다. 이름 대신 인덱스를 키로 쓴다 |
| LFO 2 파형 | `A LFO 2 Wave`, `B LFO 2 Wave` | Sine, Tri, Saw Up, Saw Down, Rectangle, Random S&H | LFO 2의 파형 |
| Spread 소스의 폭 | `Voice Spread` | 0~1 (0~100 %) | 변조 매트릭스의 Spread 소스가 내는 값의 폭. 쌓은 보이스끼리, 또는 화음의 음끼리 값이 달라진다. 매트릭스에서 대상에 잇지 않으면 아무것도 바뀌지 않는다 |
| 레가토 | `Mono Legato` | Off/On (처음 On) | Mono일 때 겹쳐 친 음이 엔벨로프를 다시 시작하지 않게 하는 Legato 스위치로 짐작한다 [미검증] |
| 변조 매트릭스 | 없음 | - | 소스(LFO 1, LFO 1 FX, LFO 2, 엔벨로프, Velocity, Pitch, Random, Pitch Bend, Press, 모드 휠, Slide, Spread)를 대상에 잇고 양을 정한다. 장치 화면에서 한다. 장치 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| Mono·Poly 전환과 보이스 수 | 없음 | - | Mono와 Poly, Poly의 보이스 수(2~12), Stacked Voices는 장치 화면에서 고른다. 장치 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 변조 값을 다른 엔진에 복사 | 없음 | - | 넓게 펼친 화면의 Copy to A, Copy to B, X 버튼은 사용자가 누른다 |

## 헷갈리는 이름
- 컷오프는 `A Filter Freq`와 `B Filter Freq` 둘이다. 처음에는 두 엔진이 다 켜져 있어서 둘 다 바꿔야 한다. `Filter Freq`(Operator)나 `LP Freq`(Drift)라는 이름은 없다. `A Tone Filter`는 컷오프가 아니고 믹스 영역에서 저역이나 고역을 줄이는 값이다.
- 종류에 따라 이름이 바뀌는 파라미터가 있다. 오실레이터, 필터, LFO 1, LFO 1 FX의 노브다. 인덱스는 그대로다. 같은 이름이 다른 노브로 옮겨 가기도 한다. `A Osc Shape`는 처음에 인덱스 8이지만 Fold Fm에서는 인덱스 9의 이름이다. `A Osc Tone`은 Sub, Chip, Rain에서 인덱스 8의 이름이다. `A Filter Q`는 Eq Peak와 Eq Notch에서 인덱스 17의 이름이다. 그래서 이름으로 쓰면 다른 노브에 들어갈 수 있다. 표에 인덱스가 적힌 행은 인덱스를 키로 쓰고, 쓰기 전후에 `get_device`의 이름을 본다. 쓴 뒤에 이름이 이 문서와 달라도 인덱스가 맞으면 맞게 들어간 것이다. 종류별 이름의 전체 목록은 레포의 `docs/api-findings.md`에 있다. "레조넌스"는 `A Filter Q`지만, Q가 없는 필터 종류도 있다.
- Scale이 붙은 이름이 넷이고 뜻이 다르다. `Scale Aware`는 악기 전체가 Live의 스케일을 따르는 스위치이고 처음에 Off다. `A Osc Scale Aware`와 `A Filter Filter Scale Aware`는 엔진별 스위치이고 처음에 On이다. 전체 스위치가 Off면 엔진별 스위치만으로는 Live의 스케일을 따르지 않는 것으로 짐작한다 [미검증]. `A Transp Scale`은 스케일 도수로 옮기는 양이다. `A LFO 1 FX 1 Scale`은 스케일과 상관없는 FX의 양이다. `A Filter Filter Scale Aware`에는 Filter가 두 번 들어간다.
- 음량이 셋이다. `Volume`은 악기 전체(-inf dB~6 dB), `A Volume`은 엔진 하나(-50 dB~24 dB), `A Amp Sustain`은 엔벨로프의 유지 레벨이다. `A Volume`을 0으로 내려도 소리가 남는다. 엔진을 없애려면 `A On`을 끈다. 셋 다 `{"db": -6}`처럼 쓴다.
- 악기 전체의 음정을 옮기는 파라미터가 없다. "한 옥타브 내려줘"는 `A Octave`와 `B Octave`를 둘 다 바꾼다. "디튠"은 `A Detune`이나 `B Detune` 중 하나만 옮겨 두 엔진을 어긋나게 하는 것이다. Dual Basic Shapes의 둘째 노브 Detune은 엔진 안에서 어긋나게 한다.
- 어택이 둘이다. "어택을 느리게"는 `A Amp Attack`과 `B Amp Attack`이다. `A Mod Attack`은 변조 엔벨로프의 어택이라서 음량은 그대로다. Sustain도 단위가 다르다. `A Amp Sustain`은 dB이고 `A Mod Sustain`은 %다.
- 변조 엔벨로프(`A Mod …`), LFO(`A LFO 1 …`, `A LFO 2 …`), `Voice Spread`는 변조 매트릭스에서 대상에 이어야 소리를 바꾼다. 매트릭스의 양은 LOM에 없다. 그래서 이 값들만 바꾸면 소리가 그대로일 수 있다. 처음 상태에서 무엇이 이어져 있는지는 확인하지 못했다 [미검증].
- raw 0.5가 0인 파라미터가 있다. `A Detune`, `A Pan`, `A Tone Filter`, 모든 Slope가 그렇다. raw 0은 꺼짐이 아니라 한쪽 끝이다. D Slope와 R Slope는 처음 값이 50 %인데 `{"default": true}`는 0 %로 보낸다. `{"text": "50 %"}`처럼 쓴다.
- `Drive`는 두 엔진을 섞은 뒤에 거는 전체 드라이브다. 필터 안의 Drive는 필터 종류에 따라 필터 노브에 나타난다. 리버브, 딜레이, 코러스는 Meld 안에 없다. 트랙에 이펙트 장치를 더한다.
- 조건이 맞아야 듣는 값이 있다. `A Glide Mode`는 `A Glide Time`이 0보다 커야 하고 음을 겹쳐 쳐야 들린다. `Mono Legato`는 Mono일 때만 쓴다. `A LFO 1 Synced`는 `A LFO 1 Sync`가 Tempo일 때만, `A LFO 1 Freq`는 Free일 때만 쓴다. `A Reset`은 오실레이터의 위상이고 `A LFO 1 Retrig On`은 LFO다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름). 옛 이름이 거부되지 않고 비슷한 이름에 들어갈 수 있다. `A LFO 1 S. Rate`나 `A LFO 1 Phase`를 쓰면 `A LFO 1 Shape`가 바뀐다 [미검증].

- `A LFO 1 Type` → `A LFO 1 Wave`
- `A LFO 1 Retrigger` → `A LFO 1 Retrig On`
- `A LFO 1 Rate` → `A LFO 1 Freq`
- `A LFO 1 S. Rate` → `A LFO 1 Synced`
- `A LFO 1 Phase` → `A LFO 1 Offset`
- `A LFO 2 Waveform` → `A LFO 2 Wave`
- `A LFO 2 Rate` → `A LFO 2 Freq`
- `A LFO 2 S. Rate` → `A LFO 2 Synced`
- `A LFO 2 Retrigger` → `A LFO 2 Retrig On`
- `A LFO 2 Phase Offset` → `A LFO 2 Offset`
- `B LFO 1 Type` → `B LFO 1 Wave`
- `B LFO 1 Retrigger` → `B LFO 1 Retrig On`
- `B LFO 1 Rate` → `B LFO 1 Freq`
- `B LFO 1 S. Rate` → `B LFO 1 Synced`
- `B LFO 1 Phase` → `B LFO 1 Offset`
- `B LFO 2 Waveform` → `B LFO 2 Wave`
- `B LFO 2 Rate` → `B LFO 2 Freq`
- `B LFO 2 S. Rate` → `B LFO 2 Synced`
- `B LFO 2 Retrigger` → `B LFO 2 Retrig On`
- `B LFO 2 Phase Offset` → `B LFO 2 Offset`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. 변조 매트릭스는 쓰지 않았다. 처음 실은 상태에서 레시피 하나를 `set_device` 한 번으로 보낸다. 숫자 키는 종류에 따라 이름이 바뀌는 노브의 인덱스다. "8"과 "9"는 엔진 A의 오실레이터, "16"은 엔진 A의 필터 노브다.

사인 서브 베이스. 엔진 B를 끄고 A의 사인을 한 옥타브 내린다.

```json
{"B On": 0, "A Osc Type": {"item": "Basic Shapes"}, "8": {"norm": 0}, "A Octave": -1, "A Amp Release": {"text": "100 ms"}}
```

스웜 패드. A는 여러 겹의 톱니파를 느린 어택으로 내고, B는 한 옥타브 아래 사인으로 밑을 받친다. 인덱스 9(Spacing)를 올리면 화음으로 벌어지므로 0에 둔다.

```json
{"A Osc Type": {"item": "Swarm Saw  (♭♯)"}, "8": {"norm": 0.4}, "A Filter Freq": {"text": "2.00 kHz"}, "A Amp Attack": {"text": "800 ms"}, "A Amp Release": {"text": "2.00 s"}, "B Octave": -1, "B Volume": {"db": -9}, "B Amp Attack": {"text": "800 ms"}, "B Amp Release": {"text": "2.00 s"}}
```

FM 벨. 엔진 B를 끄고 A를 Harmonic Fm으로 바꾼다. 유지 레벨을 없애 디케이만 남긴다.

```json
{"B On": 0, "A Osc Type": {"item": "Harmonic Fm"}, "8": {"norm": 0.35}, "9": {"norm": 0.6}, "A Amp Decay": {"text": "1.50 s"}, "A Amp Sustain": {"text": "-inf dB"}, "A Amp Release": {"text": "1.00 s"}}
```

거친 사각파 베이스. 사각파에 MS2 로우패스를 걸고 전체 드라이브로 찌그러뜨린 뒤 리미터로 레벨을 잡는다.

```json
{"B On": 0, "8": {"norm": 1}, "A Octave": -1, "A Filter Type": {"item": "LP 12dB MS2"}, "A Filter Freq": {"text": "500 Hz"}, "16": {"norm": 0.4}, "Drive": {"text": "40 %"}, "Limiter On": 1, "Volume": {"db": -9}}
```

## 한계
- 변조 매트릭스는 LOM 파라미터가 아니다. 엔벨로프로 컷오프를 여는 플럭, LFO로 흔드는 소리, 벨로시티로 밝기를 바꾸는 소리는 파라미터만으로 만들 수 없다. 사용자가 매트릭스에서 잇거나, 그렇게 만들어진 프리셋을 `browser_search`로 찾아 싣는다. 컷오프를 시간에 따라 움직이려면 `set_automation`으로 `A Filter Freq`의 클립 엔벨로프를 쓴다.
- Mono와 Poly, 보이스 수, Stacked Voices도 LOM 파라미터가 아니다. 장치 객체에 이 기능들의 속성이 있는지는 Live에서 확인하지 않았다. `lom_describe`에 속성이 나오면 `lom_set`으로 쓸 수 있다.
- 노브의 이름이 종류를 따라 바뀌는 것은 Live 12.4.17에서 확인했다. 노브의 소리는 확인하지 않았다. 종류를 바꾼 뒤에는 `get_device`로 이름과 값을 다시 읽고, 소리는 사용자가 확인한다.
- 카탈로그와 매뉴얼이 다른 곳이 있다. 오실레이터 종류는 카탈로그에 25개, 매뉴얼에 24개다. LFO 1 FX 항목은 None을 넣어 19개이고 매뉴얼은 18개라고 한다. 매뉴얼의 스케일 인식 오실레이터 목록에는 Chord가 없지만 카탈로그의 항목에는 (♭♯)가 붙어 있다. `Engine B Delay`는 매뉴얼에 없다. 이 문서는 카탈로그를 따랐다.
- 프리셋이 랙으로 실리면 Meld는 체인 안에 있다.
