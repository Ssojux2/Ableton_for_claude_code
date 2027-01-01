# Beat Repeat

## 식별
- 키: `BeatRepeat`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 18개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.5 Beat Repeat, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어온 소리의 짧은 조각을 붙잡아 되풀이한다. 드럼 롤, 말더듬 같은 글리치, 마디 끝의 필인에 쓴다.
- 놓는 자리: 드럼이나 루프 트랙에 직접 넣는다. 리턴에 두면 `Mix Type`을 Gate로 한다.
- 레벨: Mix에서는 반복 소리가 원음에 더해져 커진다. 반복 소리는 `Volume`으로 맞춘다.
- Dry/Wet: 없음. 원음이 함께 들릴지는 `Mix Type`으로 정한다.

## 신호 흐름
곡의 박자를 따라 `Interval`마다 반복할 때가 온다. `Offset`이 그 자리를 뒤로 민다. `Chance`의 확률에 들면 그 순간의 소리를 붙잡는다. 붙잡는 조각의 길이는 `Grid`이고, 되풀이하는 시간은 모두 더해 `Gate`만큼이다. 조각은 `Pitch`로 낮아지고 `Decay`로 작아진다. 필터를 켜면 정한 대역만 남는다. 마지막으로 `Volume`을 지나 `Mix Type`에 따라 원음과 합쳐진다. 처음 실으면 `Interval` 1 Bar, `Chance` 100 %, `Gate` 7/16, `Grid` 1/16이다. 그래서 싣자마자 마디마다 반복이 들린다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 반복이 일어나는 간격 | `Interval` | 0~7 (1/32~4 Bar, 처음 1 Bar, raw 1이 1/16, 3이 1/4) | 새 소리를 붙잡아 반복을 시작하는 주기. 4 Bar면 네 마디에 한 번이다 |
| 시작 자리 밀기 | `Offset` | 0~15 (0~15/16, 처음 0) | `Interval`이 정한 자리를 16분음표 단위로 뒤로 민다. `Interval`이 1 Bar이고 8/16이면 셋째 박에서 시작한다 |
| 일어날 확률 | `Chance` | 0~1 (0~100 %, 처음 100 %) | 때가 왔을 때 실제로 반복할 확률. 100 %면 늘 일어나고 0 %면 일어나지 않는다 |
| 반복하는 길이 | `Gate` | 0~18 (1/16~4 Bar, 처음 7/16, raw 4가 5/16, 9가 10/16) | 반복이 이어지는 전체 시간. 4/16이면 한 박 동안 반복한다 |
| 바로 반복하기 | `Repeat` | Off/On (처음 Off) | 켜면 곧바로 소리를 붙잡아 끌 때까지 반복한다. 그동안 `Interval`, `Offset`, `Chance`, `Gate`는 듣지 않는다 |
| 조각의 길이 | `Grid` | 0~15 (1/256~1 Bar, 처음 1/16, raw 3이 1/64, 11이 1/4) | 되풀이하는 조각 하나의 크기. 크면 리듬이 있는 루프가 되고, 아주 작으면 윙 하는 소리가 된다 |
| 셋잇단 막기 | `Block Triplets` | Off/On (처음 Off) | 켜면 `Grid`가 바뀔 때 셋잇단 길이를 쓰지 않는다. 장치 화면의 이름은 No Triplets다 |
| 조각 길이 흔들기 | `Variation` | 0~10 (처음 0) | `Grid`를 기준으로 조각 길이를 무작위로 바꾼다. 0이면 길이가 그대로다. 클수록 많이 바뀐다 |
| 흔드는 때 | `Variation Type` | Trigger, 1/4, 1/8, 1/16, Auto (처음 Trigger) | Trigger는 반복이 새로 시작될 때마다 길이를 바꾼다. 1/4, 1/8, 1/16은 그 간격마다 바꾼다. Auto는 조각이 한 번 되풀이될 때마다 바꾼다 |
| 반복 음 낮추기 | `Pitch` | 0~12 (0 st~-12 st, 처음 0 st) | 반복 소리를 느리게 재생해 음을 낮춘다. 조각이 길어지므로 값이 크면 리듬이 흐려진다 |
| 갈수록 낮아지기 | `Pitch Decay` | 0~1 (0~100 %, 처음 0 %) | 되풀이될 때마다 앞의 조각보다 더 낮게 재생한다 |
| 갈수록 작아지기 | `Decay` | 0~1 (0~100 %, 처음 0 %) | 되풀이될수록 소리를 줄인다. 0 %면 크기가 그대로다 |
| 원음과 합치는 방식 | `Mix Type` | Mix, Ins, Gate (처음 Mix) | Mix는 원음 위에 반복을 얹는다. Ins는 반복하는 동안 원음을 끈다. Gate는 반복만 내보내고 원음은 늘 끈다. Ins의 화면 이름은 Insert다 |
| 출력 음량 | `Volume` | 0~1 (-inf dB~6 dB, 처음 0 dB, raw 0.5가 -14 dB) | 장치의 출력 크기. 원음까지 함께 바뀌는지는 확인하지 못했다 [미검증] |
| 필터 켜기 | `Filter On` | Off/On (처음 Off) | 켜면 정한 대역만 통과시킨다. 라디오 같은 소리가 된다 |
| 필터 대역 | `Filter Freq`, `Filter Width` | 0~1 (50 Hz~18 kHz, 처음 1 kHz), 0.5~9 (처음 4) | 통과시킬 대역의 가운데와 폭. 폭이 크면 넓게 통과시킨다. `Filter On`이 꺼져 있으면 바꿔도 소리가 그대로다 |

