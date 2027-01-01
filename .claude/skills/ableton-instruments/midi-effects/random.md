# Random

## 식별
- 키: `MidiRandom`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 7개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.6 Random, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어온 노트의 음높이를 무작위나 정한 순서로 바꾼다. 되풀이되는 패턴에 변화를 준다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. 바뀐 음을 음계에 맞추려면 바로 뒤에 `Scale`을 둔다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
노트가 들어올 때마다 `Chance`의 확률로 음높이를 바꾼다. 고를 수 있는 음은 `Choices`개이고 `Interval` 반음씩 떨어져 있다. `Mode`가 Rnd면 그 가운데 아무 음이나 고르고, Alt면 원래 음부터 차례로 돌아간다. 방향은 `Sign`이 정한다. 처음 실으면 `Chance`가 0 %라서 아무것도 바뀌지 않는다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 바뀔 확률 | `Chance` | 0~1 (0~100 %, 처음 0 %) | 노트의 음높이가 바뀌는 확률. `Mode`가 Alt면 순서에서 다음 음으로 넘어가는 확률이다. 0 %면 그대로 지나간다 |
| 고를 음의 수 | `Choices` | 1~24 (처음 12) | 바뀔 수 있는 음이 몇 가지인지 |
| 음 사이의 간격 | `Interval` | 1~24 (처음 1) | 고를 음들이 몇 반음씩 떨어져 있는지. `Choices`를 곱하면 전체 폭이다 |
| 바뀌는 방향 | `Sign` | Add, Sub, Bi (처음 Add) | Add는 위로만, Sub는 아래로만, Bi는 양쪽으로 바꾼다 |
| 고르는 방식 | `Mode` | Rnd, Alt (처음 Rnd) | Rnd는 무작위다. Alt는 정해진 순서로 돌아간다. 매뉴얼의 예로 보면 Rnd에서 고르는 음에는 원래 음이 없고, Alt의 순서에는 원래 음이 들어 있다 |
| 클립의 스케일 따르기 | `Use Current Scale` | Off/On (처음 Off) | On이면 바뀐 음이 클립의 스케일 안에 들어간다 |
| 바뀐 방향 보기 | 없음 | - | 화면의 +, 0, − 불빛. 노트가 올라갔는지 그대로인지 내려갔는지 보인다 |

## 헷갈리는 이름
- 장치 `Velocity`의 `Random`은 세기를 흔드는 파라미터다. 이 장치는 음높이만 바꾼다.
- `Interval`은 시간이 아니라 반음 수다.
- `Choices`가 12이고 `Interval`이 1이면 한 옥타브 안의 아무 반음이나 나온다. `Choices`가 1이고 `Interval`이 12면 옥타브 위의 음 하나만 나온다.
- "가끔만 바꿔줘"는 `Chance`를 낮춘다. `Choices`를 줄이는 것은 바뀔 음의 가짓수를 줄이는 것이다.

## 레시피
옥타브 튀기
네 번에 한 번쯤 한 옥타브 위로 바뀐다. 화음이 깨지지 않는다.

```json
{"Chance": {"norm": 0.25}, "Choices": 1, "Interval": 12, "Sign": {"item": "Add"}, "Mode": {"item": "Rnd"}}
```

스케일 안에서 흔들기
클립에 스케일이 정해져 있을 때 쓴다. 위아래로 바뀐다.

```json
{"Chance": {"norm": 0.5}, "Choices": 7, "Interval": 1, "Sign": {"item": "Bi"}, "Use Current Scale": {"item": "On"}}
```

두 음을 번갈아
같은 노트를 되풀이하면 그 음과 장2도 위의 음이 번갈아 나온다.

```json
{"Chance": {"norm": 1.0}, "Choices": 2, "Interval": 2, "Sign": {"item": "Add"}, "Mode": {"item": "Alt"}}
```

## 한계
- 나온 음을 되돌려 읽거나 같은 결과를 다시 얻을 수 없다. 남기려면 사용자가 이 트랙의 MIDI를 다른 트랙에 녹음한다.
- 드럼 랙 앞에 두면 다른 패드가 울린다.
- `Use Current Scale`이 On일 때 `Interval`을 반음으로 세는지 음도로 세는지는 확인하지 못했다 [미검증].
