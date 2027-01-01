# EQ Eight

## 식별
- 키: `Eq8`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 84개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.15 EQ Eight, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ . 장치 객체의 속성은 Live Object Model의 Eq8Device, https://docs.cycling74.com/apiref/lom/eq8device/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 밴드 여덟 개로 주파수마다 정확히 키우거나 깎는다. 로우컷, 거슬리는 대역 덜기, 좌우나 미드·사이드를 따로 다듬는 일에 쓴다.
- 놓는 자리: 다듬을 트랙에 직접 넣는다. 컴프레서 앞에 두면 깎은 소리가 눌리고, 뒤에 두면 눌린 소리의 음색을 바꾼다.
- 레벨: 키우면 커지고 깎으면 작아진다. `Output`으로 맞춘다.
- Dry/Wet: 없음. 전체 곡선의 세기는 `Scale`로 줄인다.

## 신호 흐름
들어온 소리는 켜진 밴드를 모두 거친 뒤 `Output`에서 음량이 정해져 나간다. 이름 끝의 A와 B는 곡선이 둘이라는 뜻이다. 처음의 Stereo 모드에서는 A 하나가 좌우에 똑같이 걸리고 B는 쓰이지 않는다. L/R 모드에서는 A가 왼쪽, B가 오른쪽이다. M/S 모드에서는 A가 미드, B가 사이드다. A와 B를 이렇게 이은 것은 LOM 문서의 편집 채널 순서로 짐작했다 [미검증]. 처음 실으면 A는 1~4번 밴드가 켜져 있고 게인이 모두 0 dB라서 소리가 그대로다.

처음 실었을 때의 밴드(카탈로그 기준).

