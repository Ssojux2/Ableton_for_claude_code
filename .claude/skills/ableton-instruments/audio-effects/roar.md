# Roar

## 식별
- 키: `Roar`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 91개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.33 Roar(30.33.1~30.33.6), https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 왜곡을 최대 세 단으로 만들고 필터, 피드백, 모듈레이션을 함께 쓴다. 얇은 포화부터 음정이 있는 피드백 소리까지 낸다.
- 놓는 자리: 트랙이나 그룹에 직접 넣는다. 대역을 나눠 쓰는 방식은 드럼 그룹이나 전체 믹스에도 쓴다.
- 레벨: `Drive`, `Shaper 1 Amt`, `Feedback`이 음량을 키운다. 단마다 `Shaper 1 Level`로, 전체는 `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 얇게 섞으려면 낮춘다.

## 신호 흐름
들어온 소리는 `Drive`로 크기를 정하고 `Tone Amt`로 높은 쪽과 낮은 쪽의 균형을 바꾼 뒤 왜곡 단으로 간다. 단은 셋이고 구성이 같다. 단마다 곡선(Shaper)과 필터(Flt)가 있다. 필터는 보통 곡선 뒤에 오고, `Flt 1 Pre On`을 켜면 앞으로 간다. 소리가 단을 어떻게 지나는지는 라우팅 모드가 정한다. 라우팅 모드는 파라미터가 아니다. 처음 실으면 Multi Band라서 단마다 한 대역을 맡는다. 단을 지난 소리는 컴프레서가 누른다. 그 일부가 밴드패스 필터를 거쳐 입력으로 되돌아간다. 이것이 피드백이다. 나가는 소리는 `Output`과 하드 클립을 지나고 `Dry/Wet`에서 원음과 섞인다. LFO 둘, 엔벨로프 팔로워, 노이즈는 소리가 아니라 모듈레이션이다. 사용자가 매트릭스에서 대상에 이어야 들린다. 처음 실으면 `Shaper 1 Amt`와 `Feedback`이 0 %, `Comp Amt`가 25 %다.

## 기능 → 파라미터
세 단의 이름은 숫자만 다르다. 범위와 처음 값도 같다.

| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 들어가는 크기 | `Drive` | 0~1 (-24~24 dB, raw 0.5가 0 dB, 처음 0 dB) | 모든 단에 들어가는 크기. 단마다 손대지 않고 전체 왜곡을 늘리거나 줄인다 |
| 입력의 밝기 | `Tone Amt` | 0~1 (-100~100 %, raw 0.5가 0 %) | 양수면 높은 쪽을 올리고 낮은 쪽을 내린다. 음수면 반대다. 왜곡 앞이라 왜곡의 음색이 바뀐다. 양수로 두면 저역이 뭉치는 것을 줄인다 |
| 밝기의 기준 주파수 | `Tone Freq` | 0~1 (80 Hz~2 kHz, 처음 180 Hz, raw 0.5가 400 Hz) | `Tone Amt`가 나누는 자리 |
| 밝기 되돌리기 | `Color On` | Off/On (처음 Off) | 켜면 왜곡 뒤에 `Tone Amt`를 거꾸로 걸어 균형을 되돌린다. 나가는 밝기는 두고 찌그러지는 대역만 바꾼다. 장치 화면의 이름은 Color Compensation이다 |
| 두 단의 비율 | `Blend` | 0~1 (표시 100 / 0~0 / 100, 처음 50 / 50) | Parallel에서는 첫 단과 둘째 단의 비율이다. Serial에서는 첫 단만 지난 소리와 두 단을 다 지난 소리의 비율이다. 앞 숫자가 첫 단 쪽이라는 것은 표시로 짐작했다 [미검증]. Single과 Multi Band에는 없다 |
| 대역을 나누는 자리 | `Low Mid X-Over`, `Mid High X-Over` | 0~1 (20 Hz~5 kHz, 처음 200 Hz), 0~1 (200 Hz~18 kHz, 처음 2 kHz) | Multi Band에서 저역과 중역, 중역과 고역을 나누는 주파수 |
| 단 켜기 | `Stage 1 On`, `Stage 2 On`, `Stage 3 On` | Off/On (처음 On) | 단을 켜고 끈다. Multi Band에서 1, 2, 3이 저역, 중역, 고역이고 Mid Side에서 1, 2가 가운데와 좌우일 것이다. 번호와 대역의 짝은 매뉴얼에 없다 [미검증] |
| 곡선 켜기 | `Shaper 1 On`, `Shaper 2 On`, `Shaper 3 On` | Off/On (처음 On) | 그 단의 왜곡만 켜고 끈다. 필터는 남는다 |
| 곡선 종류 | `Shaper 1 Type`, `Shaper 2 Type`, `Shaper 3 Type` | Soft Sine, Digital Clip, Bit Crusher, Diode Clipper, Tube Preamp, Half Wave Rectifier, Full Wave Rectifier, Polynomial, Fractal, Tri Fold, Noise Injection, Shards (처음 Soft Sine) | Soft Sine은 따뜻한 아날로그 느낌이다. Diode Clipper는 비슷하지만 높은 쪽이 더 부드럽다. Tube Preamp는 많이 걸어도 타격과 강약이 남는다. Digital Clip은 딱 잘라 날카롭다. Bit Crusher는 Redux처럼 비트를 줄인다. Half Wave Rectifier는 한쪽만 남겨 드럼을 바삭하게 한다. Full Wave Rectifier는 한 옥타브 위의 소리를 만든다. Polynomial은 사인 곡선에서 복잡한 모양으로 바뀌고 쇳소리가 난다. Fractal은 높은 배음을 많이 더한다. Tri Fold는 파형을 접고 Fractal보다 거칠다. Noise Injection은 스테레오 잡음을 먼저 섞는다. Shards는 곡선 조각들의 기울기가 계속 바뀌어 소리를 잘게 부순다 |
| 왜곡의 양 | `Shaper 1 Amt`, `Shaper 2 Amt`, `Shaper 3 Amt` | 0~1 (0~100 %, 처음 0 %) | 곡선을 거는 정도 |
| 한쪽으로 치우치기 | `Shaper 1 Bias`, `Shaper 2 Bias`, `Shaper 3 Bias` | 0~1 (표시 -1~1, raw 0.5가 0) | 신호를 한쪽으로 밀어 비대칭으로 찌그러뜨린다. 크게 밀면 고장 난 회로 같다. 끝까지 밀면 소리가 거의 사라진다 |
| 단의 출력 | `Shaper 1 Level`, `Shaper 2 Level`, `Shaper 3 Level` | 0~1 (-24~24 dB, raw 0.5가 0 dB) | 곡선을 바꿔 달라진 음량을 단마다 맞춘다 |
| 필터 켜기 | `Flt 1 On`, `Flt 2 On`, `Flt 3 On` | Off/On (처음 On) | 그 단의 필터를 켜고 끈다 |
| 필터 종류 | `Flt 1 Type`, `Flt 2 Type`, `Flt 3 Type` | LP, BP, HP, Notch, Peak, Morph, Comb, Resampling, Dispersion (처음 LP) | LP는 위를, HP는 아래를, BP는 양쪽을 깎는다. Notch는 좁은 대역을 뺀다. Peak는 한 대역을 올리거나 내린다. Morph는 LP에서 BP를 지나 HP로 이어진다. Comb는 빗살처럼 여러 곳을 뺀다. Resampling은 샘플레이트를 낮춘 느낌을 낸다. Dispersion은 주파수마다 시간을 어긋나게 해 스프링이나 쇳소리처럼 들린다 |
| 필터의 주파수 | `Flt 1 Freq`, `Flt 2 Freq`, `Flt 3 Freq` | 0~1 (20 Hz~20 kHz, 처음 16 kHz, raw 0.25가 112 Hz, 0.5가 632 Hz, 0.75가 3.56 kHz) | 컷오프나 중심 주파수 |
| 필터의 레조넌스 | `Flt 1 Res`, `Flt 2 Res`, `Flt 3 Res` | 0~1 (처음 0.10) | 주파수 자리의 울림. Resampling에서는 듣지 않는다 |
| Morph의 모양 | `Flt 1 Morph`, `Flt 2 Morph`, `Flt 3 Morph` | 0~1 (처음 0) | 필터 종류가 Morph일 때 LP와 HP 사이의 자리. 0이 LP 쪽이라는 것은 짐작이다 [미검증] |
| Peak의 양 | `Flt 1 Peak`, `Flt 2 Peak`, `Flt 3 Peak` | 0~1 (-12~12 dB, raw 0.5가 0 dB) | 필터 종류가 Peak일 때 올리거나 내리는 양. 장치 화면의 이름은 Filter Peak Gain이다 |
| 필터를 곡선 앞으로 | `Flt 1 Pre On`, `Flt 2 Pre On`, `Flt 3 Pre On` | Off/On (처음 Off) | Off면 왜곡이 만든 배음까지 깎는다. On이면 왜곡에 들어가는 소리를 먼저 깎는다 |
| 피드백의 양 | `Feedback` | 0~1 (0~100 %, 처음 0 %, raw 0.25가 6.2 %, 0.5가 25 %, 0.75가 56 %) | 입력으로 되돌리는 양. 0 %면 아래 피드백 파라미터가 들리지 않는다. 장치 화면의 이름은 Feedback Amount다 |
| 피드백의 시간 단위 | `FB Time Mode` | Time, Synced, Triplet, Dotted, Note (처음 Time) | Time은 밀리초, Synced·Triplet·Dotted는 박자, Note는 음정으로 정한다 |
| 피드백의 시간 | `FB Time` | 0~1 (1~500 ms, 처음 18.2 ms, raw 0.5가 32.2 ms, 0.75가 159 ms) | 모드가 Time일 때의 길이 |
| 피드백의 박자 | `FB Synced` | -7~0 (1/128~1, 처음 -4) | 모드가 Synced, Triplet, Dotted일 때의 길이로 본다 [미검증]. -7은 1/128, -5는 1/32, -4는 1/16, -3은 1/8, -2는 1/4, -1은 1/2, 0은 1이다 |
| 피드백의 음정 | `FB Note` | 12~84 (C-1~C5, 처음 33) | 모드가 Note일 때 울리는 음. raw가 MIDI 노트 번호다. 48이 C2, 60이 C3이다 |
| 피드백 필터 | `FB Freq`, `FB Width` | 0~1 (50 Hz~18 kHz, 처음 1 kHz), 0~1 (표시 0.50~9.00, 처음 8.00) | 되돌아가는 소리에 거는 밴드패스의 중심과 폭. 폭은 값이 클수록 넓은 것으로 본다 [미검증] |
| 피드백 위상 뒤집기 | `FB Invert` | Off/On (처음 Off) | 켜면 되돌아온 소리의 위상이 뒤집힌다. 원래 소리와 겹쳐 일부가 사라질 수 있다 |
| 피드백 게이트 | `Fb Gate On` | Off/On (처음 On) | 켜면 입력이 멈출 때 피드백도 사라진다. 끄면 계속 울릴 수 있다 |
| LFO의 속도 단위 | `LFO 1 Mode`, `LFO 2 Mode` | Free, Synced, Triplet, Dotted, Sixteenth (처음 Synced) | Free는 Hz, 나머지는 박자다 |
| LFO의 속도 | `LFO 1 Freq`, `LFO 2 Freq`, `LFO 1 Synced`, `LFO 2 Synced`, `LFO 1 16th`, `LFO 2 16th` | 0~1 (0.01~10 Hz, 처음 1 Hz), -6~3 (1/64~8, 처음 0), 1~64 (1/16~64/16, 처음 8) | Free면 `Freq`, Synced·Triplet·Dotted면 `Synced`, Sixteenth면 `16th`로 끝나는 이름을 쓰는 것으로 본다 [미검증]. `Synced`의 raw는 -4가 1/16, -2가 1/4, 0이 1, 3이 8이다. 장치 화면의 이름은 모두 Rate다 |
| LFO의 파형 | `LFO 1 Wave`, `LFO 2 Wave` | Sine, Triangle, Square, Ramp Up, Ramp Down (처음 Triangle) | 움직이는 모양 |
| LFO의 변형과 다듬기 | `LFO 1 Morph`, `LFO 2 Morph`, `LFO 1 Smooth`, `LFO 2 Smooth` | 0~1 (-100~100 %, raw 0.5가 0 %), 0~1 (0~100 %, 처음 5 %, raw 0.5가 9.9 %) | `Morph`는 파형을 찌그러뜨린다. `Smooth`는 갑자기 바뀌는 곳을 부드럽게 한다 |
| 엔벨로프 팔로워의 세기 | `Env Gain`, `Env Thresh` | 0~1 (0~36 dB, 처음 0 dB, raw 0.25가 24 dB), 0~1 (-inf~0 dB, 처음 -inf dB, raw 0.5가 -12 dB) | `Env Gain`은 따라간 값을 키운다. `Env Thresh`는 이보다 작은 소리에 반응하지 않게 한다. 매뉴얼은 민감도와 세기라고만 하고 나머지는 이름으로 짐작했다 [미검증] |
| 엔벨로프 팔로워의 빠르기 | `Env Attack`, `Env Release` | 0~1 (0~100 ms, 처음 1 ms, raw 0.5가 9.94 ms), 0~1 (10 ms~3 s, 처음 100 ms, raw 0.5가 307 ms) | 소리가 커질 때와 작아질 때 따라가는 시간 |
| 어택 끝까지 가기 | `Env Hold On` | Off/On (처음 On) | 켜면 어택을 다 마친 뒤에 릴리스를 시작한다. 장치 화면의 이름은 Envelope Hold다 |
| 엔벨로프 팔로워가 듣는 대역 | `Env Freq`, `Env Width` | 0~1 (50 Hz~18 kHz, 처음 1 kHz), 0~1 (표시 0.50~9.00, 처음 8.00) | 입력의 어느 대역을 따라갈지. 킥만 따라가려면 `Env Freq`를 낮추고 폭을 좁힌다. 폭은 값이 클수록 넓은 것으로 본다 [미검증] |
| 노이즈의 종류 | `Noise Type` | Simplex, Wander, Sample & Hold, Brown (처음 Simplex) | Simplex와 Wander는 천천히 부드럽게 움직이는 무작위 값이다. Sample & Hold는 정한 간격마다 값이 뛴다. Brown은 낮게 거른 잡음이라 빠르게 떨린다 |
| 노이즈의 속도 단위 | `Noise Mode` | Free, Synced, Triplet, Dotted, Sixteenth (처음 Synced) | LFO와 같다 |
| 노이즈의 속도 | `Noise Freq`, `Noise Synced`, `Noise 16th` | 0~1 (0.01~10 Hz, 처음 1 Hz), -6~3 (1/64~8, 처음 -2), 1~64 (1/16~64/16, 처음 4) | `Noise Mode`에 따라 하나만 쓰는 것으로 본다. LFO의 속도 행과 같다 [미검증] |
| 노이즈 다듬기 | `Noise Smooth` | 0~1 (0~100 %, 처음 5 %) | 값이 뛰는 곳을 부드럽게 한다. 처음 실은 상태에서는 듣지 않는다. Simplex라서 그런 것으로 본다 [미검증] |
| 모듈레이션 전체의 양 | `Global Mod Amt` | 0~1 (0~200 %, raw 0.5가 100 %) | 매트릭스의 연결을 한꺼번에 키우거나 줄인다. 연결이 없으면 아무 일도 없다 |
| 컴프레서의 양 | `Comp Amt` | 0~1 (0~100 %, 처음 25 %) | 나가는 소리를 누르는 정도. 피드백으로 돌아가는 소리도 함께 눌린다 |
| 컴프레서가 저역 무시하기 | `Comp Hp On` | Off/On (처음 On) | 켜면 크기를 잴 때 저역을 빼서 킥이나 베이스 때문에 덜 눌린다. 나가는 소리의 저역은 깎지 않는다 |
| 출력 음량 | `Output` | 0~1 (-48~12 dB, 처음 0 dB, raw 0.8이 0 dB) | 처리한 소리의 크기. 이 뒤에 하드 클립이 있어서 너무 크면 한 번 더 찌그러진다. 원음에는 걸리지 않는다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 처리한 소리만, 0 %는 원음만 나간다 |
| 외부 사이드체인 켜기 | `S/C On` | Off/On (처음 Off) | 켜면 엔벨로프 팔로워가 다른 트랙의 소리를 따라간다. 컴프레서의 사이드체인이 아니다. 장치 화면의 이름은 External SC다 |
| 외부 사이드체인의 크기와 비율 | `S/C Gain`, `S/C Mix` | 0~1 (-inf~24 dB, 처음 0 dB, raw 0.5가 4 dB), 0~1 (0~100 %, 처음 100 %) | `S/C Gain`은 그 신호의 크기이고 믹스에 들리지 않는다. `S/C Mix`는 100 %면 외부 소리만, 0 %면 이 트랙의 소리만 따라간다 |
| 라우팅 모드 고르기 | 없음 | - | 처음 실으면 Multi Band다. Single은 한 단만 쓴다. Serial은 두 단을 차례로, Parallel은 나란히 지난다. Multi Band는 저역, 중역, 고역을 따로 찌그러뜨린다. Mid Side는 가운데 소리와 좌우로 벌어진 소리를 따로 다룬다. Feedback은 들어온 소리와 되돌아온 소리를 따로 다룬다. Delay는 첫 단의 소리를 늦춰 둘째 단으로 보내 메아리를 만든다. 장치 속성 `routing_mode_index`로 읽는다. 바꾸는 법은 `## 한계`에 있다 |
| 모듈레이션 매트릭스 | 없음 | - | 사용자가 Matrix 탭을 열고 대상을 누른 뒤 칸을 끌어 양을 정한다 |
| 사이드체인 입력과 MIDI로 음정 정하기 | 없음 | - | 입력 트랙, MIDI > FB Note, 사이드체인 듣기는 사용자가 사이드체인 영역에서 정한다. `FB Time Mode`가 Note일 때만 된다. 매뉴얼은 MIDI로 음정을 정하는 동안 `FB Time Mode`와 `Feedback`을 바꿀 수 없다고 한다 |

