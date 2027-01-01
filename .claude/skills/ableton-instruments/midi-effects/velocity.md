# Velocity

## 식별
- 키: `MidiVelocity`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.8 Velocity, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 노트의 벨로시티를 바꾼다. 세기를 고르게 하거나, 무작위로 흔들거나, 여린 노트를 없앨 때 쓴다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. `Arpeggiator`나 `Chord`가 만든 노트도 바꾸려면 그 뒤에 둔다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 벨로시티 가운데 `Lowest`와 `Range`로 정한 구간을 본다. 구간 밖의 노트는 `Mode`대로 처리한다. 구간 안의 값은 `Drive`와 `Compand`로 휜 곡선을 지나 `Out Low`와 `Out Hi` 사이의 값으로 나간다. `Random`이 여기에 무작위 변화를 더한다. 처음 실으면 1~127이 거의 그대로 지나간다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 전체를 세게, 여리게 | `Drive` | -1~1 (처음 0) | 양수면 노트 대부분이 세지고 음수면 여려진다 |
| 세기 차이 벌리기, 좁히기 | `Compand` | -1~1 (처음 0) | 양수면 센 쪽과 여린 쪽으로 벌어진다. 음수면 가운데로 모인다 |
| 무작위 변화 | `Random` | 0~64 (처음 0) | 벨로시티를 위아래로 이 값까지 흔든다. `Out Low`와 `Out Hi`를 넘지 않는다 |
| 구간 밖의 노트 | `Mode` | Clip, Gate, Fixed (처음 Clip) | Clip은 구간의 끝 값으로 맞춘다. Gate는 그 노트를 없앤다. Fixed는 모든 노트를 `Out Hi`로 만든다 |
| 무엇을 바꿀지 | `Operation` | Velocity, Rel. Vel., Both (처음 Both) | Velocity는 칠 때, Rel. Vel.은 뗄 때, Both는 둘 다 바꾼다 |
| 나가는 가장 센 값 | `Out Hi` | 0~127 (처음 127) | 나가는 벨로시티의 위 끝. Fixed에서는 이 값으로 고정된다 |
| 나가는 가장 여린 값 | `Out Low` | 0~127 (처음 1) | 나가는 벨로시티의 아래 끝 |
| 들어오는 구간의 시작 | `Lowest` | 0~127 (처음 1) | 이 값부터 구간으로 본다 |
| 들어오는 구간의 크기 | `Range` | 0~127 (처음 127) | `Lowest`와 함께 구간을 정한다. 구간의 넓이인지 위 끝의 값인지는 매뉴얼에 분명하지 않다 [미검증] |
| 곡선 보기 | 없음 | - | 화면의 그래프. 가로가 들어온 값, 세로가 나가는 값이다 |

## 헷갈리는 이름
- `Random`은 여기서 세기를 흔드는 파라미터다. 음높이를 바꾸는 장치 `Random`과 다르다.
- `Lowest`와 `Range`는 들어오는 값이고 `Out Low`와 `Out Hi`는 나가는 값이다. "너무 여린 노트를 키워줘"는 `Out Low`를 올린다. "여린 노트를 없애줘"는 `Mode`를 Gate로 하고 `Lowest`를 올린다.
- `Drive`는 찌그러뜨리는 것이 아니다. 벨로시티를 올리고 내린다.
- "세기를 고르게"는 `Compand`를 음수로 한다. 양수는 반대다.
- 벨로시티가 낮아져도 소리가 그대로면 악기가 벨로시티에 반응하지 않게 되어 있는 것이다. 악기 쪽을 본다.

## 레시피
사람이 친 것처럼
벨로시티를 조금씩 흔들고 너무 세거나 여리지 않게 막는다.

```json
{"Random": 12, "Out Low": 40, "Out Hi": 115}
```

모두 같은 세기
모든 노트를 100으로 친다. 뗄 때의 벨로시티는 그대로 둔다.

```json
{"Mode": {"item": "Fixed"}, "Operation": {"item": "Velocity"}, "Out Hi": 100}
```

세기 차이 좁히기
가운데로 모으고 여린 노트를 올린다.

```json
{"Compand": -0.4, "Out Low": 50, "Out Hi": 110}
```

여린 노트 없애기
30보다 여린 노트를 내보내지 않는다.

```json
{"Mode": {"item": "Gate"}, "Lowest": 30, "Range": 127}
```

## 한계
- 클립에 적힌 벨로시티는 바뀌지 않는다. 노트 자체를 바꾸려면 `modify_notes`나 `transform_notes`를 쓴다.
- Fixed에서도 `Random`이 듣는지, `Out Low`를 `Out Hi`보다 높게 두면 곡선이 뒤집히는지는 매뉴얼에 없다 [미검증].
- 음량을 맞추는 장치가 아니다. 트랙 음량은 `set_track`, 악기 음량은 악기의 파라미터로 바꾼다.