- A: 1 Low Shelf 30 Hz, 2 Bell 200 Hz, 3 Bell 1 kHz, 4 High Shelf 5 kHz가 켜져 있다. 5 Bell 100 Hz, 6 Bell 10 kHz, 7 Bell 5 kHz, 8 Low Pass 12dB 18 kHz는 꺼져 있다.
- B: 3 Bell 100 Hz, 4 Bell 500 Hz, 5 Bell 2 kHz, 6 Bell 10 kHz가 켜져 있다. 1 High Pass 12dB 40 Hz, 2 Low Shelf 200 Hz, 7 High Shelf 5 kHz, 8 Low Pass 12dB 18 kHz는 꺼져 있다. A와 다르다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 밴드 켜기(A) | `1 Filter On A`, `2 Filter On A`, `3 Filter On A`, `4 Filter On A`, `5 Filter On A`, `6 Filter On A`, `7 Filter On A`, `8 Filter On A` | Off/On (처음 1~4 On, 5~8 Off) | 끄면 그 밴드의 처리만 빠진다. 꺼진 밴드의 다른 값은 바꿔도 소리가 그대로다. 안 쓰는 밴드를 끄면 CPU를 아낀다 |
| 밴드 종류(A) | `1 Filter Type A`, `2 Filter Type A`, `3 Filter Type A`, `4 Filter Type A`, `5 Filter Type A`, `6 Filter Type A`, `7 Filter Type A`, `8 Filter Type A` | High Pass 48dB, High Pass 12dB, Low Shelf, Bell, Notch, High Shelf, Low Pass 12dB, Low Pass 48dB | High Pass는 주파수 아래를, Low Pass는 위를 자른다. 12dB와 48dB는 옥타브마다 깎이는 가파르기다. Shelf는 그 아래나 위 전체를, Bell은 그 둘레를 키우거나 깎는다. Notch는 좁은 대역을 깊이 파낸다 |
| 밴드 주파수(A) | `1 Frequency A`, `2 Frequency A`, `3 Frequency A`, `4 Frequency A`, `5 Frequency A`, `6 Frequency A`, `7 Frequency A`, `8 Frequency A` | 0~1 (10 Hz~22 kHz, raw 0.25가 68.5 Hz, 0.5가 469 Hz, 0.75가 3.21 kHz) | 밴드가 걸리는 자리 |
| 밴드 게인(A) | `1 Gain A`, `2 Gain A`, `3 Gain A`, `4 Gain A`, `5 Gain A`, `6 Gain A`, `7 Gain A`, `8 Gain A` | -15~15 dB (처음 0 dB) | 키우거나 깎는 양. Low Shelf, Bell, High Shelf에서만 듣는다. High Pass, Low Pass, Notch에는 게인이 없다 |
| 밴드 폭(A) | `1 Q A`, `2 Q A`, `3 Q A`, `4 Q A`, `5 Q A`, `6 Q A`, `7 Q A`, `8 Q A` | 0~1 (0.10~18, 처음 0.71, raw 0.25가 0.37, 0.5가 1.34, 0.75가 4.91) | 값이 클수록 좁다. High Pass와 Low Pass에서는 자르는 자리가 솟는 정도로 본다 [미검증] |
| 밴드 켜기(B) | `1 Filter On B`, `2 Filter On B`, `3 Filter On B`, `4 Filter On B`, `5 Filter On B`, `6 Filter On B`, `7 Filter On B`, `8 Filter On B` | Off/On (처음 3~6 On, 나머지 Off) | L/R이나 M/S 모드의 둘째 곡선. Stereo 모드에서는 듣지 않는다 |
| 밴드 종류(B) | `1 Filter Type B`, `2 Filter Type B`, `3 Filter Type B`, `4 Filter Type B`, `5 Filter Type B`, `6 Filter Type B`, `7 Filter Type B`, `8 Filter Type B` | A와 같다 | B 곡선의 종류 |
| 밴드 주파수(B) | `1 Frequency B`, `2 Frequency B`, `3 Frequency B`, `4 Frequency B`, `5 Frequency B`, `6 Frequency B`, `7 Frequency B`, `8 Frequency B` | A와 같다 | B 곡선의 주파수 |
| 밴드 게인(B) | `1 Gain B`, `2 Gain B`, `3 Gain B`, `4 Gain B`, `5 Gain B`, `6 Gain B`, `7 Gain B`, `8 Gain B` | -15~15 dB (처음 0 dB) | B 곡선의 게인 |
| 밴드 폭(B) | `1 Q B`, `2 Q B`, `3 Q B`, `4 Q B`, `5 Q B`, `6 Q B`, `7 Q B`, `8 Q B` | A와 같다 | B 곡선의 폭 |
| 출력 음량 | `Output` | -12~12 dB (처음 0 dB) | EQ로 바뀐 음량을 맞춘다. 장치 화면의 이름은 Gain이다 |
| 곡선의 세기 | `Scale` | -2~2 (-200~200 %, 처음 100 %) | 게인이 있는 모든 밴드의 게인에 곱한다. 50 %면 반만 걸린다. 0 %면 게인이 모두 0 dB가 된다. 음수면 키우기와 깎기가 뒤집힐 것이다 [미검증]. High Pass와 Low Pass에는 듣지 않는다 |
| Q 자동 조절 | `Adaptive Q` | Off/On (처음 On) | 켜면 게인을 크게 할수록 Q가 커져 폭이 좁아진다. 옛 아날로그 EQ처럼 음량이 고르게 느껴진다. 끄면 정한 Q가 그대로 걸린다 |
| 처리 모드 | 없음 | - | 화면의 Mode. Stereo, L/R, M/S에서 고른다. 파라미터가 아니라 장치의 속성 `global_mode`다. `lom_get`으로 읽는다. 0이 Stereo, 1이 L/R, 2가 M/S라는 것과 `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증] |
| 편집할 곡선 | 없음 | - | 화면의 Edit. 어느 곡선을 화면에서 고칠지 고른다. `set_device`는 이름의 A와 B로 바로 쓰므로 바꿀 필요가 없다. 장치 객체의 이름은 `edit_mode`다 |
| 오버샘플링 | 없음 | - | 제목 줄을 오른쪽 클릭해 켠다. 고역의 필터가 매끄러워지고 CPU를 조금 더 쓴다. 장치의 속성 `oversample`이다. `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증] |
| 밴드만 듣기 | 없음 | - | 화면의 헤드폰 버튼을 켜고 점을 누르고 있으면 그 밴드가 만지는 소리만 들린다. 사용자가 한다 |
| 스펙트럼 보기 | 없음 | - | 화면의 Analyze. 나가는 소리의 스펙트럼을 보인다. 도구로는 읽을 수 없다 |

