# Echo

## 식별
- 키: `Echo`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 53개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.14 Echo, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 두 줄의 딜레이에 필터, 흔들림, 리버브, 잡음을 더한다. 테이프 에코, 더브 딜레이, 원음이 나올 때 비켜 주는 메아리에 쓴다.
- 놓는 자리: 여러 트랙이 함께 쓰면 리턴에 둔다. 효과가 주인공이면 트랙에 직접 넣는다.
- 레벨: 메아리의 크기는 `Output`으로 맞춘다. `Feedback`이 100 %를 넘으면 소리가 점점 커진다.
- Dry/Wet: `Dry Wet`(빗금이 없다). 처음 값은 70 %다. 리턴에서는 100 %로 둔다.

## 신호 흐름
들어온 소리는 입력 게인과 게이트를 지나 두 줄의 딜레이로 간다. `Channel Mode`가 두 줄을 좌우, 핑퐁, 가운데와 옆으로 나눈다. 하이패스와 로우패스 필터가 메아리를 다듬는다. 나온 소리의 일부는 `Feedback`만큼 입력으로 돌아간다. 리버브는 `Reverb Loc`에 따라 딜레이 앞, 뒤, 피드백 안에 놓인다. LFO와 엔벨로프 팔로워를 섞은 신호가 딜레이 시간과 필터를 흔든다. 메아리는 더킹, `Stereo Width`, `Output`을 지나 `Dry Wet`에서 원음과 섞인다. 단과 단 사이의 정확한 순서는 매뉴얼에 다 나오지 않는다 [미검증]. 처음 실으면 `Link`가 켜져 있고 시간은 점8분음표, `Feedback`은 50 %, 필터는 50 Hz~5 kHz다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 박자에 맞추기 | `L Sync`, `R Sync` | Off/On (처음 On) | 켜면 음표 길이로, 끄면 ms로 시간을 정한다 |
| ms 단위 시간 | `L Time`, `R Time` | 0~1 (1 ms~2.5 s, 처음 375 ms, raw 0.25가 25.7 ms, 0.5가 250 ms, 0.75가 960 ms) | Sync가 꺼져 있을 때 쓰는 시간. 켜져 있으면 바꿔도 소리가 그대로다 |
| 음표의 종류 | `L Sync Mode`, `R Sync Mode` | Synced, Triplet, Dotted, 16th (처음 Dotted) | 보통 음표, 셋잇단, 점음표, 16분음표 개수 가운데 고른다. Synced의 화면 이름은 Notes다 |
| 음표 길이 | `L Synced`, `R Synced` | -6~0 (1/64~1, 처음 1/8, raw -4가 1/16, -2가 1/4, -1이 1/2) | Sync가 켜져 있고 종류가 Synced, Triplet, Dotted일 때의 시간. 처음 값은 Dotted와 합쳐 점8분음표다 |
| 16분음표 개수 | `L 16th`, `R 16th` | 1~16 (처음 3) | 종류가 16th일 때의 시간. 4가 한 박이다. 다른 종류에서는 바꿔도 소리가 그대로다 |
| 박자에서 밀기 | `L Offset`, `R Offset` | 0~1 (-33~33 %, 처음 0 %) | 시간을 조금 줄이거나 늘려 스윙을 만든다. `Link`가 켜져 있어도 좌우를 따로 정한다 |
| 좌우 묶기 | `Link` | Off/On (처음 On) | 켜면 왼쪽의 시간, Sync, 음표 종류를 오른쪽도 쓴다. 그동안 오른쪽의 시간 파라미터는 바꿔도 소리가 그대로다 |
| 시간이 바뀔 때의 처리 | `Repitch` | Off/On (처음 On) | 켜면 시간을 바꿀 때 테이프처럼 음이 미끄러진다. 끄면 옛 시간과 새 시간을 겹쳐 넘어간다 |
| 미끄러지는 시간 | `Repitch Smoothing Time` | 0~1 (10 ms~1 s, 처음 400 ms, raw 0.5가 108 ms) | 새 시간까지 미끄러져 가는 시간으로 본다. 매뉴얼에 설명이 없다 [미검증] |
| 되풀이 양 | `Feedback` | 0~1 (0~150 %, 처음 50 %, raw 0.5가 75 %) | 나온 소리를 입력으로 되돌리는 양. 100 %를 넘으면 메아리가 줄지 않고 커진다 |
| 되풀이 위상 뒤집기 | `FB Invert` | Off/On (처음 Off) | 되돌리는 소리의 위상을 뒤집는다. 짧은 시간에서 음색이 달라진다. 장치 화면의 단추는 Ø다 |
| 두 줄의 배치 | `Channel Mode` | Stereo, Ping Pong, Mid/Side (처음 Stereo) | Ping Pong은 메아리가 좌우를 오간다. Mid/Side면 `L` 파라미터가 가운데, `R` 파라미터가 옆 소리를 맡는다 |
| 입력 게인 | `Input Gain` | 0~1 (-40~40 dB, 처음 0 dB) | 매뉴얼은 원음에 거는 게인이라고 적는다. 딜레이로 들어가는 소리도 함께 커지는지는 확인하지 못했다 [미검증]. 장치 화면의 이름은 Input이다 |
| 원음 찌그러뜨리기 | `Clip Dry` | Off/On (처음 Off) | 켜면 원음에 디스토션을 건다. 장치 화면의 단추는 D다 |
| 메아리 음량 | `Output` | 0~1 (-inf dB~12 dB, 처음 0 dB, raw 0.25가 -12 dB, 0.75가 7 dB) | 처리된 소리의 크기 |
| 게이트 켜기 | `Gate On` | Off/On (처음 Off) | 켜면 작은 소리를 Echo에 들여보내지 않는다 |
| 게이트 경계와 닫힘 | `Gate Thr`, `Gate Release` | 0~1 (-60~0 dB, 처음 0 dB), 0~1 (0.1 ms~3 s, 처음 50 ms) | 입력이 경계보다 커야 열린다. 경계 아래로 내려간 뒤 `Gate Release`만큼 지나 닫힌다. 처음 경계가 0 dB라 켜기만 하면 거의 다 막힌다 |
| 더킹 켜기 | `Duck On` | Off/On (처음 Off) | 켜면 입력이 있는 동안 메아리를 줄인다 |
| 더킹 경계와 풀림 | `Duck Thr`, `Duck Release` | 0~1 (-60~0 dB, 처음 0 dB), 0~1 (20 ms~1.5 s, 처음 100 ms) | 입력이 경계를 넘으면 줄기 시작한다. 경계 아래로 내려간 뒤 `Duck Release`에 걸쳐 돌아온다. 처음 경계가 0 dB라 켜기만 하면 거의 안 줄어든다 |
| 필터 켜기 | `Filter On` | Off/On (처음 On) | 메아리에 거는 하이패스와 로우패스를 함께 켠다 |
| 저역 자르기 | `HP Freq`, `HP Res` | 0~1 (20 Hz~20 kHz, 처음 50 Hz, raw 0.5가 632 Hz), 0~1 (0~0.30, 처음 0) | 이 주파수 아래를 덜어 낸다. `HP Res`는 경계를 강조한다 |
| 고역 자르기 | `LP Freq`, `LP Res` | 0~1 (20 Hz~20 kHz, 처음 5 kHz, raw 0.75가 3.56 kHz), 0~1 (0~0.30, 처음 0) | 이 주파수 위를 덜어 낸다. 내릴수록 어두운 메아리가 된다 |
| LFO 파형 | `LFO Wave` | Sine, Triangle, Saw Up, Saw Down, Square, Random (처음 Sine) | 흔들리는 모양 |
| LFO 속도 | `LFO Sync`, `LFO Synced`, `LFO Freq` | Off/On (처음 On), 0~21 (8~1/64, 처음 1/4, raw 4가 2, 6이 1), 0~1 (0.01~40 Hz, 처음 2 Hz) | `LFO Sync`가 켜져 있으면 `LFO Synced`, 꺼져 있으면 `LFO Freq`를 쓴다. `LFO Synced`는 raw가 클수록 빠르다 |
| LFO 좌우 차이 | `LFO Phase` | 0~1 (0~180°, 처음 90°) | 좌우 흔들림을 엇갈리게 한다. 180°면 정반대로 움직인다 |
| LFO와 엔벨로프의 비율 | `Env Mix` | 0~1 (0~100 %, 처음 0 %) | 0 %면 LFO만, 100 %면 입력 크기를 따라가는 엔벨로프만 쓴다 |
| 딜레이 시간 흔들기 | `Dly < Mod` | 0~1 (0~100 %, 처음 0 %) | 흔들림을 딜레이 시간에 거는 양. 장치 화면의 이름은 Mod Delay다 |
| 시간 흔들기 네 배 | `LFO Mod x4` | Off/On (처음 Off) | `Dly < Mod`의 깊이를 네 배로 한다. 짧은 시간에서 깊은 플랜저 소리가 난다 |
| 필터 흔들기 | `Flt < Mod` | 0~1 (0~100 %, 처음 0 %) | 흔들림을 필터에 거는 양. 장치 화면의 이름은 Mod Filter다 |
| 리버브 | `Reverb Level`, `Reverb Decay` | 0~1 (0~100 %, 처음 0 %), 0~1 (0~100 %, 처음 50 %) | 섞는 양과 꼬리의 길이. `Reverb Level`이 0이면 나머지는 들리지 않는다 |
| 리버브 자리 | `Reverb Loc` | Pre, Post, Feedback (처음 Post) | 딜레이 앞, 딜레이 뒤, 피드백 안. Feedback이면 되풀이될수록 더 번진다 |
| 잡음 | `Noise On`, `Noise Amt`, `Noise Mrph` | Off/On (처음 Off), 0~1 (0~100 %, 처음 0 %), 0~1 (0~100 %, 처음 0 %) | 오래된 장비의 잡음을 더한다. `Noise Amt`는 양, `Noise Mrph`는 잡음의 종류다 |
| 테이프 흔들림 | `Wobble On`, `Wobble Amt`, `Wobble Mrph` | Off/On (처음 Off), 0~1 (0~100 %, 처음 0 %), 0~1 (0~100 %, 처음 0 %) | 딜레이 시간을 불규칙하게 흔든다. `Wobble Amt`는 양, `Wobble Mrph`는 흔들림의 종류다 |
| 메아리의 폭 | `Stereo Width` | 0~1 (0~200 %, 처음 100 %) | 0 %면 모노, 100 %를 넘으면 넓어진다. 장치 화면의 이름은 Stereo다 |
| 원음과 섞는 양 | `Dry Wet` | 0~1 (0~100 %, 처음 70 %) | 100 %면 메아리만 나간다 |
| 섞는 방식 | 없음 | - | Dry/Wet의 오른쪽 클릭 메뉴에 Equal-Loudness가 있다. 사용자가 고른다 |