## 헷갈리는 이름
- 길이가 셋이다. `Interval`은 반복이 얼마나 자주 오는지, `Gate`는 한 번 오면 얼마나 이어지는지, `Grid`는 되풀이하는 조각의 크기다. "더 잘게"는 `Grid`, "더 오래"는 `Gate`, "더 자주"는 `Interval`이다.
- Decay가 둘이다. `Decay`는 음량, `Pitch Decay`는 음높이다.
- `Pitch`는 내리기만 한다. raw 값 12가 -12 st다. 부호를 붙이지 않는다.
- `Repeat`는 잠깐 누르는 단추처럼 쓴다. 켠 채로 두면 같은 조각이 끝없이 이어진다.
- `Gate`라는 이름이 둘이다. 파라미터 `Gate`는 반복 길이이고, `Mix Type`의 항목 Gate는 반복만 내보내는 방식이다. 둘 다 노이즈 게이트가 아니다.

## 레시피
마디 끝 드럼 롤
마디마다 넷째 박에서 잘게 반복한다. 반복하는 동안 원음은 꺼진다.

```json
{"Interval": {"text": "1 Bar"}, "Offset": {"text": "12/16"}, "Chance": {"norm": 1.0}, "Gate": {"text": "4/16"}, "Grid": {"text": "1/32"}, "Mix Type": {"item": "Ins"}, "Decay": {"norm": 0.2}}
```

네 마디에 한 번만 나오게 하려면 `Chance`를 0으로 두고 원하는 마디에서만 자동화로 올린다. `Interval`을 4 Bar로 바꾸면 네 마디 묶음의 첫 마디에서 나온다.

가끔 나오는 글리치
반 마디마다 셋에 한 번쯤 조각 길이를 바꿔 가며 반복한다.

```json
{"Interval": {"text": "1/2"}, "Offset": 0, "Chance": {"norm": 0.35}, "Gate": {"text": "4/16"}, "Grid": {"text": "1/16"}, "Variation": 5, "Variation Type": {"item": "Auto"}, "Block Triplets": {"item": "On"}, "Mix Type": {"item": "Ins"}}
```

리턴에 두는 낮아지는 반복
반복 소리만 내보내고 갈수록 낮고 작아지게 한다.

```json
{"Mix Type": {"item": "Gate"}, "Interval": {"text": "1 Bar"}, "Gate": {"text": "8/16"}, "Grid": {"text": "1/16"}, "Pitch": 3, "Pitch Decay": {"norm": 0.3}, "Decay": {"norm": 0.4}, "Filter On": {"item": "On"}, "Filter Freq": {"text": "1.5 kHz"}, "Filter Width": 5}
```

## 한계
- 반복 자리는 곡의 박자를 따른다. Live가 멈춰 있으면 레시피를 들어 볼 수 없다.
- `Chance`와 `Variation`은 무작위다. 재생할 때마다 결과가 다르다. 마음에 든 결과를 남기려면 사용자가 오디오로 녹음한다.
- `Offset`은 15/16까지라 한 마디를 넘겨 밀지 못한다.
