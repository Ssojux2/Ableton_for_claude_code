# Amp

## 식별
- 키: `Amp`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.1 Amp, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 기타 앰프를 지난 소리를 만든다. 기타뿐 아니라 신스, 드럼, 베이스를 거칠게 할 때도 쓴다.
- 놓는 자리: 트랙에 직접 넣는다. 실제 기타 앰프처럼 들리게 하려면 바로 뒤에 `Cabinet`을 넣는다.
- 레벨: `Input Gain`과 `Volume`이 함께 음량을 바꾼다. `Volume`은 왜곡까지 바꿀 수 있다. 음색을 두고 음량만 맞추려면 뒤에 `Utility`를 넣는다.
- Dry/Wet: `Dry/Wet`. 보통 100 %로 둔다.

## 신호 흐름
들어온 소리는 프리앰프로 간다. `Input Gain`이 들어가는 크기를 정하고, 여기서 대부분의 왜곡이 생긴다. `Bass`, `Middle`, `Treble`이 음색을 다듬는다. 그다음 파워앰프에서 `Presence`가 높은 쪽을 다듬고 `Volume`이 출력을 정한다. 실제 앰프의 회로를 흉내 내서 파라미터들이 서로 영향을 준다. 하나를 올리면 다른 쪽이 줄어들 수 있다. 마지막에 `Dry/Wet`에서 원음과 섞인다. 스피커의 소리는 이 장치에 없고 `Cabinet`이 맡는다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 앰프 종류 | `Amp Type` | Clean, Boost, Blues, Rock, Lead, Heavy, Bass (처음 Blues) | Clean은 1960년대 앰프의 맑은 채널이다. Boost는 같은 앰프의 다른 채널이고 날이 선 록 리프에 맞는다. Blues는 1970년대의 밝은 앰프다. Rock은 1960년대의 45와트 앰프다. Lead는 게인이 높은 앰프의 현대적인 채널로 메탈에 맞는다. Heavy는 같은 앰프의 옛날 채널로 메탈과 그런지에 맞는다. Bass는 저역이 세고 크게 틀면 퍼즈가 생기는 1970년대 장비다 |
| 왜곡의 양 | `Input Gain` | 0~1 (표시 0~10, 처음 5) | 프리앰프로 들어가는 크기. 올릴수록 더 찌그러진다. 장치 화면의 이름은 Gain이다 |
| 파워앰프 출력 | `Volume` | 0~1 (표시 0~10, 처음 9) | 나가는 크기. Blues, Heavy, Bass에서는 높이면 왜곡도 많이 늘어난다 |
| 음색 | `Bass`, `Middle`, `Treble` | 0~1 (표시 0~10, 처음 5) | 저역, 중역, 고역의 양. 서로 영향을 준다. 올리면 왜곡이 늘어날 때도 있다 |
| 파워앰프의 높은 쪽 | `Presence` | 0~1 (표시 0~10, 처음 5) | 중고역의 날카로움을 더하거나 줄인다. 앰프 종류마다 다르게 듣는다 |
| 모노·스테레오 처리 | `Dual Mono` | Off/On (처음 Off) | 장치 화면의 Output 스위치(Mono, Dual)다. 이름으로 보아 Off가 Mono, On이 Dual이다 [미검증]. Dual은 좌우를 따로 처리하고 CPU를 두 배쯤 쓴다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 앰프를 지난 소리만, 0 %는 원음만 나간다 |

## 헷갈리는 이름
- "게인"은 `Input Gain`이고 왜곡의 양이다. "앰프 볼륨"은 `Volume`이다. Blues, Heavy, Bass에서 `Volume`만 올려도 더 찌그러진다.
- 왜곡을 줄이려면 `Input Gain`을 먼저 내린다. 그래도 남으면 `Volume`을 내린다.
- `Bass`는 저역의 양이고, `Amp Type`의 Bass는 앰프 종류다.
- 노브의 표시는 0~10이고 raw는 0~1이다. 숫자 7은 범위 밖이다. `{"text": "7"}`이나 0.7로 쓴다.
- 스테레오 소리가 모노로 좁아지면 `Dual Mono`를 본다. 좌우를 살리려면 켠다 [미검증].

## 레시피
맑은 기타
왜곡 없이 앰프의 색만 입힌다.

```json
{"Amp Type": {"item": "Clean"}, "Input Gain": {"text": "3"}, "Bass": {"text": "5"}, "Middle": {"text": "5"}, "Treble": {"text": "6"}, "Volume": {"text": "8"}}
```

세게 찌그러진 리드
게인을 높이고 중역을 살린다.

```json
{"Amp Type": {"item": "Lead"}, "Input Gain": {"text": "7.5"}, "Bass": {"text": "4"}, "Middle": {"text": "6.5"}, "Treble": {"text": "5"}, "Presence": {"text": "6"}, "Volume": {"text": "6"}}
```

신스 베이스에 질감 더하기
원음을 남기고 왜곡을 조금 섞는다.

```json
{"Amp Type": {"item": "Bass"}, "Input Gain": {"text": "5"}, "Volume": {"text": "6"}, "Dry/Wet": {"norm": 0.35}}
```

## 한계
- 스피커와 마이크는 이 장치에 없다. `Cabinet` 문서를 본다.
- 출력을 dB로 정할 수 없다. 바꾼 뒤 `get_meters`로 재고 뒤의 `Utility`로 맞춘다.
- 회로가 서로 얽혀 있어서 같은 값도 들어오는 크기와 앰프 종류에 따라 다르게 들린다.
