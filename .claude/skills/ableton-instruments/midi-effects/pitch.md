# Pitch

## 식별
- 키: `MidiPitcher`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 9개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.5 Pitch, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어온 노트를 통째로 옮긴다. 정한 음역 밖의 노트를 막거나 안으로 접을 때도 쓴다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. 드럼 랙 앞에 두면 다른 패드가 울리므로 쓰지 않는다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 노트를 `Pitch`만큼 옮기고, `Lowest`와 `Range`로 정한 음역에 들지 않는 노트를 `Mode`대로 처리해서 내보낸다. 음역을 옮기기 전의 음으로 보는지 옮긴 뒤의 음으로 보는지는 매뉴얼에 없다 [미검증]. 처음 실으면 옮기는 양이 0이고 음역이 전체라서 그대로 지나간다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 옮기는 양(반음) | `Pitch` | -128~128 st (처음 0 st) | 노트를 반음으로 옮긴다. raw가 반음 수다 |
| 옮기는 양(음도) | `Pitch Scale Degrees` | -30~30 sd (처음 0 sd) | `Use Current Scale`이 On일 때 스케일의 음도로 옮긴다 |
| 클립의 스케일 따르기 | `Use Current Scale` | Off/On (처음 Off) | On이면 옮기는 양과 걸음의 크기를 음도로 센다 |
| 음역의 가장 낮은 음 | `Lowest` | 0~127 (C-2~G8, 처음 C-2) | 지나갈 수 있는 음역의 아래 끝. raw가 MIDI 음 번호다. 60이 C3이다 |
| 음역의 넓이 | `Range` | 0~127 (0~+127 st, 처음 +127 st) | `Lowest`에서 위로 몇 반음까지인지 |
| 음역 밖의 노트 | `Mode` | Block, Fold, Limit (처음 Block) | Block은 없앤다. Fold는 음역 안으로 옮긴다. Limit은 아래로 벗어나면 가장 낮은 음으로, 위로 벗어나면 가장 높은 음으로 바꾼다 |
| 버튼 한 번의 크기(반음) | `Step Width` | 1~48 st (처음 12 st) | 화면의 Step Up과 Step Down 버튼이 한 번에 옮기는 양 |
| 버튼 한 번의 크기(음도) | `Step Width Scale Degrees` | 1~30 sd (처음 7 sd) | `Use Current Scale`이 On일 때의 버튼 한 번의 크기 |
| 한 걸음 올리고 내리기 | 없음 | - | 화면의 Step Up, Step Down 버튼. 도구로는 `Pitch`에 값을 바로 쓴다 |

## 헷갈리는 이름
- 장치 이름과 파라미터 이름이 같다. 옮기는 양은 `Pitch`다. `Transpose`라는 이름은 없다.
- `Step Width`를 바꿔도 소리는 달라지지 않는다. 버튼을 누를 때의 크기일 뿐이다.
- `Lowest`에 음 이름을 `text`로 쓰지 않는다. bridge가 "C2"를 숫자 2로 읽는다. MIDI 음 번호를 숫자로 쓴다.
- `Range`는 가장 높은 음이 아니라 `Lowest`에서 잰 넓이다.
- 오디오의 음정을 바꾸는 장치가 아니다. 오디오는 `Shifter`를 쓴다.

## 레시피
한 옥타브 내리기
클립을 고치지 않고 들리는 음만 내린다.

```json
{"Pitch": -12}
```

베이스 음역에 모으기
C1부터 한 옥타브 안으로 접는다. 음역 밖의 노트가 옥타브를 바꿔 들어온다.

```json
{"Mode": {"item": "Fold"}, "Lowest": 36, "Range": 12}
```

스케일의 3도 위
클립에 스케일이 정해져 있을 때 쓴다. 스케일 안의 음으로만 옮긴다.

```json
{"Use Current Scale": {"item": "On"}, "Pitch Scale Degrees": 2}
```

## 한계
- 클립의 노트는 바뀌지 않는다. 노트 자체를 옮기려면 `transform_notes`를 쓴다.
- 원래 음과 옮긴 음을 함께 낼 수 없다. 그것은 `Chord`가 한다.
- 울리고 있는 노트에 `Pitch`를 바꾸면 그 노트가 어떻게 되는지 확인하지 못했다 [미검증].
