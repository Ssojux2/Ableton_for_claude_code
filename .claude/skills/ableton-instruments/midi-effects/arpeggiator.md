# Arpeggiator

## 식별
- 키: `MidiArpeggiator`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 21개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.1 Arpeggiator, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 누르고 있는 화음의 음을 하나씩 정한 순서와 빠르기로 연주한다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. `Chord` 뒤에 두면 노트 하나로 만든 화음을 펼친다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
눌린 노트를 모아 `Style`의 순서로 늘어놓고, `Synced Rate`나 `Free Rate`의 간격으로 하나씩 내보낸다. 노트의 길이는 `Gate`가 정한다. 한 바퀴를 돌면 `Transp. Steps`의 수만큼 `Transp. Dist.`씩 옮겨서 되풀이한다. `Retrigger Mode`가 패턴을 처음부터 다시 시작하는 때를 정한다. 벨로시티를 켜면 정한 값까지 세기가 서서히 바뀐다. 처음 실으면 8분음표로 위로 올라가고 옮기기는 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 음의 순서 | `Style` | Up, Down, UpDown, DownUp, Up & Down, Down & Up, Converge, Diverge, Con & Diverge, Pinky Up, Pinky UpDown, Thumb Up, Thumb UpDown, Play Order, Chord Trigger, Random, Random Other, Random Once (처음 Up) | Play Order는 누른 순서다. Chord Trigger는 화음을 한꺼번에 되풀이해 친다. Random은 계속 새로 섞는다. Random Other는 모두 나오기 전에는 같은 음을 되풀이하지 않는다. Random Once는 한 번 섞은 순서를 입력이 바뀔 때까지 지킨다 |
| 시작 자리 옮기기 | `Offset` | -8~8 (처음 0) | 패턴을 그만큼 돌린다. 1이면 둘째 음부터 시작하고 첫 음이 맨 뒤로 간다 |
| 되풀이 횟수 | `Repeats` | 0~16 (raw 0이 ∞, 처음 ∞) | 패턴을 몇 번 연주하고 멈출지. 1이나 2면 기타를 긁는 느낌이 난다 |
| 템포에 맞추기 | `Sync On` | Off/On (처음 On) | On이면 `Synced Rate`를, Off면 `Free Rate`를 쓴다 |
| 빠르기(박자) | `Synced Rate` | 0~13 (1/128~1/1, 처음 raw 8이 1/8) | 음과 음 사이의 간격. 장치 화면의 이름은 Rate다. 잇단음 값(1/48, 1/6 등)이 사이에 있다 |
| 빠르기(시간) | `Free Rate` | 0~1 (10 ms~1 s, 처음 20 ms, raw 0.5가 100 ms) | 템포와 상관없는 간격. 처음에는 `Sync On`이 On이라 듣지 않는다. 장치 화면의 이름은 Rate다 |
| 스윙 | `Groove` | Straight, Swing 8, Swing 16, Swing 32 (처음 Straight) | 스윙을 더한다. 세기는 세트의 Global Groove Amount가 정한다 |
| 음의 길이 | `Gate` | 1~200 % (처음 50 %) | 간격에 대한 노트의 길이. 100 %를 넘으면 음이 겹쳐서 이어진다 |
| 다시 시작하는 때 | `Retrigger Mode` | Off, Note, Beat (처음 Off) | Off는 다시 시작하지 않는다. Note는 새 노트를 칠 때마다, Beat는 `Ret. Interval`마다 처음으로 돌아간다 |
| 다시 시작하는 간격 | `Ret. Interval` | 0~14 (1/16~4, 처음 raw 8이 1, raw 3.5가 1/4) | `Retrigger Mode`가 Beat일 때 쓴다. 매뉴얼은 마디나 박 단위라고 한다. 표시의 1은 한 마디로 본다 [미검증]. 장치 화면의 이름은 Interval이다 |
| 손을 떼도 이어가기 | `Hold On` | Off/On (처음 Off) | On이면 건반을 떼도 새 음을 누를 때까지 계속한다. 누른 채 다른 음을 더하면 패턴에 들어가고 같은 음을 다시 치면 빠진다 |
| 옮길 때의 음계 | `Tranpose Mode` | Chromatic, Major, Minor, Dorian, Mixolydian, Lydian, Phrygian 등 36개 (처음 Chromatic) | 옮긴 음을 이 음계에 맞춘다. 장치 화면의 이름은 Scale이다 |
| 옮길 때의 으뜸음 | `Tranpose Key` | C, C♯, D, D♯, E, F, F♯, G, G♯, A, A♯, B (처음 C) | 음계의 으뜸음. `Tranpose Mode`가 Chromatic이면 듣지 않는다(카탈로그의 state가 1이다). 장치 화면의 이름은 Root다 |
| 옮겨서 되풀이하는 횟수 | `Transp. Steps` | 0~8 (처음 0) | 옮긴 패턴을 몇 번 더 연주할지. 0이면 옮기지 않는다. 장치 화면의 이름은 Steps다 |
| 한 번에 옮기는 거리 | `Transp. Dist.` | -24~24 st (처음 +12 st) | 되풀이할 때마다 옮기는 거리. 양수는 위, 음수는 아래다. `Use Current Scale`이 On이면 스케일의 음도로 센다. 장치 화면의 이름은 Distance다 |
| 벨로시티 켜기 | `Velocity On` | Off/On (처음 Off) | On이어야 아래 세 파라미터가 듣는다 |
| 벨로시티가 바뀌는 시간 | `Velocity Decay` | 0~1 (10 ms~60 s, 처음 1 s, raw 0.5가 775 ms) | `Velocity Target`에 이르기까지의 시간. 장치 화면의 이름은 Decay다 |
| 벨로시티의 끝 값 | `Velocity Target` | 0~127 (처음 64) | 패턴의 세기가 다가가는 값. 0이면 점점 사라진다. 장치 화면의 이름은 Target이다 |
| 벨로시티 다시 시작 | `Vel. Retrigger` | Off/On (처음 Off) | On이면 패턴이 다시 시작할 때 세기의 변화도 처음부터 시작한다 |
| 클립의 스케일 따르기 | `Use Current Scale` | Off/On (처음 Off) | On이면 클립의 스케일을 쓴다. `Tranpose Mode`와 `Tranpose Key`는 쓸 수 없게 된다 |