## 헷갈리는 이름
- 시간 파라미터가 한쪽에 셋이다. Sync가 꺼져 있으면 `L Time`, 켜져 있으면 `L Synced`, 종류가 16th면 `L 16th`다. 엉뚱한 것을 바꾸면 소리가 그대로다.
- "4분음표 딜레이"는 `L Synced`만 1/4로 바꾸면 안 된다. 처음 값이 Dotted라 점4분이 된다. `L Sync Mode`를 Synced로 함께 바꾼다.
- `L 16th`는 숫자가 그대로 개수다. Delay의 `L 16th`는 항목의 순서라 숫자의 뜻이 다르다.
- 흔들림이 셋이다. `Dly < Mod`는 LFO의 규칙적인 흔들림, `Wobble Amt`는 테이프 같은 불규칙한 흔들림, `Repitch`는 시간을 바꿀 때의 미끄러짐이다.
- `Gate`는 입력을 막고 `Duck`은 메아리를 줄인다. "원음이 나올 때 메아리를 줄여줘"는 `Duck On`이다.
- `LFO Sync`와 `LFO Synced`는 다르다. 앞은 스위치, 뒤는 속도다.
- "소리 키워줘"는 `Output`이다. `Input Gain`은 들어가는 쪽이다.
- 섞는 양은 `Dry Wet`이다. Delay와 Reverb는 `Dry/Wet`이다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름).

