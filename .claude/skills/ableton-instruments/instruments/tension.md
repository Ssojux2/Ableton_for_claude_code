# Tension

## 식별
- 키: `StringStudio`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 108개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.12 Tension(32.12.1~32.12.4), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 장치가 실리는 것, 파라미터 목록, 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
현악기를 계산으로 흉내 내는 물리 모델이다. 샘플이나 웨이브테이블을 쓰지 않는다. 익사이터(활, 해머, 피크)가 현을 울린다. 터미네이션은 손가락과 프렛이 현을 누르는 부분이다. 댐퍼는 현에 닿아 울림을 줄인다. 픽업은 현의 한 지점에서 진동을 읽는다. 현의 소리는 필터를 지나 바디로 가고, 바디가 울림을 더한 뒤 `Volume`으로 나간다. 필터는 현과 바디 사이에 있다. 필터 엔벨로프와 LFO는 필터만 움직인다. 음정을 흔드는 것은 비브라토 영역이다. 음량 엔벨로프는 없다. 음의 길이는 현의 디케이와 댐퍼가 정한다. 영역들은 서로 물려 있어서 한 값을 바꾸면 다른 영역의 결과도 달라진다. 처음 실으면 익사이터는 Plectrum이고 익사이터와 필터만 켜져 있다. 필터는 Low-pass 24dB/oct에 컷오프 22.0 kHz라서 거의 열려 있다. 댐퍼, 터미네이션, 픽업, 바디, 비브라토, 필터 엔벨로프, LFO, 유니즌, 포르타멘토는 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 장치 출력 음량 | `Volume` | 0~1 (-inf dB~6 dB, 처음 0.0 dB) | 악기 전체의 출력 |
| 옥타브·반음 옮기기 | `Octave`, `Semitone` | -3~3 (옥타브), -12~12 st | 악기 전체의 음정을 옮긴다. `Octave`는 정수로 쓴다 |
| 미세 조율 | `Fine Tune` | 0~1 (-0.50~0.50, raw 0.5가 0.00) | 장치 화면의 Detune이다. 악기 전체를 위아래로 50센트까지 옮긴다 |
| 동시 발음 수 | `Voices` | Mono, 2, 4, 8, 12, 16, 20, 24, 28, 32 (처음 12) | 한 번에 울리는 음의 수 |
| 보이스가 모자랄 때 남길 음 | `Key Priority` | High, Low, Last | High는 높은 음을, Low는 낮은 음을, Last는 나중에 친 음을 남긴다 |
| 스트레치 조율 | `Stretch` | 0~1 (-100~100 %, raw 0.5가 0 %) | 양수면 높은 음은 더 높게, 낮은 음은 더 낮게 조율한다. 피아노 조율을 흉내 낸다 |
| 음마다 조율 어긋남 | `Error` | 0~1 (0~100 %) | 음마다 무작위로 음정이 어긋나는 정도 |
| 피치 벤드 폭 | `PB Range`, `Note PB Range` | 0~12 (반음, 처음 2), 0~48 st (처음 48) | 앞은 전체 피치 벤드의 폭, 뒤는 MPE의 음별 피치 벤드의 폭 |
| 유니즌 | `Unison On/Off`, `Unison Voices`, `Uni Detune`, `Uni Delay` | Off/On, 2 또는 4, 0~1 (0~100 %, 처음 0 %), 0~1 (0~100 ms, raw 0.5가 14 ms) | 음마다 보이스를 2개나 4개 겹친다. Detune은 겹친 보이스끼리 어긋나는 정도, Delay는 겹친 보이스가 늦게 시작하는 시간이다 |
| 포르타멘토 | `Porta On/Off`, `Porta Time`, `Porta Legato`, `Porta Prop` | Off/On, 0~1 (0~100 %), Off/On, Off/On | 음과 음 사이를 미끄러지게 잇는다. Legato를 켜면 겹쳐 친 음에서만 미끄러진다. Prop을 켜면 음정 차이가 클수록 오래 걸린다 |
| 비브라토 켜기, 속도, 깊이 | `Vibrato On/Off`, `Vib Speed`, `Vib Amount` | Off/On, 0~1 (0.2~10 Hz), 0~1 (0~100 %) | 현의 음정을 주기적으로 흔든다. `Vib Speed`는 장치 화면의 Rate다 |
| 비브라토가 시작하는 시간 | `Vib Delay`, `Vib Fade-In` | 0~1 (0 ms~5.00 s, raw 0.5가 509 ms) | Delay는 음이 시작한 뒤 비브라토가 시작할 때까지의 시간이다. Fade-In은 깊이가 다 차오를 때까지의 시간이고 장치 화면의 Attack이다 |
| 비브라토의 모드 휠과 무작위 | `Vib < ModWh`, `Vib Error` | 0~1 (0~100 %) | 모드 휠이 비브라토를 깊게 하는 정도(`Vib Amount`에 대한 비율), 그리고 속도·깊이·시간이 무작위로 달라지는 정도 |
| 익사이터 켜기 | `Exc On/Off` | Off/On (처음 On) | 끄면 현을 울리는 것은 댐퍼뿐이다. 댐퍼도 꺼져 있으면 소리가 나지 않는다 |
| 익사이터 종류 | `Exciter Type` | Bow, Hammer, Hammer (bouncing), Plectrum (처음 Plectrum) | Bow는 활이라서 누르고 있는 동안 계속 울린다. Hammer는 아래에서 한 번 치고 떨어진다. Hammer (bouncing)은 위에서 떨어져 여러 번 튈 수 있다. Plectrum은 피크로 뜯는다 |
| 익사이터의 첫째 노브 | `Exc Protrusion` | 0~1 (0~100 %, 처음 50 %) | 인덱스 34다. 이름과 뜻이 `Exciter Type`을 따라 바뀐다. Bow면 `Exc Force`(활이 현을 누르는 힘, 올리면 거칠어진다), Hammer 두 종류면 `Exc Mass`(해머의 무게), Plectrum이면 `Exc Protrusion`(피크가 현 밑으로 들어간 정도, 낮추면 소리가 가늘어진다)이다. 이름 대신 인덱스를 키로 쓴다 |
| 익사이터의 둘째 노브 | `Exc Stiffness` | 0~1 (0~100 %, 처음 50 %) | 인덱스 37이다. Bow면 이름이 `Exc Friction`(활과 현의 마찰, 올리면 대개 소리가 빨리 난다)으로 바뀐다. Hammer 두 종류와 Plectrum에서는 `Exc Stiffness` 그대로다. 해머 표면이나 피크의 단단함이다. 이름 대신 인덱스를 키로 쓴다 |
| 익사이터의 속도 | `Exc Velocity` | 0~1 (0~100 %) | 익사이터가 현을 울리는 속도. MIDI 벨로시티가 아니다 |
| 익사이터의 위치 | `E Pos` | 0~1 (0~50 %, raw 0.5가 25 %) | 익사이터가 현에 닿는 지점. 0 %는 현의 끝, 50 %는 현의 한가운데다 |
| 익사이터 위치 고정 | `E Pos Abs` | Off/On | 장치 화면의 Fix. Pos로 본다. 켜면 현의 길이가 바뀌어도 닿는 지점이 그대로다. 기타는 켜고 피아노는 끄는 쪽이 맞다 [미검증] |
| 익사이터의 댐핑 | `Exc Damping` | 0~1 (0~100 %) | 부딪친 힘을 익사이터가 도로 흡수하는 정도. Hammer (bouncing)에서는 올리면 현에 닿는 시간이 짧아져 대개 더 크고 밝아진다. Bow에서는 쓸 수 없다 |
| 음높이·벨로시티로 두 노브 바꾸기 | `Exc Prot < Key`, `Exc Prot < Vel`, `Exc Stiff < Key`, `Exc Stiff < Vel` | -1~1 (-16.00~16.00, raw 0.5가 1.29) | 인덱스 35, 36, 38, 39다. 음높이나 MIDI 벨로시티가 첫째 노브와 둘째 노브를 바꾸는 정도. 이름이 `Exciter Type`을 따라 바뀐다. Bow면 `Exc Force < Key`, `Exc Force < Vel`, `Exc Fric < Key`, `Exc Fric < Vel`이다. Hammer 두 종류면 앞의 둘만 `Exc Mass < Key`, `Exc Mass < Vel`이 된다. 이름 대신 인덱스를 키로 쓴다. 단위와 방향은 매뉴얼에 없다 [미검증] |
| 음높이·벨로시티로 속도와 위치 바꾸기 | `Exc Vel < Key`, `Exc Vel < Vel`, `E Pos < Key`, `E Pos < Vel` | -1~1 (-16.00~16.00, raw 0.5가 1.29) | 음높이나 MIDI 벨로시티가 익사이터의 속도와 위치를 바꾸는 정도. 단위와 방향은 매뉴얼에 없다 [미검증] |
| 현의 디케이 | `String Decay`, `S Decay < Key` | 0~1 (0~100 %, 처음 100 %), -1~1 (-16.00~16.00, raw 0.5가 1.29) | 현의 울림이 사라질 때까지의 길이. 올리면 길어진다. 뒤의 것은 음높이가 길이를 바꾸는 정도다 |
| 건반을 뗀 뒤의 디케이 비율 | `S Decay Ratio` | 0~1 (0~100 %, 처음 50 %) | 0 %면 누르고 있을 때와 뗀 뒤의 디케이가 같다. 올리면 뗀 뒤의 울림만 짧아진다 |
| 현의 고역 | `Str Damping`, `S Damp < Key` | 0~1 (0~100 %), -1~1 (-16.00~16.00, raw 0.5가 1.29) | 올리면 고역 배음이 늘어 밝아진다. 이름과 달리 높은 값이 덜 막힌 소리다. 뒤의 것은 음높이가 이 값을 바꾸는 정도다 |
| 배음 어긋남 | `Str Inharmon` | 0~1 (0~100 %) | 올리면 높은 배음이 정수배에서 벗어난다. 굵은 현이나 금속성 소리에 쓴다 |
| 댐퍼 켜기 | `Damper On` | Off/On (처음 Off) | 댐퍼 영역을 켜고 끈다. 이름에 /Off가 없다 |
| 건반을 뗄 때만 댐퍼 대기 | `Damper Gated` | Off/On | 켜면 건반을 뗄 때 댐퍼가 현에 닿고 누를 때 떨어진다. 끄면 댐퍼가 늘 현에 닿아 있다 |
| 댐퍼의 무게와 단단함 | `Damper Mass`, `D Stiffness` | 0~1 (0~100 %) | Mass를 올리면 현이 빨리 멎는다. Stiffness는 낮으면 펠트, 높으면 금속 같은 재질이다. 둘 다 아주 높으면 음정이 바뀔 수 있다 |
| 댐퍼의 속도 | `D Velocity` | 0~1 (0~100 %) | 댐퍼가 현에 닿고 떨어지는 속도. `Damper Gated`가 On일 때만 듣는다. 아주 높으면 건반을 뗄 때 큰 소리가 난다 |
| 댐퍼의 위치 | `Damp Pos`, `D Pos Abs` | 0~1 (0~50 %, raw 0.5가 25 %), Off/On | 댐퍼가 현에 닿는 지점과 그 지점의 고정. 익사이터의 위치와 같은 뜻이다 |
| 댐퍼 기구의 댐핑 | `D Damping` | 0~1 (0~100 %) | 댐퍼가 진동을 흡수하는 정도. 낮으면 울림이 길다. 50 %를 넘으면 댐퍼가 현에서 튀어서 울림이 도로 길어질 수 있다 |
| 음높이·벨로시티로 댐퍼 바꾸기 | `D Mass < Key`, `D Stiff < Key`, `D Velo < Key`, `D Pos < Key`, `D Pos < Vel` | -1~1 (-16.00~16.00, raw 0.5가 1.29) | 음높이가 댐퍼의 무게, 단단함, 속도, 위치를 바꾸는 정도. `D Pos < Vel`은 매뉴얼에 없다. MIDI 벨로시티가 위치를 바꾸는 정도로 짐작한다 [미검증] |
| 터미네이션 켜기 | `Term On/Off` | Off/On (처음 Off) | 손가락과 프렛이 현을 누르는 모델을 켜고 끈다 |
| 손가락 | `Term Mass`, `Term Fng Stiff`, `T Mass < Key`, `T Mass < Vel` | 0~1 (0~100 %), 0~1 (0~100 %), -1~1 (-16.00~16.00, raw 0.5가 1.29) | `Term Mass`는 장치 화면의 Finger Mass로, 손가락이 현을 누르는 힘이다. `Term Fng Stiff`는 손가락의 단단함이다. 뒤의 둘은 음높이와 벨로시티가 누르는 힘을 바꾸는 정도다 |
| 프렛 | `Term Fret Stiff` | 0~1 (0~100 %) | 프렛의 단단함 |
| 픽업 | `Pickup On/Off`, `Pickup Pos` | Off/On (처음 Off), 0~1 (0~50 %, raw 0.5가 25 %) | 전기 기타나 전기 피아노의 픽업을 흉내 낸다. 위치가 낮으면 밝고 가늘고, 높으면 두껍다 |
| 바디 켜기 | `Body On/Off` | Off/On (처음 Off) | 악기의 몸통이 내는 울림을 켜고 끈다 |
| 바디의 종류와 크기 | `Body Type`, `Body Size` | Piano, Guitar, Violin, Generic / XS, S, M, L, XL | 몸통의 모델과 크기. 클수록 울림의 주파수가 낮아진다 |
| 바디의 디케이 | `Body Decay` | 0~1 (0~100 %) | 몸통의 울림이 남는 길이 |
| 현과 바디의 비율 | `Body Mix` | 0~1 (-100~100 %, raw 0.5가 0 %) | 장치 화면의 Str/Body다. 100 %면 바디를 지난 소리만 나고, -100 %면 바디를 건너뛴 현의 소리만 난다 |
| 바디의 저역·고역 깎기 | `Body Low-Cut`, `Body High-Cut` | 0~1 (0~100 %) | 몸통의 주파수 응답을 다듬는다. 올리면 더 깎이는 것으로 짐작한다 [미검증] |
| 필터 켜기 | `Filter On/Off` | Off/On (처음 On) | 필터 영역 전체를 켜고 끈다. 끄면 필터, 필터 엔벨로프, LFO가 모두 들리지 않는다 |
| 필터 종류 | `Filter Type` | Low-pass 12dB/oct, Low-pass 24dB/oct, Band-pass 6dB/oct, Band-pass 12dB/oct, Notch 2-pole, Notch 4-pole, High-pass 12dB/oct, High-pass 24dB/oct, Formant 6dB/oct, Formant 12dB/oct | 필터의 모양과 기울기. 처음은 Low-pass 24dB/oct다 |
| 필터 컷오프 | `Filter Freq` | 0~1 (30 Hz~22.0 kHz, raw 0.5가 834 Hz, 처음 22.0 kHz) | 필터가 걸리는 주파수 |
| 필터 레조넌스 | `Filter Reso` | 0~1 (0~100 %) | 컷오프 부근을 키운다. Formant 종류에서는 모음이 바뀐다 |
| 음높이로 필터 바꾸기 | `Freq < Key`, `Reso < Key` | -1~1 (-4.00~4.00, raw 0.5가 1.00) | 음높이가 컷오프와 레조넌스를 바꾸는 정도 |
| 필터 엔벨로프가 필터를 움직이는 양 | `Freq < Env`, `Reso < Env` | -1~1 (-16.00~16.00, raw 0.5가 1.00), -1~1 (-4.00~4.00, raw 0.5가 1.00) | 처음 0.00이다. `FEG On/Off`가 On이어야 듣는다 |
| LFO가 필터를 움직이는 양 | `Freq < LFO`, `Reso < LFO` | -1~1 (-4.00~4.00, raw 0.5가 1.00) | 처음 0.00이다. `LFO On/Off`가 On이어야 듣는다 |
| 필터 엔벨로프 켜기 | `FEG On/Off` | Off/On (처음 Off) | 필터 엔벨로프를 켜고 끈다 |
| 필터 엔벨로프 시간 | `FEG Attack`, `FEG Decay`, `FEG Release` | 0~1 (5 ms~15.0 s, raw 0.5가 283 ms) | 필터 엔벨로프의 어택, 디케이, 릴리스. 음량에는 이어져 있지 않다 |
| 필터 엔벨로프 유지 레벨 | `FEG Sustain` | 0~1 (0~100 %) | 디케이가 끝난 뒤 건반을 뗄 때까지 머무는 레벨 |
| 벨로시티로 필터 엔벨로프 바꾸기 | `FEG Att < Vel`, `FEG < Vel` | 0~1 (0.00~8.00) | `FEG Att < Vel`은 세게 칠수록 어택이 짧아지는 정도다. `FEG < Vel`은 세게 칠수록 유지 레벨이 올라가는 정도로 본다 [미검증] |
| LFO 켜기 | `LFO On/Off` | Off/On (처음 Off) | 필터용 LFO를 켜고 끈다 |
| LFO 파형 | `LFO Shape` | Sine, Tri, Rect, Random 1, Random 2 | Random 1은 계단처럼 값이 뛰고, Random 2는 값 사이를 부드럽게 잇는다 |
| LFO 속도 | `LFO Sync On`, `LFO Speed`, `LFO SyncRate` | Hertz 또는 Beat, 0~1 (0.1~17 Hz, raw 0.5가 0.9 Hz), 0~23 (4d~1/32t, 처음 1/4) | `LFO Sync On`이 Hertz면 `LFO Speed`가, Beat면 `LFO SyncRate`가 속도다. `LFO Speed`는 장치 화면의 Rate다 |
| LFO가 시작하는 시간 | `LFO Delay`, `LFO Fade In` | 0~1 (0 ms~5.00 s, raw 0.5가 1.01 s) | Delay는 음이 시작한 뒤 LFO가 시작할 때까지의 시간이다. Fade In은 깊이가 다 차오를 때까지의 시간이고 장치 화면의 Attack이다 |
| MPE 압력의 대상과 양 | `Press Dest A`, `Press Amt A`, `Press Dest B`, `Press Amt B` | 대상 13개 항목, 양 -1~1 (-100~100 %) | 압력이 움직일 대상 둘과 그 양. 항목은 None, Voice Volume, Vibrato Amount, Vibrato Speed, Unison Detune, String Inharmon., LFO Rate, F. Cutoff, F. Cut. LFO Depth, F. Cut. Env Depth, F. Q, F. Q LFO Depth, F. Q Env Depth다. 처음에 A는 String Inharmon.에 25 %다 |
| MPE 슬라이드의 대상과 양 | `Slide Dest A`, `Slide Amt A`, `Slide Dest B`, `Slide Amt B` | 압력과 같다 | 슬라이드가 움직일 대상 둘과 그 양. 처음에는 둘 다 None이다 |