## 헷갈리는 이름
- `Tranpose Mode`와 `Tranpose Key`는 Live의 이름에 s가 빠져 있다. 고쳐 쓰지 말고 이대로 쓴다.
- 빠르기가 둘이다. `Sync On`이 On이면 `Synced Rate`만, Off면 `Free Rate`만 듣는다.
- `Synced Rate`와 `Ret. Interval`은 항목이 아니라 숫자 파라미터다. `item`으로 쓰면 거부된다. `{"text": "1/16"}`으로 쓰고 결과의 표시를 확인한다. 숫자 16은 범위 밖이다.
- 다시 시작하는 스위치가 둘이다. `Retrigger Mode`는 음의 순서, `Vel. Retrigger`는 세기의 변화다.
- `Gate`는 노트의 길이다. 오디오 이펙트 `Gate`와 다르다.
- "두 옥타브로 펼쳐줘"는 `Transp. Steps`를 1로, `Transp. Dist.`를 12로 쓴다. `Transp. Dist.`만 바꾸면 `Transp. Steps`가 0이라 달라지지 않는다.
- `Repeats`는 같은 패턴의 횟수이고 `Transp. Steps`는 옮겨서 더 연주하는 횟수다.

## 레시피
두 옥타브 16분음표
화음을 위로 펼치고 한 옥타브 위에서 한 번 더 연주한다.

```json
{"Style": {"item": "Up"}, "Sync On": {"item": "On"}, "Synced Rate": {"text": "1/16"}, "Gate": 60, "Transp. Steps": 1, "Transp. Dist.": 12}
```

한 번 긁고 멈추기
새 노트를 칠 때마다 빠르게 한 번만 훑는다.

```json
{"Style": {"item": "Up"}, "Sync On": {"item": "Off"}, "Free Rate": {"text": "30 ms"}, "Repeats": 1, "Retrigger Mode": {"item": "Note"}, "Gate": 200}
```

사라지는 패턴
일정한 간격으로 세게 시작해서 점점 여려진다.

```json
{"Style": {"item": "Random Once"}, "Synced Rate": {"text": "1/16"}, "Retrigger Mode": {"item": "Beat"}, "Ret. Interval": 8, "Velocity On": {"item": "On"}, "Velocity Decay": {"text": "2 s"}, "Velocity Target": 0, "Vel. Retrigger": {"item": "On"}}
```

## 한계
- 연주 결과는 클립에 적히지 않는다. 클립의 노트를 읽으면 원래 화음만 보인다.
- 스윙의 세기는 장치 밖의 값이다. Live 화면의 이름은 Global Groove Amount다.
- 매뉴얼은 `Style`의 이름마다 뜻을 풀지 않는다. Converge, Pinky Up, Thumb Up 등은 장치 화면의 패턴 그림을 보거나 들어서 고른다.
