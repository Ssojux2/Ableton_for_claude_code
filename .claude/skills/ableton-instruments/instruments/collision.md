# Collision

## 식별
- 키: `Collision`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 140개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.2 Collision, https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
타악기를 흉내 내는 물리 모델이다. 말렛과 노이즈가 두드리는 소리를 만들고, 레조네이터 두 개가 그 소리를 받아 울린다. 음색은 대부분 레조네이터가 정한다. 말렛과 노이즈를 둘 다 끄거나 레조네이터를 둘 다 끄면 소리가 나지 않는다. `Structure`가 `1 > 2`면 직렬이다. 말렛과 노이즈가 레조네이터 1을 두드리고, 레조네이터 1의 출력이 모노로 합쳐져 레조네이터 2로 들어간다. 레조네이터 1은 자기 믹서로도 나간다. `1 + 2`면 병렬이다. 말렛과 노이즈의 합이 두 레조네이터에 똑같이 들어간다. 레조네이터마다 음량과 팬이 있고, 그 합이 `Volume`을 지나 나간다. 악기 전체에 거는 음량 엔벨로프와 필터는 없다. 필터와 엔벨로프는 노이즈에만 있다. LFO 두 개와 피치 벤드, 모드 휠, 압력, 슬라이드는 고른 대상을 움직인다. 처음 실으면 말렛과 레조네이터 1(Beam)만 켜져 있고, 노이즈, 레조네이터 2, LFO는 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~6 dB, raw 0.5가 -6 dB, 처음 -0.1 dB) | 악기 전체의 출력 |
| 레조네이터 연결 방식 | `Structure` | 1 > 2, 1 + 2 (처음 1 > 2) | `1 > 2`는 직렬, `1 + 2`는 병렬이다 |
| 동시 발음 수 | `Voices` | Mono, 2, 4, 6, 8, 10, 12, 14, 16 (처음 4) | 한꺼번에 울릴 수 있는 음의 수. Operator나 Drift와 달리 LOM 파라미터라서 `set_device`로 바꿀 수 있다 |
| 울리는 음을 다시 치기 | `Retrig On` | Off/On | 켜면 이미 울리는 음을 다시 칠 때 보이스를 더 쓰지 않고 그 음을 다시 시작한다. CPU를 아낀다 |
| 피치 벤드 폭 | `PB Range`, `Note PB Range` | 0~24 st (처음 5 st), 0~48 st (처음 표시 48 st) | `PB Range`는 피치 벤드가 음정을 움직이는 폭, `Note PB Range`는 MPE의 음별 피치 벤드 폭으로 짐작한다 [미검증] |
| 말렛 켜기 | `Mallet On/Off` | Off/On (처음 On) | 말렛을 켜고 끈다 |
| 말렛 음량 | `Mallet Volume` | 0~1 (-60 dB~0 dB, 처음 -30 dB) | 말렛이 레조네이터를 두드리는 세기 |
| 말렛의 단단함 | `Mallet Stiffness` | 0~1 (0~100 %) | 낮으면 부드러운 말렛이다. 타격이 길고 흐릿하며 고역이 적다. 높이면 타격이 짧아지고 고역이 는다 |
| 말렛에 섞는 노이즈 | `Mallet Noise Amount`, `Mallet Noise Color` | 0~1 (0~100 %) | Amount는 타격에 섞이는 노이즈의 양이다. Color는 그 노이즈의 주파수이고, 높이면 저역이 준다. Amount가 0이면 Color는 듣지 않는다 |
| 벨로시티·음높이로 말렛 바꾸기 | `Mallet Volume < Vel`, `Mallet Stiffness < Vel`, `Mallet Noise Amount < Vel`, `Mallet Volume < Key`, `Mallet Stiffness < Key`, `Mallet Noise Amount < Key` | Vel -5~5 (-100~100 %), Key -2~2 (-200~200 %) | 세게 칠수록, 높은 음일수록 값이 바뀌는 정도. 처음에는 모두 0 %다 |
| 노이즈 켜기 | `Noise On/Off` | Off/On (처음 Off) | 노이즈를 켜고 끈다. 말렛 대신 쓰거나 함께 쓴다 |
| 노이즈 음량 | `Noise Volume` | 0~1 (-60 dB~0 dB, 처음 -30 dB) | 노이즈가 레조네이터를 두드리는 세기 |
| 노이즈 필터 종류 | `Noise Filter Type` | LP, HP, BP, LP+HP | 노이즈에 거는 필터의 모양 |
| 노이즈 필터 컷오프 | `Noise Filter Freq` | 0~1 (50 Hz~18 kHz, 처음 949 Hz) | 노이즈 필터의 컷오프나 가운데 주파수 |
| 노이즈 필터 레조넌스 | `Noise Filter Q` | 0~1 (표시 0.20~3.00) | LP, HP, BP에서는 레조넌스다. LP+HP에서는 대역의 폭이다 |
| 엔벨로프로 컷오프 움직이기 | `Noise Freq < Env` | -5~5 (-100~100 %) | 노이즈 엔벨로프가 컷오프를 움직이는 양. 처음 0 %다 |
| 벨로시티·음높이로 노이즈 바꾸기 | `Noise Freq < Vel`, `Noise Freq < Key`, `Noise Volume < Vel`, `Noise Volume < Key` | `Noise Freq < Vel`만 -8~8 (-100~100 %), 나머지 Vel -5~5 (-100~100 %), Key -2~2 (-200~200 %) | 벨로시티와 음높이가 컷오프와 음량을 바꾸는 정도 |
| 노이즈 엔벨로프 | `Noise Attack`, `Noise Decay`, `Noise Sustain`, `Noise Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (2 ms~60 s), Sustain 0~1 (표시 0~100) | 노이즈의 어택, 디케이, 유지 레벨, 릴리스. 처음에는 Decay 16 ms, Sustain 0이라서 짧게 튀는 소리만 난다 |
| 레조네이터 켜기 | `Res 1 On/Off`, `Res 2 On/Off` | Off/On (처음 1은 On, 2는 Off) | 레조네이터를 켜고 끈다 |
| 레조네이터 종류 | `Res 1 Type`, `Res 2 Type` | Beam, Marimba, String, Membrane, Plate, Pipe, Tube | 울리는 물체. Beam은 막대, Marimba는 마림바 건반의 배음을 낸 막대, String은 현, Membrane은 네모난 북 가죽, Plate는 네모난 판, Pipe는 한쪽이 열리고 반대쪽을 Opening으로 여닫는 관, Tube는 양쪽이 막힌 관이다 |
| 계산 품질 | `Res 1 Quality`, `Res 2 Quality` | Eco, Low, Med, High (처음 Med) | 계산하는 배음의 수. 낮추면 CPU를 덜 쓴다. Pipe와 Tube에는 이 설정이 없다 |
| 음정 | `Res 1 Tune`, `Res 2 Tune`, `Res 1 Fine Tune`, `Res 2 Fine Tune` | Tune -48~48 st, Fine Tune -50~50 ct | 레조네이터의 음정을 반음과 센트로 옮긴다 |
| 건반을 따라가는 정도 | `Res 1 Tune < Key`, `Res 2 Tune < Key` | -2~2 (-200~200 %, 처음 100 %) | 100 %면 보통 음계다. 200 %면 반음마다 온음씩 움직인다. 0 %면 모든 건반이 같은 음이다. 음수면 높은 건반일수록 낮아진다 |
| 피치 엔벨로프 | `Res 1 Pitch Env.`, `Res 2 Pitch Env.`, `Res 1 Pitch Env. Time`, `Res 2 Pitch Env. Time`, `Res 1 Pitch Env. < Vel`, `Res 2 Pitch Env. < Vel` | Pitch Env. -1~1 (-100~100 %), Time 0~1 (1 ms~10 s, raw 0.5가 100 ms), Vel -5~5 (-100~100 %) | 음이 시작할 때의 음정을 옮겨 두고 Time 동안 제 음정으로 미끄러진다. Vel은 벨로시티가 시작 음정을 바꾸는 정도다 |
| 울림의 길이 | `Res 1 Decay`, `Res 2 Decay` | 0~1 (50 ms~35 s, raw 0.5가 1.32 s) | 레조네이터 안의 감쇠. 음이 얼마나 오래 울리는지 정한다 |
| 건반을 뗄 때 울림 끊기 | `Res 1 Off Decay`, `Res 2 Off Decay` | 0~1 (0~100 %, 처음 0 %) | 매뉴얼의 Note Off다. 0 %면 Note Off를 무시하고 Decay만큼 울린다. 100 %면 건반을 떼자마자 끊긴다 |
| 벨로시티·음높이로 울림 길이 바꾸기 | `Res 1 Decay < Vel`, `Res 2 Decay < Vel`, `Res 1 Decay < Key`, `Res 2 Decay < Key` | Vel -5~5 (-100~100 %), Key -2~2 (-200~200 %) | 세게 칠수록, 높은 음일수록 Decay가 바뀌는 정도 |
| 재질 | `Res 1 Material`, `Res 2 Material` | -1~1 (표시 -100~100) | 주파수에 따라 감쇠가 달라지는 정도. 낮으면 고역이 먼저 사라져 나무, 고무, 나일론 같다. 높으면 고역이 오래 남아 유리, 금속 같다. Pipe와 Tube에서는 쓰지 않는다 |
| 관의 반지름 | `Res 1 Radius`, `Res 2 Radius` | 0~1 (0~100 %) | Pipe와 Tube에서만 Material 대신 쓴다. 키우면 울림이 길어지고 고역이 오래 남는다. 아주 크면 음정도 바뀐다 |
| 벨로시티·음높이로 재질·반지름 바꾸기 | `Res 1 Material < Vel`, `Res 2 Material < Vel`, `Res 1 Material < Key`, `Res 2 Material < Key`, `Res 1 Radius < Vel`, `Res 2 Radius < Vel`, `Res 1 Radius < Key`, `Res 2 Radius < Key` | Vel -5~5 (-100~100 %), Key -2~2 (-200~200 %) | 벨로시티와 음높이가 Material이나 Radius를 바꾸는 정도 |
| 가로세로 비율 | `Res 1 Ratio`, `Res 2 Ratio` | 0~1 (0~100 %) | Membrane과 Plate에서만 쓴다. 물체의 가로와 세로 크기의 비율이다 |
| 밝기 | `Res 1 Brightness`, `Res 2 Brightness` | -1~1 (-100~100 %) | 높이면 높은 주파수 성분이 커진다. Pipe와 Tube에서는 쓰지 않는다 |
| 배음의 간격 | `Res 1 Inharmonics`, `Res 2 Inharmonics`, `Res 1 Inharmonics < Vel`, `Res 2 Inharmonics < Vel` | -1~1 (-100~100 %), Vel -5~5 (-100~100 %) | 배음의 음정을 옮긴다. 음수면 배음이 아래로 모이고, 양수면 위로 벌어진다. Pipe와 Tube에서는 쓰지 않는다 |
| 관의 열림 | `Res 1 Opening`, `Res 2 Opening`, `Res 1 Opening < Vel`, `Res 2 Opening < Vel` | 0~1 (0~100 %, 처음 100 %), Vel -5~5 (-100~100 %) | Pipe에서만 쓴다. 0 %면 한쪽이 막힌 관, 100 %면 양쪽이 열린 관이다 |
| 두드리는 위치 | `Res 1 Hit`, `Res 2 Hit`, `Res 1 Hit < Random`, `Res 2 Hit < Random` | 0~1 (0~100 %, Hit은 처음 50 %) | 0 %면 물체의 가운데를, 높일수록 가장자리를 두드린다. Random은 음마다 위치를 무작위로 흔든다. Pipe와 Tube에서는 쓰지 않는다 |
| 소리를 듣는 위치 | `Res 1 Listening L`, `Res 1 Listening R`, `Res 2 Listening L`, `Res 2 Listening R` | 0~1 (0~100 %, 처음 L 10 %, R 90 %) | 매뉴얼의 Pos. L과 Pos. R이다. 왼쪽과 오른쪽 출력이 진동을 재는 지점이다. 0 %는 가운데, 높일수록 가장자리다. Pipe와 Tube에서는 쓰지 않는다 |
| 두드리는 소리 섞기 | `Res 1 Bleed`, `Res 2 Bleed` | 0~1 (0~100 %) | 말렛과 노이즈의 원래 소리를 울린 소리에 섞는다. 음정이나 Quality가 낮아 고역이 죽을 때 되살린다 |
| 레조네이터 팬 | `Res 1 Pan`, `Res 2 Pan`, `Res 1 Pan < Key`, `Res 2 Pan < Key` | Pan -1~1 (50L~50R), Key -1~1 (-500~500 %) | 좌우 위치와, 음높이가 팬을 바꾸는 정도 |
| 레조네이터 음량 | `Res 1 Volume`, `Res 2 Volume` | 0~1 (-inf dB~6 dB, raw 0.5가 -6 dB, 처음 -6 dB) | 매뉴얼의 Gain이다. 레조네이터 하나의 출력 |
| LFO 켜기 | `LFO 1 On`, `LFO 2 On` | Off/On (처음 Off) | LFO를 켜고 끈다 |
| LFO 파형 | `LFO 1 Wave`, `LFO 2 Wave` | Sine, Square, Triangle, SawUp, SawDown, Sample & Hold, Random Ramp | Sample & Hold는 무작위 값으로 계단처럼 뛴다. Random Ramp는 무작위 값 사이를 부드럽게 잇는다 |
| LFO 속도 단위 | `LFO 1 Sync`, `LFO 2 Sync` | Free, Sync | Free면 Hz, Sync면 박자에 맞춘다 |
| LFO 속도 | `LFO 1 Freq`, `LFO 2 Freq`, `LFO 1 Synced`, `LFO 2 Synced` | Freq 0~1 (0~10 Hz, raw 0.5가 0.3 Hz, 0.75가 1.8 Hz), Synced 0~21 (8~1/64, 처음 표시 2) | Free면 Freq만, Sync면 Synced만 듣는다 |
| 음높이에 따른 LFO 속도 | `LFO 1 Rate < Key`, `LFO 2 Rate < Key` | -2~2 (-200~200 %) | 높은 음일수록 LFO가 빨라지는 정도 |
| 음마다 LFO 다시 시작 | `LFO 1 Retrig On`, `LFO 2 Retrig On`, `LFO 1 Offset`, `LFO 2 Offset` | Off/On (처음 On), 0~360° | Retrig On을 켜면 음마다 LFO가 Offset의 위상에서 다시 시작한다 |
| LFO 깊이 | `LFO 1 Amount`, `LFO 2 Amount`, `LFO 1 Depth < Vel`, `LFO 2 Depth < Vel` | 0~1 (0~100 %, 처음 50 %), Vel -5~5 (-100~100 %) | LFO 전체의 세기이고 아래 두 대상의 양에 곱해진다. Vel은 벨로시티가 깊이를 바꾸는 정도다 |
| LFO의 대상 | `LFO 1 Dest A`, `LFO 1 Dest B`, `LFO 2 Dest A`, `LFO 2 Dest B` | 17개 항목 (처음 No Destination) | LFO마다 대상이 둘이다. 항목은 No Destination, Mallet Stiffness, Noise Freq, Noise Volume, Res 1 Pitch, Res 1 Hit, Res 1 Pan, Res 1 Pipe Opening, Res 2 Input, Res 2 Pitch, Res 2 Hit, Res 2 Pan, Res 2 Pipe Opening, Volume과 LFO 항목이다. LFO 1에는 LFO 1 Frequency, LFO 2 Frequency, LFO 2 Amount가, LFO 2에는 LFO 1 Frequency, LFO 1 Amount, LFO 2 Frequency가 있다 |
| LFO가 대상에 가는 양 | `LFO 1 Amt A`, `LFO 1 Amt B`, `LFO 2 Amt A`, `LFO 2 Amt B` | -5~5 (-100~100 %, 처음 50 %) | 대상마다 가는 양. LFO의 Amount에 곱해진다 |
| 피치 벤드의 대상 | `PB Dest A`, `PB Amt A` | 18개 항목 (처음 No Destination), -5~5 (-100~100 %, 처음 50 %) | 피치 벤드를 보낼 대상 하나와 그 양. 항목은 LFO의 대상 목록에 LFO 1 Frequency, LFO 1 Amount, LFO 2 Frequency, LFO 2 Amount가 모두 있는 것이다 |
| 모드 휠·압력·슬라이드의 대상 | `MW Dest A`, `MW Dest B`, `Press Dest A`, `Press Dest B`, `Slide Dest A`, `Slide Dest B` | 18개 항목 (처음 No Destination) | 모드 휠, 애프터터치와 MPE 압력, MPE 슬라이드마다 대상이 둘이다. 항목은 `PB Dest A`와 같다 |
| 모드 휠·압력·슬라이드의 양 | `MW Amt A`, `MW Amt B`, `Press Amt A`, `Press Amt B`, `Slide Amt A`, `Slide Amt B` | -5~5 (-100~100 %, 처음 50 %) | 대상마다 가는 양 |
| 레조네이터 설정 복사 | 없음 | - | 장치 화면의 1 → 2, 2 → 1 버튼이다. `set_device`로 할 때는 `Res 1 …`의 값을 읽어 같은 이름의 `Res 2 …`에 쓴다 |
| X-Y 화면 | 없음 | - | 마우스로 Decay와 Material(또는 Radius)을 함께 움직이는 화면이다. `Res 1 Decay`와 `Res 1 Material`을 직접 쓰면 된다 |

## 헷갈리는 이름
- 음의 길이는 엔벨로프가 아니라 `Res 1 Decay`가 정한다. 악기 전체의 음량 엔벨로프가 없다. 처음에는 `Res 1 Off Decay`가 0 %라서 MIDI 노트를 짧게 해도 Decay만큼 끝까지 울린다. "릴리스를 짧게"나 "건반을 떼면 끊기게"는 `Res 1 Off Decay`를 올린다. 레조네이터 2를 켰으면 `Res 2 Off Decay`도 같이 올린다.
- Decay가 셋이다. `Res 1 Decay`는 울림의 길이다. `Res 1 Off Decay`는 시간이 아니라 Note Off가 울림을 끊는 정도(%)다. `Noise Decay`는 노이즈 엔벨로프의 디케이라서 두드리는 소리에만 걸린다.
- "어택을 느리게"에 맞는 음량 어택이 없다. `Noise Attack`은 노이즈가 커지는 시간일 뿐이다. 느리게 차오르는 소리는 `Mallet On/Off`를 끄고 `Noise On/Off`를 켠 뒤 `Noise Attack`을 늘려 만든다. 말렛의 타격이 날카로운 정도는 `Mallet Stiffness`다.
- 컷오프는 `Noise Filter Freq` 하나뿐이고 노이즈에만 걸린다. 다른 악기의 `Filter Freq`처럼 소리 전체를 어둡게 하지 않는다. 처음에는 `Noise On/Off`가 Off라서 노이즈의 필터와 엔벨로프를 바꿔도 소리가 변하지 않는다. 레조넌스는 `Noise Filter Q`다.
- "밝게, 어둡게"는 레조네이터에서 한다. `Res 1 Material`은 고역이 얼마나 오래 남는지를 바꾼다. `Res 1 Brightness`는 고역 성분의 크기를 바꾼다. `Res 1 Inharmonics`는 밝기가 아니라 배음의 간격이라서, 움직이면 배음끼리의 음정이 달라진다. 타격 순간의 밝기는 `Mallet Stiffness`다.
- 노이즈가 두 군데에 있다. `Mallet Noise Amount`와 `Mallet Noise Color`는 말렛의 타격에 섞는 노이즈다. `Noise Volume`과 나머지 `Noise …`는 따로 켜는 노이즈 섹션이다. 필터와 엔벨로프는 노이즈 섹션에만 걸린다.
- 음량이 넷이다. 소리가 작으면 `Volume`을 쓴다. `Res 1 Volume`은 레조네이터 하나의 출력이라서 두 레조네이터의 비율을 맞출 때 쓴다. `Mallet Volume`과 `Noise Volume`은 레조네이터를 두드리는 세기다.
- 전체를 옮기는 Transpose가 없다. "한 옥타브 올려"는 `Res 1 Tune`과 `Res 2 Tune`을 같이 12씩 옮긴다. 디튠은 `Res 2 On/Off`를 켜고 `Res 2 Fine Tune`으로 두 레조네이터를 어긋나게 해서 만든다 [미검증]. `Res 1 Tune < Key`는 음정 옮기기가 아니다. 100 %가 보통 음계이고 0 %로 두면 모든 건반이 같은 음을 낸다.
- 레조네이터 종류에 따라 듣지 않는 파라미터가 있다. Pipe와 Tube는 Material 대신 Radius를 쓰고 Quality, Brightness, Inharmonics, Hit, Listening L·R을 쓰지 않는다. Ratio는 Membrane과 Plate에서만, Opening은 Pipe에서만 듣는다.
- 스위치와 대상을 먼저 본다. `Res 2 …`는 `Res 2 On/Off`를 켜야 듣는다. `Structure`도 레조네이터 2가 꺼져 있으면 바꿔도 차이가 없을 것으로 본다 [미검증]. LFO는 `LFO 1 On`을 켜고 `LFO 1 Dest A`를 골라야 움직인다. 세기는 `LFO 1 Amount`와 `LFO 1 Amt A`의 곱이다. Dest의 항목 글자는 파라미터 이름과 다르다(`Res 1 Pitch`, `Res 1 Pipe Opening`, `Noise Freq`, `LFO 1 Frequency`). `Retrig On`은 보이스를, `LFO 1 Retrig On`은 LFO를 다시 시작한다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름). 옛 이름이 거부되지 않고 비슷한 이름에 들어갈 수 있다. `LFO 1 Rate`를 쓰면 `LFO 1 Rate < Key`가, `LFO 1 Depth`를 쓰면 `LFO 1 Depth < Vel`이 바뀐다 [미검증].

- `Retrigger` → `Retrig On`
- `LFO 1 On/Off` → `LFO 1 On`
- `LFO 1 Shape` → `LFO 1 Wave`
- `LFO 1 Retrigger` → `LFO 1 Retrig On`
- `LFO 1 Rate` → `LFO 1 Freq`
- `LFO 1 Sync Rate` → `LFO 1 Synced`
- `LFO 1 Depth` → `LFO 1 Amount`
- `LFO 2 On/Off` → `LFO 2 On`
- `LFO 2 Shape` → `LFO 2 Wave`
- `LFO 2 Retrigger` → `LFO 2 Retrig On`
- `LFO 2 Rate` → `LFO 2 Freq`
- `LFO 2 Sync Rate` → `LFO 2 Synced`
- `LFO 2 Depth` → `LFO 2 Amount`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. `< Vel`, `< Key`, Amt 파라미터는 raw 범위가 %와 다르므로 `text`로 쓴다.

마림바. 말렛이 나무 막대를 두드리고 그 울림을 관이 받는 직렬 구조다.

```json
{"Res 1 Type": {"item": "Marimba"}, "Res 1 Material": -0.4, "Res 1 Decay": {"text": "900 ms"}, "Mallet Stiffness": {"text": "40 %"}, "Res 2 On/Off": 1, "Res 2 Type": {"item": "Tube"}, "Res 2 Decay": {"text": "500 ms"}, "Res 2 Volume": {"db": -12}, "Volume": {"db": -6}}
```

금속 벨. 단단한 말렛으로 막대를 두드리고 고역이 오래 남게 한다.

```json
{"Res 1 Material": 0.6, "Res 1 Decay": {"text": "4 s"}, "Res 1 Brightness": {"text": "30 %"}, "Res 1 Tune": 12, "Mallet Stiffness": {"text": "85 %"}, "Volume": {"db": -9}}
```

북. Membrane을 낮게 조율하고 피치 엔벨로프로 타격 순간에만 음정을 올린다.

```json
{"Res 1 Type": {"item": "Membrane"}, "Res 1 Tune": -12, "Res 1 Decay": {"text": "400 ms"}, "Res 1 Material": -0.3, "Res 1 Hit": {"text": "20 %"}, "Res 1 Pitch Env.": {"text": "30 %"}, "Res 1 Pitch Env. Time": {"text": "80 ms"}, "Mallet Noise Amount": {"text": "70 %"}, "Mallet Volume < Vel": {"text": "50 %"}, "Volume": {"db": -6}}
```

문지르는 소리. 말렛을 끄고 노이즈를 느린 엔벨로프로 넣어 금속 막대를 활로 켜듯 울린다. 건반을 떼면 울림이 조금 빨리 줄게 한다.

```json
{"Mallet On/Off": 0, "Noise On/Off": 1, "Noise Volume": {"db": -24}, "Noise Filter Type": {"item": "BP"}, "Noise Filter Freq": {"text": "2 kHz"}, "Noise Attack": {"text": "1 s"}, "Noise Sustain": 0.8, "Noise Release": {"text": "1.5 s"}, "Res 1 Material": 0.5, "Res 1 Decay": {"text": "3 s"}, "Res 1 Off Decay": {"text": "30 %"}, "Volume": {"db": -12}}
```

## 한계
- 악기 전체의 음량 엔벨로프, 필터, 옮기기, 이펙트가 없다. 리버브나 전체 필터가 필요하면 뒤에 오디오 이펙트를 싣는다.
- 물리 모델이라서 값의 조합에 따라 음량이 크게 뛸 수 있다. 레조네이터 값을 크게 바꿀 때는 `Volume`을 먼저 낮추고, 바꾼 뒤 미터를 본다.
- 매뉴얼은 피치 벤드도 대상이 둘이라고 하지만 파라미터는 `PB Dest A`뿐이다. 다른 하나는 음정으로 고정된 것으로 짐작한다 [미검증]. `PB Range`와 `Note PB Range`는 매뉴얼에 설명이 없다.
- Dest 항목 `Res 2 Input`은 매뉴얼에 설명이 없다. 레조네이터 2로 들어가는 신호의 크기로 짐작한다 [미검증].
- 직렬에서 레조네이터 하나만 켰을 때의 신호 흐름은 매뉴얼에 없다. Live에서 확인하지 않았다.
- 프리셋은 `browser_search`와 `load_browser_item`으로 싣는다. 프리셋이 랙으로 실리면 Collision은 체인 안에 있다.