## 헷갈리는 이름
- 음의 길이는 현과 댐퍼가 정한다. 음량 엔벨로프가 없다. `String Decay`가 울림의 길이다. `S Decay Ratio`는 건반을 뗀 뒤의 울림을 줄인다. 뗀 순간에 바로 멎게 하려면 `Damper On`과 `Damper Gated`를 켠다. `FEG Decay`와 `FEG Release`는 필터 컷오프만 움직이고 길이는 바꾸지 않는다. `Body Decay`는 몸통 울림의 길이다. Bow에서는 누르고 있는 동안 계속 울린다.
- "어택을 느리게"에 맞는 음량 어택은 없다. `FEG Attack`은 필터의 어택이다. `Vib Fade-In`과 `LFO Fade In`은 비브라토와 LFO가 차오르는 시간이다. Bow에서는 인덱스 37(`Exc Friction`)을 낮추면 소리가 늦게 나는 쪽으로 간다. 페이드 인이 필요하면 트랙 볼륨의 자동화를 쓴다.
- 컷오프는 `Filter Freq`다. Operator와 이름이 같다. 레조넌스와 스위치는 이름이 다르다. Tension은 `Filter Reso`, `Filter On/Off`이고 Operator는 `Filter Res`, `Filter On`이다. `Filter On/Off`가 Off면 `Filter Freq`를 바꿔도 소리가 변하지 않는다. 처음에는 On이지만 프리셋은 꺼 둔 것이 있으니 먼저 읽는다. `Str Damping`, `Pickup Pos`, `Body High-Cut`도 밝기를 바꾸지만 필터가 아니다.
- 필터 엔벨로프와 LFO는 스위치와 양이 둘 다 있어야 들린다. 엔벨로프는 `FEG On/Off`를 켜고 `Freq < Env`를 0.00에서 옮긴다. LFO는 `LFO On/Off`를 켜고 `Freq < LFO`를 옮긴다. `LFO`로 시작하는 파라미터는 필터만 움직인다. 음정을 흔들려면 `Vibrato On/Off`와 `Vib Amount`를 쓴다.
- `Exciter Type`을 바꾸면 이름이 바뀌는 파라미터가 여섯 있다. 인덱스 34~39이고 인덱스는 그대로다. 이 문서의 이름은 처음 종류(Plectrum)일 때의 것이다. 종류를 바꾼 뒤에 `Exc Protrusion`을 쓰면 거부되거나 비슷한 이름의 다른 파라미터에 들어갈 수 있다. 인덱스를 키로 쓰고, 쓰기 전후에 `get_device`의 이름을 본다. 쓴 뒤에 이름이 이 문서와 달라도 인덱스가 맞으면 맞게 들어간 것이다. 같은 값이 종류마다 다른 소리를 내므로 종류를 바꾼 뒤에는 두 노브를 다시 잡는다. `Exc Velocity`와 `E Pos`는 종류와 상관없이 뜻이 같다. `Exc Damping`은 Bow에서만 쓸 수 없다.
- Damping이 셋이고 Velocity가 둘이다. `Exc Damping`은 익사이터, `D Damping`은 댐퍼, `Str Damping`은 현의 고역이다. `Str Damping`은 올리면 밝아진다. `Exc Velocity`와 `D Velocity`는 익사이터와 댐퍼가 움직이는 속도다. MIDI 벨로시티에 대한 반응은 `< Vel`로 끝나는 파라미터다.
- 위치 셋(`E Pos`, `Damp Pos`, `Pickup Pos`)은 raw 0~1이 0~50 %다. raw 0.5는 50 %가 아니라 25 %다. `{"text": "12 %"}`처럼 쓴다. `< Key`와 `< Vel`도 raw와 표시가 비례하지 않으니 `{"text": "1.00"}`처럼 쓴다.
- 음정을 어긋나게 하는 파라미터가 여럿이다. `Octave`, `Semitone`, `Fine Tune`은 악기 전체를 옮긴다. "디튠"으로 두꺼운 소리를 원하면 `Unison On/Off`를 켜고 `Uni Detune`을 올린다. `Uni Detune`은 처음 0 %다. `Error`는 음마다 무작위로 어긋나는 조율이고 `Vib Error`는 비브라토의 무작위다. `Str Inharmon`은 배음이 어긋나는 것이라 음색이 바뀐다. `Voices`는 동시 발음 수이고 `Unison Voices`는 한 음에 겹치는 수다.
- 처음에 켜져 있는 영역은 `Exc On/Off`와 `Filter On/Off`뿐이다. `Damper On`, `Term On/Off`, `Pickup On/Off`, `Body On/Off`, `Vibrato On/Off`, `FEG On/Off`, `LFO On/Off`, `Unison On/Off`, `Porta On/Off`는 Off다. 꺼진 영역의 값은 바꿔도 소리가 변하지 않는다. `Body Type`을 골라도 `Body On/Off`가 Off면 그대로다. `Exc On/Off`와 `Damper On`이 둘 다 Off면 소리가 나지 않는다.
- 음량은 `Volume`이다. `Body Mix`는 현과 바디의 비율이고 음량이 아니다. 익사이터와 댐퍼의 값에 따라 음량이 크게 달라진다. 리버브는 없다. 바디는 악기의 몸통이라서 공간의 울림을 만들지 않는다. 리버브는 리턴 트랙에 건다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. 물리 모델이라서 값의 조합에 따라 소리가 안 나거나 아주 커질 수 있다. 쓴 뒤에 `get_meters`로 확인한다. 숫자 키는 `Exciter Type`에 따라 이름이 바뀌는 노브의 인덱스다. "34"는 첫째 노브, "37"은 둘째 노브다.