## 헷갈리는 이름
- 왜곡의 양이 둘이다. `Drive`는 전체에 들어가는 크기, `Shaper 1 Amt`는 그 단의 왜곡이다. 처음에는 `Shaper 1 Amt`가 0 %라서 이것을 먼저 올린다.
- 음량이 넷이다. 전체는 `Output`이다. `Shaper 1 Level`은 한 단, `S/C Gain`과 `Env Gain`은 들리지 않는 신호의 크기다.
- 처음 실은 상태에서 `Shaper 1 Amt`만 올리면 한 대역만 찌그러진다. 라우팅 모드가 Multi Band이기 때문이다. 전체를 찌그러뜨리려면 모드를 Single로 바꾸거나 세 단에 같은 값을 쓴다. 단 2와 단 3을 바꿔도 소리가 그대로면 모드가 Single인지 본다.
- "필터 컷오프"는 `Flt 1 Freq`다. `FB Freq`는 피드백, `Env Freq`는 엔벨로프 팔로워가 듣는 대역, `Tone Freq`는 입력의 밝기다.
- `Color On`은 Saturator의 `Color On`과 다르다. 여기서는 `Tone Amt`를 왜곡 뒤에서 되돌리는 스위치다.
- 피드백의 이름은 `Feedback`, `FB ...`, `Fb Gate On`으로 나뉜다. 게이트만 b가 소문자다.
- `Env Attack`과 `Env Release`는 컴프레서의 빠르기가 아니다. 컴프레서에는 `Comp Amt`와 `Comp Hp On`만 있다.
- `LFO 1 Freq`를 바꿔도 그대로면 `LFO 1 Mode`가 Free인지 보고, 매트릭스에 연결이 있는지 사용자에게 묻는다.
- `Blend`에는 `text`를 쓰지 않는다. `50 / 50`이 나눗셈으로 읽힌다. `{"norm": 0.5}`로 쓴다.
- `FB Note`에도 `text`를 쓰지 않는다. `C2`가 숫자 2로 읽힌다. MIDI 노트 번호를 숫자로 쓴다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름).