- `Mod Wave` → `LFO Wave`
- `Mod Freq` → `LFO Freq`
- `Mod Sync` → `LFO Sync`
- `Mod Rate` → `LFO Synced`
- `Mod Phase` → `LFO Phase`
- `Mod 4x` → `LFO Mod x4`

## 레시피
리턴에 두는 점8분 핑퐁
저역과 고역을 덜어 원음을 가리지 않게 한다.

```json
{"Link": {"item": "On"}, "L Sync": {"item": "On"}, "L Sync Mode": {"item": "Dotted"}, "L Synced": {"text": "1/8"}, "Channel Mode": {"item": "Ping Pong"}, "Feedback": {"text": "40 %"}, "HP Freq": {"text": "250 Hz"}, "LP Freq": {"text": "4 kHz"}, "Dry Wet": {"norm": 1.0}}
```

테이프 에코
어둡고 조금 흔들리는 4분음표 메아리. 트랙에 직접 넣는 비율이다.

```json
{"Link": {"item": "On"}, "L Sync Mode": {"item": "Synced"}, "L Synced": {"text": "1/4"}, "Feedback": {"text": "55 %"}, "Repitch": {"item": "On"}, "HP Freq": {"text": "150 Hz"}, "LP Freq": {"text": "2.5 kHz"}, "Wobble On": {"item": "On"}, "Wobble Amt": {"norm": 0.25}, "Noise On": {"item": "On"}, "Noise Amt": {"norm": 0.1}, "Dry Wet": {"norm": 0.25}}
```

