# Delay

## 식별
- 키: `Delay`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 27개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.11 Delay, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 왼쪽과 오른쪽에 딜레이를 하나씩 건다. 박자에 맞춘 메아리, 짧은 슬랩백, 코러스 같은 흔들림에 쓴다.
- 놓는 자리: 한 트랙에만 쓰면 직접 넣고, 여러 트랙이 함께 쓰면 리턴에 둔다.
- 레벨: `Feedback`을 올리면 메아리가 쌓여 커진다. 출력 음량 파라미터는 없다. `Dry/Wet`이나 트랙 음량으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 리턴에서는 100 %, 트랙에 직접 넣으면 10~30 %에서 시작한다.

## 신호 흐름
들어온 소리는 밴드패스 필터를 지나 왼쪽과 오른쪽의 딜레이로 들어간다. 두 쪽은 시간이 저마다 있고, 나온 소리의 일부가 `Feedback`만큼 자기 쪽 입력으로 되돌아간다. `Ping Pong`을 켜면 메아리가 좌우를 오간다. LFO 하나가 딜레이 시간과 필터 주파수를 흔들 수 있다. 끝에서 `Dry/Wet`으로 원음과 섞인다. 처음 실으면 `Link`와 `L Sync`가 켜져 있고 `L 16th`가 3이라 점8분음표 간격이다. 필터도 켜져 있고 `Dry/Wet`은 50 %다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 박자에 맞추기 | `L Sync`, `R Sync` | Off/On (처음 On) | 켜면 16분음표 개수로, 끄면 ms로 시간을 정한다 |
| 박자 단위 시간 | `L 16th`, `R 16th` | 1, 2, 3, 4, 5, 6, 8, 16 (처음 왼쪽 3, 오른쪽 4) | 딜레이 시간을 16분음표 몇 개로 할지. 4가 한 박이다. Sync가 켜져 있을 때 쓴다 |
| ms 단위 시간 | `L Time`, `R Time` | 0~1 (1 ms~5 s, 처음 375 ms, raw 0.5가 157 ms, 0.75가 1.19 s) | Sync가 꺼져 있을 때 쓰는 시간 |
| 박자에서 밀기 | `L Offset`, `R Offset` | 0~1 (-33~33 %, 처음 0 %) | 박자에 맞춘 시간을 조금 줄이거나 늘려 스윙을 만든다. 음수면 일찍, 양수면 늦게 온다. `Link`가 켜져 있어도 좌우를 따로 정한다 |
| 좌우 묶기 | `Link` | Off/On (처음 On) | 켜면 왼쪽 시간을 오른쪽도 쓴다. 그동안 `R Time`과 `R 16th`는 바꿔도 소리가 그대로다. 장치 화면의 이름은 Stereo Link다 |
| 되풀이 양 | `Feedback` | 0~1 (0~95 %, 처음 50 %) | 나온 소리를 입력으로 되돌리는 양. 클수록 메아리가 오래 남는다 |
| 좌우로 오가기 | `Ping Pong` | Off/On (처음 Off) | 켜면 메아리가 왼쪽과 오른쪽을 번갈아 나온다 |
| 지금 소리 붙잡기 | `Freeze` | Off/On (처음 Off) | 켜면 딜레이 안에 있는 소리를 끝없이 되풀이하고 새 소리는 받지 않는다 |
| 시간이 바뀔 때의 처리 | `Smoothing` | Repitch, Fade, Jump (처음 Repitch) | Repitch는 테이프처럼 음이 미끄러진다. Fade는 옛 시간과 새 시간을 겹쳐 넘어간다. Jump는 바로 바꾸며 딸깍 소리가 날 수 있다 |
| 필터 켜기 | `Filter On` | Off/On (처음 On) | 켜면 딜레이로 들어가는 소리에서 정한 대역만 남긴다 |
| 필터 대역 | `Filter Freq`, `Filter Width` | 0~1 (50 Hz~18 kHz, 처음 1 kHz), 0~1 (0.50~9.00, 처음 8.00) | 남길 대역의 가운데와 폭. 폭을 줄이면 얇은 메아리가 된다 |
| LFO 속도의 단위 | `LFO Mode` | Rate, Time, Synced, Triplet, Dotted, 16th (처음 Rate) | 아래 네 속도 가운데 무엇을 쓸지 고른다 |
| LFO 속도, Hz와 시간 | `LFO Freq`, `LFO Time` | 0~1 (0.01~40 Hz, 처음 0.5 Hz), 0~1 (100 ms~200 s, 처음 1 s) | `LFO Freq`는 Rate에서, `LFO Time`은 Time에서 듣는 것으로 본다. Time은 한 바퀴 도는 시간일 것이다 [미검증] |
| LFO 속도, 박자 | `LFO Synced`, `LFO 16th` | 0~21 (8~1/64, 처음 2, raw 6이 1, 12가 1/4), 1~64 (1/16~64/16, 처음 16/16) | `LFO Synced`는 Synced, Triplet, Dotted에서, `LFO 16th`는 16th에서 듣는 것으로 본다. `LFO Synced`는 raw가 클수록 빠르다 [미검증] |
| LFO 파형 | `LFO Wave` | Sine, Triangle, Ramp Up, Ramp Down, Square, S & H, Wander (처음 Triangle) | 흔들리는 모양. S & H와 Wander는 무작위다 |
| LFO 파형 비틀기 | `LFO Morph` | 0~1 (-100~100 %, 처음 0 %) | 고른 파형의 모양을 바꾼다 |
| LFO로 시간 흔들기 | `LFO > Delay` | 0~1 (0~100 %, 처음 0 %) | 딜레이 시간이 흔들리는 양. 장치 화면의 이름은 Delay다 |
| LFO로 필터 흔들기 | `LFO > Filter` | 0~1 (0~100 %, 처음 0 %) | 필터 주파수가 흔들리는 양. 장치 화면의 이름은 Filter다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 50 %) | 100 %면 메아리만 나간다 |
| 음질과 섞는 방식 | 없음 | - | 장치 제목의 오른쪽 클릭 메뉴에 Hi-Quality와 Dry/Wet Equal-Loudness가 있다. 사용자가 고른다 |