- `LFO 1 Rate Mode` → `LFO 1 Mode`
- `LFO 1 Rate` → `LFO 1 Freq`
- `LFO 1 Synced Rate` → `LFO 1 Synced`
- `LFO 2 Rate Mode` → `LFO 2 Mode`
- `LFO 2 Rate` → `LFO 2 Freq`
- `LFO 2 Synced Rate` → `LFO 2 Synced`
- `Noise Rate Mode` → `Noise Mode`
- `Noise Rate` → `Noise Freq`
- `Noise Synced Rate` → `Noise Synced`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 모두 단 1만 쓴다. 라우팅 모드가 Single일 때를 생각하고 썼다. 처음 실으면 Multi Band라서 그대로 쓰면 한 대역만 찌그러진다. 먼저 `lom_set`으로 장치의 `routing_mode_index`를 0으로 바꾸고 `lom_get`으로 다시 읽는다. 이 쓰기는 확인하지 못했다 [미검증]. 바뀌지 않으면 사용자에게 장치 화면에서 Single을 골라 달라고 한다.

따뜻한 포화
Tube Preamp를 얕게 걸고 원음을 남긴다.

```json
{"Shaper 1 Type": {"item": "Tube Preamp"}, "Shaper 1 Amt": {"norm": 0.3}, "Drive": {"db": 3}, "Output": {"db": -3}, "Dry/Wet": {"norm": 0.7}}
```

