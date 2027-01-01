# Chord

## 식별
- 키: `MidiChord`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 29개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.3 Chord, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 노트 하나에 음을 여섯 개까지 더해 화음을 만든다. 옥타브를 겹치거나 화음을 긁듯이 어긋나게 칠 때도 쓴다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. 화음을 펼치려면 이 장치 뒤에 `Arpeggiator`를 둔다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 노트에 여섯 자리의 음을 더해 함께 내보낸다. 자리마다 얼마나 떨어진 음인지, 얼마나 세게 칠지, 얼마나 자주 나올지를 정한다. `Strum`이 0이 아니면 음들이 차례로 나온다. 처음 실으면 여섯 자리가 모두 0이고 꺼진 상태다. 그래서 값을 정하기 전에는 소리가 달라지지 않는다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 더할 음(반음) | `Shift1`, `Shift2`, `Shift3`, `Shift4`, `Shift5`, `Shift6` | -36~36 st (처음 0 st) | 들어온 노트에서 떨어진 반음 수. raw가 반음 수다. 4와 7이면 장화음이다. 이미 있는 음과 같으면 그 자리는 꺼진다. 처음의 0도 꺼진 상태다 |
| 더할 음(음도) | `Shift1 Scale Degrees`, `Shift2 Scale Degrees`, `Shift3 Scale Degrees`, `Shift4 Scale Degrees`, `Shift5 Scale Degrees`, `Shift6 Scale Degrees` | -36~36 sd (처음 0 sd) | `Use Current Scale`이 On일 때 쓴다. 스케일의 음도로 센다. 2와 4면 그 스케일의 3화음이다 |
| 자리마다 세기 | `Velocity1`, `Velocity2`, `Velocity3`, `Velocity4`, `Velocity5`, `Velocity6` | 0.01~2 (1~200 %, raw 1이 100 %, 처음 100 %) | 들어온 노트의 벨로시티에 대한 비율 |
| 자리마다 나올 확률 | `Chance1`, `Chance2`, `Chance3`, `Chance4`, `Chance5`, `Chance6` | 0~1 (0~100 %, 처음 100 %) | 그 음이 나올 확률. 100 %면 늘 나온다 |
| 어긋나게 치기 | `Strum` | -20~20 (-400~400 ms, 처음 0 ms, raw 10이 100 ms) | 화음의 음과 음 사이를 벌려 차례로 친다. 양수면 원래 음부터 1, 2, … 6 순서다. 음수면 거꾸로다. 표시된 시간은 전체가 아니라 음 사이의 간격으로 읽었다 [미검증] |
| 긁는 빠르기의 변화 | `Strum Tension` | -100~100 % (처음 0 %) | 양수면 느리게 시작해 빨라진다. 음수면 빠르게 시작해 느려진다. `Strum`이 0이면 듣지 않는다. 장치 화면의 이름은 Tension이다 |
| 긁는 동안의 세기 변화 | `Strum Crescendo` | -100~100 % (처음 0 %) | 양수면 뒤의 음이 세지고 음수면 여려진다. `Strum`이 0이면 듣지 않는다. 장치 화면의 이름은 Crescendo다 |
| 클립의 스케일 따르기 | `Use Current Scale` | Off/On (처음 Off) | On이면 반음 대신 클립 스케일의 음도로 음을 정한다 |
| 건반으로 화음 배우기 | 없음 | - | 화면의 Learn. 누른 첫 음이 기준이 되고 나머지가 자리에 들어간다. 사용자가 한다 |
| 겹친 음도 치기, 음별 표현 보내기 | 없음 | - | 장치의 오른쪽 클릭 메뉴에 있다. 긁을 때 같은 음도 칠지, MPE 데이터를 더한 음에도 보낼지 정한다 |

## 헷갈리는 이름
- 파라미터 이름에 공백이 없다. `Shift1`, `Velocity1`, `Chance1`이다.
- `Use Current Scale`이 Off면 `Shift1`~`Shift6`을, On이면 이름에 `Scale Degrees`가 붙은 쪽을 쓴다. 화음의 3음이 장조와 단조에서 저절로 맞아야 하면 On으로 한다.
- 반음은 0부터, 음도도 0부터 센다. 장3도는 4 st이고, 스케일의 셋째 음은 2 sd다.
- `Velocity1`에 숫자 80을 쓰면 범위 밖이다. `{"text": "80 %"}`나 0.8을 쓴다.
- `Strum`의 raw는 ms가 아니다. `{"text": "30 ms"}`로 쓴다.
- 들어온 원래 음은 자리에 없다. 원래 음만 빼거나 여리게 하는 파라미터가 없다.

## 레시피
단7화음
노트 하나로 m7 화음을 친다. 더한 음을 조금 여리게 한다.

```json
{"Shift1": 3, "Shift2": 7, "Shift3": 10, "Velocity1": {"text": "80 %"}, "Velocity2": {"text": "80 %"}, "Velocity3": {"text": "70 %"}}
```

스케일을 따르는 3화음
어느 음을 쳐도 클립의 스케일 안에서 3화음이 된다. 클립에 스케일이 정해져 있어야 한다.

```json
{"Use Current Scale": {"item": "On"}, "Shift1 Scale Degrees": 2, "Shift2 Scale Degrees": 4}
```

긁는 장화음
아래에서 위로 음마다 20 ms씩 늦게 친다. 위의 음이 조금 여려진다.

```json
{"Shift1": 4, "Shift2": 7, "Shift3": 12, "Strum": {"text": "20 ms"}, "Strum Crescendo": -20}
```

가끔 나오는 옥타브
한 옥타브 위의 음이 세 번에 한 번쯤 여리게 나온다.

```json
{"Shift1": 12, "Velocity1": {"text": "60 %"}, "Chance1": {"norm": 0.35}}
```

## 한계
- 만든 화음은 클립에 적히지 않는다. 클립에 노트로 남기려면 `compose_chords`나 `add_notes`를 쓴다.
- 원래 음이 늘 함께 나오는지 매뉴얼이 따로 말하지 않는다. 설명과 예로 보면 나온다 [미검증].