## 헷갈리는 이름
- `L 16th`의 raw 값은 순서다. 숫자 4를 쓰면 다섯째 항목인 5가 된다. `{"item": "4"}`로 쓴다.
- 시간이 둘이다. Sync가 켜져 있으면 `L 16th`, 꺼져 있으면 `L Time`을 쓴다. "딜레이 시간 300 ms로"는 `L Sync`를 먼저 끈다.
- `Link`가 켜져 있으면 왼쪽만 쓴다. 좌우를 다르게 하려면 `Link`를 끈다. 처음 값은 왼쪽 3, 오른쪽 4라서 `Link`를 끄기만 해도 좌우가 달라진다.
- `L Time`은 메아리의 간격이고 `LFO Time`은 흔들림의 속도다.
- `LFO > Delay`와 `LFO > Filter`가 모두 0이면 LFO의 나머지 값은 들리지 않는다.
- Echo와 이름이 다르다. 섞는 양은 여기서 `Dry/Wet`, Echo에서 `Dry Wet`이다. 딜레이 시간을 점음표나 셋잇단으로 고르는 항목은 Echo에만 있다. 여기서는 점8분음표를 `L 16th` 3으로 만든다.

## 레시피
점8분 핑퐁
리턴에 두고 쓴다. 저역과 고역을 덜어 원음을 가리지 않게 한다.

```json
{"Link": {"item": "On"}, "L Sync": {"item": "On"}, "R Sync": {"item": "On"}, "L 16th": {"item": "3"}, "Ping Pong": {"item": "On"}, "Feedback": {"text": "40 %"}, "Filter On": {"item": "On"}, "Filter Freq": {"text": "1.2 kHz"}, "Filter Width": {"text": "6.0"}, "Dry/Wet": {"norm": 1.0}}
```

슬랩백
한 번만 짧게 되돌아온다. 보컬이나 기타에 직접 넣는다.

```json
{"Link": {"item": "On"}, "L Sync": {"item": "Off"}, "R Sync": {"item": "Off"}, "L Time": {"text": "110 ms"}, "Feedback": {"text": "5 %"}, "Ping Pong": {"item": "Off"}, "Dry/Wet": {"norm": 0.2}}
```

좌우가 다른 메아리
왼쪽은 점8분, 오른쪽은 4분으로 둔다.

```json
{"Link": {"item": "Off"}, "L Sync": {"item": "On"}, "R Sync": {"item": "On"}, "L 16th": {"item": "3"}, "R 16th": {"item": "4"}, "Feedback": {"text": "35 %"}, "Dry/Wet": {"norm": 0.2}}
```

짧은 딜레이로 만드는 코러스
좌우의 시간을 다르게 두고 LFO로 천천히 흔든다.

```json
{"Link": {"item": "Off"}, "L Sync": {"item": "Off"}, "R Sync": {"item": "Off"}, "L Time": {"text": "14 ms"}, "R Time": {"text": "22 ms"}, "Feedback": {"text": "0 %"}, "Filter On": {"item": "Off"}, "Smoothing": {"item": "Repitch"}, "LFO Mode": {"item": "Rate"}, "LFO Freq": {"text": "0.6 Hz"}, "LFO Wave": {"item": "Sine"}, "LFO > Delay": {"norm": 0.4}, "Dry/Wet": {"norm": 0.5}}
```

## 한계
- `Feedback`은 95 %까지다. 스스로 커지는 메아리가 필요하면 Echo를 쓴다.
- 매뉴얼은 `LFO Mode`의 항목마다 어느 속도 파라미터가 듣는지 따로 적지 않는다. 표의 해당 행은 이름으로 짐작한 것이다.
- `Freeze`를 켠 채로 두면 새 소리가 들어오지 않는다. 쓴 뒤에는 끈다.