뜯는 기타. 피크의 위치를 고정하고 기타 바디를 켠다.

```json
{"E Pos": {"text": "15 %"}, "E Pos Abs": 1, "String Decay": {"text": "70 %"}, "S Decay Ratio": {"text": "60 %"}, "Body On/Off": 1, "Body Type": {"item": "Guitar"}, "Body Size": {"item": "M"}, "Body Mix": {"text": "50 %"}, "Volume": {"db": -6}}
```

활로 켜는 현. Bow로 바꾸고 Force와 Friction을 잡는다. 비브라토를 늦게 들어오게 하고 바이올린 바디를 켠다.

```json
{"Exciter Type": {"item": "Bow"}, "34": {"norm": 0.4}, "37": {"norm": 0.6}, "E Pos": {"text": "10 %"}, "String Decay": {"text": "60 %"}, "S Decay Ratio": {"text": "80 %"}, "Vibrato On/Off": 1, "Vib Amount": {"text": "30 %"}, "Vib Delay": {"text": "300 ms"}, "Body On/Off": 1, "Body Type": {"item": "Violin"}, "Body Size": {"item": "L"}, "Body Mix": {"text": "50 %"}, "Volume": {"db": -9}}
```

해머로 치는 피아노. 해머를 현 길이의 7분의 1쯤에 두고, 건반을 떼면 부드러운 댐퍼가 닿게 한다.

