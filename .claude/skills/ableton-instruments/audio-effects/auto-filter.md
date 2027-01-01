# Auto Filter

## 식별
- 키: `AutoFilter2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 45개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.2 Auto Filter, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 필터 하나로 고역이나 저역을 깎는다. 컷오프를 LFO나 입력의 크기로 움직여 필터 스윕과 와우를 만든다.
- 놓는 자리: 깎을 트랙에 직접 넣는다. 잔향이나 메아리까지 함께 깎으려면 그 이펙트 뒤에 둔다.
- 레벨: 레조넌스와 드라이브를 올리면 커진다. `Output`은 줄이기만 한다. 피크는 `Soft Clip On`으로 누른다.
- Dry/Wet: `Dry/Wet`. 보통 100 %로 둔다.

## 신호 흐름
들어온 소리는 `Drive`를 거쳐 필터로 들어간다. 필터의 종류는 `Filter Type`, 성격은 `Circuit`이 정한다. 컷오프는 `Frequency`에 LFO와 엔벨로프 팔로어의 움직임을 더한 값이다. 엔벨로프 팔로어는 이 트랙의 소리를 듣는다. 사이드체인을 켜면 다른 트랙의 소리를 듣는다. 필터를 지난 소리는 `Output`으로 크기를 맞추고 `Dry/Wet`에서 원음과 섞인다. 처음 실으면 24 dB 로우패스에 컷오프 10 kHz이고, LFO와 엔벨로프의 양은 0 %다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 컷오프 | `Frequency` | 0~1 (20 Hz~20 kHz, 처음 10 kHz, raw 0.25가 112 Hz, 0.5가 632 Hz, 0.75가 3.56 kHz) | 필터가 걸리는 주파수. 장치 화면의 이름은 Freq다. DJ에서는 `Control`, Vowel에서는 `Pitch`가 대신한다. Resampling에서는 다시 샘플링하는 속도다 |
| 레조넌스 | `Resonance` | 0~1 (0~100 %, 처음 0 %) | 컷오프 부근을 키운다. 장치 화면의 이름은 Res다. Resampling에서는 쓰지 않는다 |
| 필터 종류 | `Filter Type` | Low-pass, High-pass, Band-pass, Notch, Morph, DJ, Comb, Resampling, Notch+LP, Vowel (처음 Low-pass) | Morph는 로우패스에서 밴드패스를 지나 하이패스로 이어진다. DJ는 노브 하나로 양쪽을 깎는다. Comb는 컷오프의 배수마다 봉우리나 골을 만든다. Resampling은 음질을 떨어뜨려 고역을 줄인다. Notch+LP는 노치와 로우패스를 합친 것이다. Vowel은 모음처럼 들린다 |
| 기울기 | `Filter Slope` | 12dB, 24dB (처음 24dB) | Low-pass, High-pass, Band-pass, Notch, Notch+LP에서 쓴다. 24dB가 더 가파르게 깎는다 |
| Morph의 기울기 | `Morph Slope` | 6dB, 12dB, 24dB, 48dB (처음 24dB) | `Filter Type`이 Morph일 때만 쓴다 |
| 필터 모양 바꾸기 | `Filter Morph` | 0~1 (0~100 %, 처음 0 %) | Morph에서는 로우패스, 밴드패스, 하이패스 사이의 위치다. Comb에서는 봉우리에서 골로 바뀐다. Notch+LP에서는 노치와 컷오프의 거리이고 100 %면 겹친다. Vowel에서는 포먼트끼리의 크기를 고르게 한다. 나머지 종류에서는 쓰지 않는다 |
| DJ 필터 노브 | `Control` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | `Filter Type`이 DJ일 때만 쓴다. 양수면 저역을, 음수면 고역을 깎는다. 0 %에서 멀수록 레조넌스도 커진다 |
| 모음의 높이 | `Pitch` | -36~36 st (처음 0 st) | Vowel에서 `Frequency` 대신 쓴다. 소리의 음정을 옮기는 값이 아니다 |
| 모음 고르기 | `Formant` | 0~1 (0~100 %, 처음 0 %) | Vowel에서만 쓴다. a, e, i, o, u 사이의 위치다 |
| 필터 회로 | `Circuit` | SVF, DFM, MS2, PRD (처음 SVF) | SVF는 깨끗하다. DFM은 찌그러짐이 안에서 더 돈다. MS2는 레조넌스가 부드럽게 눌린다. PRD는 레조넌스를 막지 않는다. Low-pass, High-pass, Band-pass, Notch, Morph에서만 듣는다 |
| 드라이브 | `Drive` | 0~1 (0~100 %, 처음 0 %) | 필터 앞에서 소리를 찌그러뜨린다. 0 %면 그대로다 |
| LFO 깊이 | `LFO Amount` | 0~1 (0~100 %, 처음 0 %, raw 0.25가 6.2 %, 0.5가 25 %) | LFO가 컷오프를 움직이는 폭. 0 %면 아래의 LFO 값이 모두 듣지 않는다 |
| LFO 파형 | `LFO Wave` | Sine, Triangle, Saw, Square, Ramp Up, Ramp Down, Wander, S & H (처음 Sine) | 컷오프가 움직이는 모양. Wander와 S & H는 불규칙하다 |
| LFO 속도 단위 | `LFO Mode` | Rate, Time, Synced, Triplet, Dotted, Sixteenth (처음 Rate) | Rate는 Hz, Time은 시간, Synced는 박자, Triplet은 셋잇단, Dotted는 점음표, Sixteenth는 16분음표의 개수다 |
| LFO 속도(Hz, 시간) | `LFO Freq`, `LFO Time` | 0~1 (0.10~60 Hz, 처음 1 Hz, raw 0.5가 2.45 Hz), 0~1 (100 ms~200 s, 처음 1 s, raw 0.5가 20 s) | `LFO Freq`는 `LFO Mode`가 Rate일 때, `LFO Time`은 Time일 때 쓴다 |
| LFO 속도(박자) | `LFO Synced` | 0~21 (8~1/64, 처음 2, raw 6이 1, 12가 1/4) | `LFO Mode`가 Synced일 때 쓴다. 1이 한 마디, 1/4이 4분음표다. Triplet과 Dotted에서도 이 값을 읽는 것으로 본다 [미검증] |
| LFO 속도(16분음표) | `LFO 16th` | 1~64 (1/16~64/16, 처음 16/16) | `LFO Mode`가 Sixteenth일 때 쓴다. raw 값이 16분음표의 개수다 |
| LFO 좌우 관계 | `LFO Stereo Mode` | Phase, Spin (처음 Phase) | Phase는 좌우 LFO의 시점을, Spin은 좌우 LFO의 빠르기를 어긋나게 한다 |
| LFO 좌우 시점 차이 | `LFO Phase` | 0~1 (0~360°, 처음 4°) | 0°면 좌우가 같이 움직이고 180°면 반대로 움직인다. `LFO Stereo Mode`가 Phase일 때 쓴다 |
| LFO 좌우 빠르기 차이 | `LFO Spin` | 0~1 (0~50 %, 처음 0 %) | `LFO Stereo Mode`가 Spin일 때 쓴다. Wander와 S & H에서는 듣지 않는다 |
| LFO 시작 위치 | `LFO Offset` | 0~1 (0~360°, 처음 0°) | LFO가 시작하는 점을 옮긴다. `LFO Mode`가 박자 단위일 때만 쓴다. 장치 화면의 이름은 LFO Phase Offset이다 |
| LFO 모양 바꾸기 | `LFO Morph` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 고른 파형을 비튼다. 장치 화면의 이름은 Morph다. S & H에서는 `LFO Smooth`가 대신한다 |
| LFO 부드럽게 | `LFO Smooth` | 0~1 (0~100 %, 처음 0 %) | `LFO Wave`가 S & H일 때 계단 사이를 부드럽게 잇는다 |
| LFO 계단 만들기 | `LFO Q Mode`, `LFO Steps`, `LFO S&H` | None, Steps, S&H (처음 None), 2~64 (처음 8), -6~0 (1/64~1, 처음 1/16, raw -4가 1/16, -3이 1/8) | Steps면 LFO 한 바퀴를 `LFO Steps`개로 나눈다. S&H면 `LFO S&H`의 박자마다 값을 잡아 둔다 |
| 엔벨로프의 양 | `Env Amount` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 입력의 크기가 컷오프를 움직이는 방향과 폭. 양수면 큰 소리에서 컷오프가 올라가는 것으로 본다 [미검증]. 0 %면 아래의 엔벨로프 값이 듣지 않는다 |
| 엔벨로프 어택 | `Env Attack` | 0~1 (0~100 ms, 처음 1 ms, raw 0.5가 9.94 ms) | 소리가 커질 때 따라가는 시간. 짧으면 바로 반응한다 |
| 엔벨로프 릴리스 | `Env Release` | 0~1 (0 ms~3 s, 처음 250 ms, raw 0.5가 298 ms) | 소리가 작아질 때 돌아오는 시간 |
| 엔벨로프 홀드 | `Env Hold On` | Off/On (처음 On) | 켜면 어택이 끝난 뒤에 릴리스가 시작된다 |
| 엔벨로프 계단 만들기 | `Env S&H On`, `Env S&H` | Off/On (처음 Off), -6~0 (1/64~1, 처음 1/16) | 켜면 엔벨로프의 값을 `Env S&H`의 박자마다 잡아 둔다 |
| 출력 음량 | `Output` | 0~1 (-inf~0 dB, 처음 0 dB, raw 0.5가 -6 dB) | 처리된 소리의 크기. 0 dB보다 키울 수 없다 |
| 출력 클립 | `Soft Clip On` | Off/On (처음 Off) | 레조넌스로 튀는 피크를 부드럽게 누른다. 장치 화면의 이름은 Clip이다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %면 필터를 지난 소리만 나간다 |
| 외부 사이드체인 켜기 | `S/C On` | Off/On (처음 Off) | 켜면 엔벨로프가 고른 트랙의 소리를 듣는다. 장치 화면의 이름은 External이다 |
| 사이드체인 입력 고르기 | 없음 | - | 어느 트랙의 어느 지점을 들을지는 장치 화면에서 사용자가 고른다. 장치의 속성에도 없어서 도구로 할 수 없다 |
| 사이드체인 크기와 비율 | `S/C Gain`, `S/C Mix` | 0~1 (-inf~24 dB, 처음 0 dB, raw 0.5가 4 dB), 0~1 (0~100 %, 처음 100 %) | `S/C Gain`은 엔벨로프가 듣는 외부 소리의 크기다. 믹스에는 들리지 않는다. `S/C Mix`가 100 %면 외부 소리에만, 0 %면 이 트랙의 소리에만 반응한다 |
| 사이드체인 EQ 켜기와 종류 | `S/C EQ On`, `S/C EQ Type` | Off/On (처음 Off), Low Shelf, Bell, High Shelf, Low pass, Band pass, High pass (처음 High pass) | 켜면 엔벨로프가 정한 대역만 듣는다. 나가는 소리의 음색은 바꾸지 않는다 |
| 사이드체인 EQ 값 | `S/C EQ Freq`, `S/C EQ Q`, `S/C EQ Gain` | 0~1 (30 Hz~15 kHz, 처음 200 Hz, raw 0.5가 671 Hz), 0~1 (0.10~12, 처음 0.71), 0~1 (-15~15 dB, 처음 0 dB) | 걸리는 주파수, 폭, 키우거나 줄이는 양. `S/C EQ Gain`은 Low Shelf, Bell, High Shelf에서만 쓴다 |
| 사이드체인 듣기와 모노 | 없음 | - | Sidechain Listen과 Mono Sidechain은 파라미터 목록에 없다. 장치 화면과 컨텍스트 메뉴에서 사용자가 바꾼다 |

## 헷갈리는 이름
- 컷오프는 `Frequency`다. 악기에서 쓰는 `Filter Freq`라는 이름은 없다. `LFO Freq`는 LFO의 속도, `S/C EQ Freq`는 엔벨로프가 듣는 대역이다.
- "필터 열어줘"는 `Frequency`를 올리는 것이다. High-pass에서는 내려야 소리가 더 들린다.
- `Filter Type`에 따라 듣는 값이 다르다. DJ에서는 `Control`, Vowel에서는 `Pitch`와 `Formant`를 쓴다. 이때 `Frequency`를 바꿔도 소리가 그대로다.
- 기울기가 둘이다. Morph는 `Morph Slope`, 나머지는 `Filter Slope`다.
- Morph가 둘이다. `Filter Morph`는 필터의 모양, `LFO Morph`는 LFO 파형의 모양이다.
- S&H라는 말이 넷에 나온다. `LFO Wave`의 S & H는 무작위 파형이다. `LFO Q Mode`의 S&H와 `LFO S&H`는 LFO를 박자마다 계단으로 만든다. `Env S&H`는 엔벨로프를 계단으로 만든다.
- 박자에 맞추려면 두 값을 함께 쓴다. `LFO Mode`를 Synced로 바꾸고 `LFO Synced`를 정한다.
- `LFO Amount`는 0~100 %, `Env Amount`는 -100~100 %다. `Env Amount`의 `{"norm": 0}`은 -100 %다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름).

- `LFO T Mode` → `LFO Mode`
- `LFO Rate` → `LFO Synced`
- `LFO S Mode` → `LFO Stereo Mode`
- `LFO Smoothing` → `LFO Smooth`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증]. `LFO S&H`와 `Env S&H`는 항목 목록이 없으니 `item`이 아니라 raw 숫자로 쓴다. -4가 1/16, -3이 1/8이다.

고역 덮기
어둡고 부드럽게 만든다.

```json
{"Filter Type": {"item": "Low-pass"}, "Filter Slope": {"item": "12dB"}, "Frequency": {"text": "4 kHz"}, "Resonance": {"text": "10 %"}}
```

박자에 맞춘 스윕
두 마디에 한 번 컷오프가 오르내린다.

```json
{"Filter Type": {"item": "Low-pass"}, "Frequency": {"text": "800 Hz"}, "Resonance": {"text": "30 %"}, "LFO Mode": {"item": "Synced"}, "LFO Synced": {"text": "2"}, "LFO Wave": {"item": "Sine"}, "LFO Amount": {"text": "40 %"}}
```

오토 와우
세게 칠수록 필터가 열린다. 반응이 약하면 `Env Amount`를 올린다.

```json
{"Filter Type": {"item": "Band-pass"}, "Filter Slope": {"item": "12dB"}, "Frequency": {"text": "400 Hz"}, "Resonance": {"text": "45 %"}, "Env Amount": {"text": "50 %"}, "Env Attack": {"text": "5 ms"}, "Env Release": {"text": "200 ms"}}
```

DJ 필터로 저역 빼기
`Control`을 0 %로 되돌리면 원래 소리에 가깝다. 음수로 내리면 고역이 깎인다.

```json
{"Filter Type": {"item": "DJ"}, "Control": {"text": "50 %"}}
```

## 한계
- 외부 사이드체인의 입력은 파라미터가 아니다. `S/C On`만 켜고 입력을 고르지 않으면 원하는 대로 움직이지 않는다. 사용자에게 어느 트랙을 고를지 알려 준다.
- 필터 종류, `LFO Mode`, `LFO Q Mode`에 따라 쓰지 않는 파라미터도 목록에 그대로 있고 값도 써진다. 종류를 먼저 읽는다.
- `LFO Phase`는 카탈로그의 default 값(0°)이 처음 실었을 때의 값(4°)과 다르다. `{"default": true}`를 쓰면 처음 상태로 돌아가지 않는다.
- 매뉴얼은 Saw와 Ramp Up, Ramp Down이 어떻게 다른지 적지 않는다. 사용자가 디스플레이를 보고 고른다.
- 한 번만 지나가는 긴 스윕은 LFO 대신 `set_automation`으로 `Frequency`를 움직인다.