원음을 비켜 주는 보컬 딜레이
노래하는 동안 메아리가 작아지고 쉬는 사이에 올라온다. `Duck Thr`는 들어오는 크기에 맞춰 바꾼다.

```json
{"Duck On": {"item": "On"}, "Duck Thr": {"db": -30}, "Duck Release": {"text": "250 ms"}, "Feedback": {"text": "35 %"}, "HP Freq": {"text": "300 Hz"}, "LP Freq": {"text": "5 kHz"}, "Dry Wet": {"norm": 0.3}}
```

번져 가는 더브
리버브를 피드백 안에 두어 되풀이될수록 흐려지게 한다.

```json
{"L Sync Mode": {"item": "Dotted"}, "L Synced": {"text": "1/8"}, "Feedback": {"text": "75 %"}, "Reverb Level": {"norm": 0.35}, "Reverb Decay": {"norm": 0.6}, "Reverb Loc": {"item": "Feedback"}, "HP Freq": {"text": "200 Hz"}, "LP Freq": {"text": "2 kHz"}, "Dry Wet": {"norm": 1.0}}
```

## 한계
- `Feedback`을 100 % 넘게 쓰면 소리가 계속 커진다. 자동화로 잠깐만 올리고 다시 내린다.
- 입력이 멈추면 적어도 8초 뒤에 장치가 쉰다. `Noise On`과 `Gate On`이 모두 켜져 있으면 쉬지 않아서 잡음이 이어진다.
- 메아리의 모양을 보여 주는 화면(Tunnel, 필터 그림)은 사용자만 본다.