```json
{"Exciter Type": {"item": "Hammer"}, "34": {"norm": 0.6}, "E Pos": {"text": "14 %"}, "Damper On": 1, "Damper Gated": 1, "Damper Mass": {"text": "60 %"}, "D Stiffness": {"text": "20 %"}, "D Velocity": {"text": "30 %"}, "Body On/Off": 1, "Body Type": {"item": "Piano"}, "Body Size": {"item": "L"}, "Stretch": {"text": "10 %"}, "Volume": {"db": -9}}
```

필터로 여는 플럭 베이스. 한 옥타브 내리고 컷오프를 낮춘 뒤 필터 엔벨로프로 짧게 연다.

```json
{"Octave": -1, "Voices": {"item": "Mono"}, "String Decay": {"text": "60 %"}, "Filter Freq": {"text": "300 Hz"}, "Filter Reso": {"text": "20 %"}, "FEG On/Off": 1, "Freq < Env": {"text": "2.00"}, "FEG Decay": {"text": "250 ms"}, "FEG Sustain": {"text": "0 %"}, "Volume": {"db": -6}}
```

## 한계
- 음량 엔벨로프가 없다. 느린 어택이나 정해진 길이의 릴리스는 이 악기의 파라미터만으로 정확히 만들 수 없다. 트랙 볼륨의 자동화나 뒤에 붙인 이펙트로 한다.
- 영역들이 서로 물려 있어서 값의 조합에 따라 소리가 안 나거나 아주 커진다. 익사이터나 댐퍼를 바꾼 뒤에는 `get_meters`로 확인한다. 클 것 같으면 `Volume`을 먼저 낮춘다.
- `< Key`와 `< Vel` 값의 단위와 방향은 매뉴얼에 없다. 작은 값부터 쓰고 사용자가 소리로 확인한다.
- MPE 대상 항목의 뜻은 항목 이름으로만 안다. F. Cutoff는 컷오프, F. Q는 레조넌스로 짐작한다 [미검증].
- 어느 파라미터가 꺼진 영역에 속하는지는 `get_device`로 스위치 값을 읽어 확인한다. 이 문서의 "처음" 값은 카탈로그를 만들 때 실은 상태다.
- 프리셋은 `browser_search`와 `load_browser_item`으로 싣는다. 프리셋이 랙으로 실리면 Tension은 체인 안에 있다.