## 헷갈리는 이름
- 이름의 순서는 번호, 기능, 글자다. `1 Frequency A`처럼 쓴다. `Frequency`나 `1 Frequency`만 쓰면 어느 것인지 몰라 거부된다.
- 보통은 A만 쓴다. Stereo 모드에서 B에 쓰면 소리는 그대로다. 오류가 나는지는 확인하지 못했다 [미검증].
- "로우컷"은 High Pass다. "하이컷"은 Low Pass다. 매뉴얼은 Low cut과 High cut이라고 부른다. 매뉴얼의 Peak는 Bell이다.
- 로우컷을 하려고 `1 Gain A`를 내리면 안 된다. `1 Filter Type A`를 High Pass 12dB나 High Pass 48dB로 바꾼다. 1번 밴드는 처음에 Low Shelf다.
- 밴드를 쓰기 전에 그 밴드가 켜져 있는지 본다. 5~8번을 쓸 때는 `5 Filter On A`처럼 켜기를 함께 쓴다.
- 밴드 번호는 주파수의 순서가 아니다. 꺼진 5번은 100 Hz에 있다. 종류와 주파수를 늘 함께 쓴다.
- `Output`은 전체 음량이다. 밴드의 게인은 `1 Gain A`다.
- 게인의 raw 값은 dB 그대로다. 주파수와 Q는 0~1이라 `{"text": "300 Hz"}`, `{"text": "2"}`처럼 쓴다.

## 레시피
로우컷
킥과 베이스가 아닌 트랙의 낮은 소리를 자른다. 더 가파르게 자르려면 High Pass 48dB로 바꾼다.

```json
{"1 Filter On A": {"item": "On"}, "1 Filter Type A": {"item": "High Pass 12dB"}, "1 Frequency A": {"text": "100 Hz"}, "1 Q A": {"text": "0.71"}}
```

탁한 소리 덜고 공기감 더하기
300 Hz를 조금 깎고 10 kHz 위를 살짝 올린다.

```json
{"2 Filter On A": {"item": "On"}, "2 Filter Type A": {"item": "Bell"}, "2 Frequency A": {"text": "300 Hz"}, "2 Gain A": -3, "2 Q A": {"text": "1.2"}, "4 Filter On A": {"item": "On"}, "4 Filter Type A": {"item": "High Shelf"}, "4 Frequency A": {"text": "10 kHz"}, "4 Gain A": 2}
```

거슬리는 음 하나 파내기
좁은 Notch로 울리는 음을 없앤다. 주파수는 사용자가 듣고 정한다.

```json
{"5 Filter On A": {"item": "On"}, "5 Filter Type A": {"item": "Notch"}, "5 Frequency A": {"text": "2.5 kHz"}, "5 Q A": {"text": "8"}}
```

사이드의 저역 비우기
먼저 처리 모드를 M/S로 바꾼다. Stereo에서는 소리가 바뀌지 않는다. B가 사이드라는 것은 확인하지 못했다 [미검증].

```json
{"1 Filter On B": {"item": "On"}, "1 Filter Type B": {"item": "High Pass 12dB"}, "1 Frequency B": {"text": "150 Hz"}}
```

## 한계
- 처리 모드는 파라미터가 아니라서 `set_device`로 바꿀 수 없다. 장치의 속성 `global_mode`에 `lom_set`을 쓰고 `lom_get`으로 다시 읽는다. 안 되면 사용자가 화면에서 바꾼다. `lom_set`은 `batch`에 넣을 수 없다.
- 모드를 L/R이나 M/S로 바꾸면 B 곡선이 살아난다. B의 처음 밴드는 A와 다르므로 `get_device`로 먼저 읽는다.
- 스펙트럼과 곡선을 읽을 수 없다. 거슬리는 주파수는 사용자가 화면이나 귀로 찾아 알려 준다.
- 크기에 따라 움직이는 EQ가 아니다. 큰 소리일 때만 깎으려면 Multiband Dynamics를 쓴다.