저역이 뭉치지 않는 드럼 왜곡
왜곡 앞에서 저역을 덜고 뒤에서 되돌린다.

```json
{"Shaper 1 Type": {"item": "Half Wave Rectifier"}, "Shaper 1 Amt": {"norm": 0.4}, "Tone Amt": {"text": "40 %"}, "Tone Freq": {"text": "180 Hz"}, "Color On": {"item": "On"}, "Comp Amt": {"norm": 0.4}, "Output": {"db": -4}, "Dry/Wet": {"norm": 0.6}}
```

음정이 있는 피드백
피드백을 곡의 으뜸음에 맞춰 울린다. 36은 C1이다. 게이트를 켜 두고 `Feedback`은 조금씩 올린다.

```json
{"Shaper 1 Type": {"item": "Soft Sine"}, "Shaper 1 Amt": {"norm": 0.35}, "FB Time Mode": {"item": "Note"}, "FB Note": 36, "Feedback": {"text": "30 %"}, "FB Freq": {"text": "800 Hz"}, "Fb Gate On": {"item": "On"}, "Output": {"db": -9}}
```

박자에 맞는 거친 메아리
피드백을 8분음표 길이로 돌린다.

```json
{"Shaper 1 Type": {"item": "Diode Clipper"}, "Shaper 1 Amt": {"norm": 0.4}, "FB Time Mode": {"item": "Synced"}, "FB Synced": -3, "Feedback": {"text": "35 %"}, "FB Freq": {"text": "1.5 kHz"}, "Flt 1 Freq": {"text": "6 kHz"}, "Output": {"db": -8}, "Dry/Wet": {"norm": 0.5}}
```

