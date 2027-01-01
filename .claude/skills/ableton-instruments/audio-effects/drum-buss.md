# Drum Buss

## 식별
- 키: `DrumBuss`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 14개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.12 Drum Buss, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 드럼 묶음에 힘과 무게를 더한다. 압축, 찌그러뜨리기, 어택 다듬기, 저역 보강이 한 장치에 들어 있다.
- 놓는 자리: 드럼 트랙이나 드럼 그룹에 직접 넣는다. 원음과 섞는 일은 `Dry/Wet`으로 한다.
- 레벨: `Drive`, `Compressor On`, `Boom Amt`가 소리를 키울 수 있다. 들어오는 쪽은 `Trim`, 나가는 쪽은 `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 처음 100 %다.

## 신호 흐름
들어온 소리는 `Trim`에서 줄어들고, 켜져 있으면 컴프레서를 지난다. 이어서 `Drive`만큼 커진 채 `Drive Type`의 방식으로 찌그러진다. 그 뒤에 `Crunch`, `Damping Freq`, `Transients`가 중역과 고역을 다듬고, 저역 쪽에는 `Boom Amt`의 공진 필터가 더해진다. 디스토션 뒤의 세부 순서는 매뉴얼에 다 나와 있지 않다 [미검증]. 끝으로 `Output`과 `Dry/Wet`을 지나 나간다. 처음 실으면 `Drive`가 20 %라서 싣기만 해도 소리가 조금 바뀐다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 들어오는 크기 줄이기 | `Trim` | 0~1 (-inf dB~0 dB, 처음 0 dB, raw 0.75가 -10 dB, 0.5가 -20 dB) | 처리하기 전에 소리를 줄인다. 키우지는 못한다. 디스토션이 너무 세게 걸리면 내린다 |
| 컴프레서 | `Compressor On` | Off/On (처음 Off) | 디스토션 앞에서 드럼에 맞춰 둔 압축을 건다. 어택은 빠르고 릴리스는 중간이며 메이크업 게인이 넉넉하다. 값은 바꿀 수 없다. 장치 화면의 이름은 Comp다 |
| 찌그러뜨리는 양 | `Drive` | 0~1 (0~100 %, 처음 20 %) | 디스토션에 들어가는 크기를 키운다 |
| 찌그러뜨리는 방식 | `Drive Type` | Soft, Medium, Hard (처음 Soft) | Soft는 파형을 둥글게 바꾸고, Medium은 리미터처럼 누르고, Hard는 잘라 내면서 저역을 키운다. 뒤로 갈수록 많이 찌그러진다 |
| 중고역 디스토션 | `Crunch` | 0~1 (0~100 %, 처음 0 %) | 중역과 고역에 사인파 모양의 디스토션을 더한다 |
| 고역 깎기 | `Damping Freq` | 0~1 (500 Hz~20 kHz, 처음 9.2 kHz, raw 0.25가 1.26 kHz, 0.5가 3.16 kHz) | 디스토션으로 생긴 고역을 깎는 로우패스. 내릴수록 어둡다. 장치 화면의 이름은 Damp다 |
| 어택과 서스테인 | `Transients` | -1~1 (처음 0) | 100 Hz보다 높은 소리에 듣는다. 0보다 크면 어택과 서스테인이 함께 늘어 꽉 찬다. 0보다 작으면 어택은 늘고 서스테인은 줄어 짧고 단단하다 |
| 저역 보강의 양 | `Boom Amt` | 0~1 (0~100 %, 처음 0 %) | 공진 필터로 저역을 더한다. 장치 화면의 이름은 Boom이다 |
| 저역 보강의 주파수 | `Boom Freq` | 0~1 (30~90 Hz, 처음 50 Hz, raw 0.25가 39.5 Hz, 0.75가 68.4 Hz) | 더하는 저역의 음높이. 킥의 음높이나 곡의 으뜸음에 맞춘다. 장치 화면의 이름은 Freq다 |
| 저역의 길이 | `Boom Decay` | 0~1 (0~100 %, 처음 100 %) | 저역이 사라지는 빠르기. `Boom Amt`가 0 %면 디스토션을 거친 소리의 저역에만 듣는다. 0 %보다 크면 더한 저역에도 듣는다. 장치 화면의 이름은 Decay다 |
| 저역 보강만 듣기 | `Boom Audition` | Off/On (처음 Off) | 켜면 저역 보강이 만든 소리만 나간다. 확인할 때만 켜고 다시 끈다. 장치 화면에서는 헤드폰 버튼이다 |
| 음이름에 맞추기 | 없음 | - | 화면의 Force To Note는 `Boom Freq`를 가장 가까운 음에 맞춘다. 파라미터 목록에 없다. 음의 주파수를 계산해 `Boom Freq`에 쓴다 |
| 출력 음량 | `Output` | 0~1 (-40~3 dB, 처음 0 dB, raw 0.5가 -17 dB, 0.75가 -7 dB) | 처리된 소리의 크기. 장치 화면의 이름은 Output Gain이다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 처리된 소리만, 0 %는 원음만 나간다 |

## 헷갈리는 이름
- `Transients`를 0보다 작게 해도 어택이 무뎌지지 않는다. 줄어드는 것은 서스테인이다. "울림 줄여줘"나 "타이트하게"는 음수, "꽉 차게"는 양수다.
- `Boom Decay`는 `Boom Amt`가 0 %여도 듣는다. 킥의 꼬리만 줄이고 싶으면 `Boom Amt`는 그대로 두고 `Boom Decay`를 내린다.
- 음량이 둘이다. `Trim`을 내리면 디스토션도 약해진다. `Output`은 음색을 두고 크기만 바꾼다.
- `Compressor On`은 켜고 끄기뿐이다. 어택이나 비율을 만지려면 Compressor나 Glue Compressor를 쓴다.
- 찌그러뜨리는 파라미터가 둘이다. `Drive`는 전체, `Crunch`는 중역과 고역이다.

## 레시피
드럼 묶음에 힘 주기
가볍게 압축하고 어택을 살린다. 커진 만큼 출력을 내린다.

```json
{"Compressor On": {"item": "On"}, "Drive": {"norm": 0.25}, "Drive Type": {"item": "Soft"}, "Transients": 0.2, "Output": {"db": -3}}
```

타이트하게
울림과 저역의 꼬리를 줄인다.

```json
{"Drive": {"norm": 0.1}, "Transients": -0.4, "Boom Decay": {"norm": 0.4}}
```

킥에 무게 더하기
50 Hz 둘레를 보탠다. 주파수는 킥의 음높이에 맞춰 고친다.

```json
{"Boom Amt": {"norm": 0.25}, "Boom Freq": {"text": "50 Hz"}, "Boom Decay": {"norm": 0.5}, "Output": {"db": -2}}
```

거칠게 찌그러뜨려 섞기
세게 찌그러뜨리고 원음과 반씩 섞는다.

```json
{"Drive": {"norm": 0.6}, "Drive Type": {"item": "Hard"}, "Crunch": {"norm": 0.4}, "Damping Freq": {"text": "6 kHz"}, "Dry/Wet": {"norm": 0.5}, "Output": {"db": -4}}
```

## 한계
- 컴프레서의 어택, 릴리스, 비율, 메이크업은 정해져 있다.
- Force To Note와 Bass Meter는 장치 화면에만 있다.
- `Boom Audition`을 켠 채로 두면 드럼이 거의 들리지 않는다. 쓴 뒤에 꺼졌는지 `get_device`로 확인한다.
