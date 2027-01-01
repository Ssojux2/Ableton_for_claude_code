# Scale

## 식별
- 키: `MidiScale`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 20개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.7 Scale, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어온 노트를 정한 음계의 음으로 바꾼다. 틀린 음을 막거나 장조의 멜로디를 단조로 바꿀 때 쓴다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. `Random`이나 `Chord`가 만든 음을 음계에 맞추려면 그 뒤에 둔다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
노트의 음이름을 보고 표에서 짝이 되는 음으로 바꾼다. 표는 으뜸음에서 센 반음 열두 개를 저마다 어느 음으로 내보낼지 적은 것이다. `Lowest`와 `Range`로 정한 음역 밖의 노트는 그대로 지나간다. `Transpose`가 반음으로 옮긴다. 처음 실으면 음계가 User이고 열두 음이 모두 제자리라서 아무것도 바뀌지 않는다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 으뜸음 | `Base` | 0~11 (raw 0이 C, 11이 B, 처음 C) | 음계의 으뜸음. C에서 센 반음 수다(2가 D, 5가 F, 9가 A) |
| 음계 | `InternalScale` | User, Major, Minor, Dorian, Mixolydian, Lydian, Phrygian, Locrian, Whole Tone, Minor Blues, Minor Pentatonic, Major Pentatonic, Harmonic Minor 등 36개 (처음 User) | 미리 만든 음계를 고른다. User면 표를 직접 만든다. 장치 화면의 이름은 Scale Name이다 |
| 클립의 스케일 따르기 | `Use Current Scale` | Off/On (처음 Off) | On이면 클립의 으뜸음과 음계를 쓴다. `Base`와 `InternalScale`은 쓸 수 없게 된다 |
| 옮기기 | `Transpose` | -36~36 st (처음 0 st) | 반음으로 옮긴다. 음역을 정했으면 그 안의 노트만 옮긴다 |
| 가까운 쪽으로 접기 | `Fold` | Off/On (처음 Off) | User에서만 듣는다. 바뀐 음이 원래 음에서 6반음 넘게 떨어지면 옥타브를 바꿔 가까운 쪽으로 보낸다 |
| 바꿀 음역의 가장 낮은 음 | `Lowest` | 0~127 (C-2~G8, 처음 C-2) | 음역의 아래 끝. raw가 MIDI 음 번호다. 60이 C3이다 |
| 바꿀 음역의 넓이 | `Range` | 0~128 (0~+128 st, 처음 +128 st) | `Lowest`에서 위로 몇 반음까지 바꿀지 |
| 음마다 내보낼 음 | `Map 0`, `Map 1`, `Map 2`, `Map 3`, `Map 4`, `Map 5`, `Map 6`, `Map 7`, `Map 8`, `Map 9`, `Map 10`, `Map 11` | -1~12 (처음은 번호와 같은 값) | 화면의 표다. 번호는 `Base`에서 센 들어온 음의 반음 수, 값은 내보낼 음의 반음 수로 본다. -1은 소리를 내지 않는 것, 12는 한 옥타브 위의 으뜸음으로 본다. 이름과 범위로 짐작했다 [미검증] |

## 헷갈리는 이름
- 음계를 고르는 이름은 `InternalScale`이다. `Scale Name`이나 `Scale`이 아니다. 공백도 없다.
- `Base`에 음 이름을 쓰지 않는다. 항목이 없는 숫자 파라미터라서 `item`은 거부된다. `text`도 음 이름을 읽지 못한다. C에서 센 반음 수를 숫자로 쓴다.
- `Lowest`도 음 이름 대신 MIDI 음 번호를 숫자로 쓴다.
- 이 장치의 음역 밖 노트는 그대로 지나간다. `Pitch`의 Block처럼 없어지지 않는다.
- `Transpose`는 노트를 통째로 옮기고 `Base`는 음계의 으뜸음을 바꾼다. C 장조 멜로디를 G 장조로 옮기는 것은 `Transpose` 7이다. 노트는 제자리에 두고 G 장조에 없는 음만 고치는 것은 `Base` 7과 Major다.
- `Fold`는 여기서 켜고 끄는 스위치다. `Pitch`에서는 `Mode`의 항목이고 뜻도 다르다.

## 레시피
A 마이너로 맞추기
어떤 노트가 와도 A 마이너의 음으로 나간다.

```json
{"Base": 9, "InternalScale": {"item": "Minor"}}
```

D 마이너 펜타토닉
음이 다섯 개라서 `Random` 뒤에 두어도 잘 어울린다.

```json
{"Base": 2, "InternalScale": {"item": "Minor Pentatonic"}}
```

세트의 스케일 따르기
클립에 스케일이 정해져 있을 때 쓴다. 키를 바꾸면 함께 따라간다.

```json
{"Use Current Scale": {"item": "On"}}
```

## 한계
- 클립의 노트는 바뀌지 않는다.
- 드럼 랙 앞에 두지 않는다. 노트가 바뀌어 다른 패드가 울린다.
- `InternalScale`을 고르면 `Map 0`~`Map 11`의 값이 함께 바뀌는지, 미리 만든 음계에서 `Map`을 쓰면 User로 바뀌는지 확인하지 못했다 [미검증]. 직접 만들 때는 먼저 `InternalScale`을 User로 두고, 쓴 뒤에 `get_device`로 다시 읽는다.
- `Transpose`가 표를 거치기 전에 걸리는지 뒤에 걸리는지는 매뉴얼에 없다 [미검증].