## 한계
- 라우팅 모드는 파라미터가 아니라 장치의 속성이다. `routing_mode_index`는 지금 모드의 번호이고 `routing_mode_list`는 이름의 목록이다. 순서는 0부터 Single, Serial, Parallel, Multi Band, Mid Side, Feedback, Delay다. `lom_get`으로 읽는 것은 확인했다. `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증]. 엔벨로프 입력을 듣는 `env_listen`도 속성에 있다. `lom_set`은 `batch`에 넣을 수 없다.
- 프리셋마다 라우팅 모드가 다를 수 있다. 단 2, 단 3, `Blend`, 나누는 자리를 쓰기 전에 모드를 먼저 읽는다. 처음 실었을 때의 매트릭스 연결은 카탈로그와 매뉴얼에 없다.
- Mid Side, Feedback, Delay 모드에서 `Blend`는 두 단의 비율이라고만 나온다. 자세한 동작은 매뉴얼에 없다.
- 매트릭스는 도구로 이을 수 없다. LFO, Env, Noise 파라미터만 바꾸면 소리가 그대로다. 움직임이 필요하면 `set_automation`으로 `Flt 1 Freq`나 `Shaper 1 Amt`를 직접 움직인다.
- `Feedback`을 높이고 `Fb Gate On`을 끄면 소리가 멈추지 않을 수 있다. 크게 올리기 전에 `Output`을 내린다.
