# Note Length

## 식별
- 키: `MidiNoteLength`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.4 Note Length, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 노트의 길이를 모두 같게 만든다. 건반을 뗄 때 소리가 나게 하거나 음을 다음 음까지 이을 때도 쓴다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. 노트를 만드는 `Arpeggiator`의 길이를 바꾸려면 그 뒤에 둔다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 노트의 시작이나 끝을 신호로 삼아 새 길이의 노트를 내보낸다. 길이는 시간이나 박자로 정하고 `Gate`의 비율을 곱한다. 처음 실으면 노트의 시작에 반응하고 길이는 모두 100 ms가 된다. 그래서 싣는 것만으로 긴 음이 짧게 끊긴다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 시작과 끝 가운데 고르기 | `Trigger Source` | Off/On (처음 Off) | Off면 노트가 시작할 때, On이면 노트가 끝날 때 소리가 난다. 처음 상태에서 Note Off 전용 파라미터가 듣지 않는 것(카탈로그의 state가 1)으로 Off가 노트의 시작이라고 보았다 [미검증] |
| 음 잇기 | `Latch` | Off/On (처음 Off) | Note On이면 다음 노트가 올 때까지 음을 잇는다. Note Off면 건반과 페달을 모두 뗀 뒤 새 Note Off가 와야 소리가 난다. 켜면 길이와 `Gate`가 듣지 않는다 |
| 길이를 박자로 정하기 | `Sync On` | Off/On (처음 Off) | On이면 `Synced Length`를, Off면 `Time Length`를 쓴다. 장치 화면의 이름은 Time Mode다 |
| 길이(박자) | `Synced Length` | 0~9 (0~1/4, 처음 1/24, raw 9가 1/4) | 박자로 정한 길이. 장치 화면의 이름은 Length다 |
| 길이(시간) | `Time Length` | 0~1 (10 ms~60 s, 처음 100 ms, raw 0.5가 775 ms) | 시간으로 정한 길이. 장치 화면의 이름은 Length다 |
| 길이의 비율 | `Gate` | 1~200 % (처음 100 %) | 정한 길이에 곱한다. 50 %면 절반, 200 %면 두 배다 |
| 뗄 때의 벨로시티 쓰기 | `Release Velocity` | 0~100 % (처음 0 %) | Note Off에서만 듣는다. 칠 때와 뗄 때의 벨로시티를 어떻게 섞을지 정한다. 뗄 때의 벨로시티를 보내지 않는 건반이면 0 %로 둔다 |
| 누르는 동안 여려지기 | `Decay Time` | 0~1 (10 ms~60 s, 처음 60 s) | Note Off에서만 듣는다. 누른 뒤 벨로시티가 0까지 줄어드는 시간. 떼는 순간의 값으로 소리가 난다 |
| 음높이로 시간 바꾸기 | `Decay Key Scale` | -1~1 (처음 0) | Note Off에서만 듣는다. 양수면 C3보다 낮은 음은 길어지고 높은 음은 짧아진다. 음수면 반대다. 장치 화면의 이름은 Key Scale이다 |

## 헷갈리는 이름
- `Trigger Source`는 입력을 켜는 스위치가 아니다. Note On과 Note Off를 고르는 것이다.
- `Decay Time`은 음의 길이가 아니라 벨로시티가 줄어드는 시간이다. 길이는 `Time Length`나 `Synced Length`다.
- `Gate`는 길이에 곱하는 비율이다. Arpeggiator의 `Gate`는 음 사이의 간격에 대한 비율이다.
- `Synced Length`는 항목이 아니라 숫자 파라미터다. `{"text": "1/4"}`로 쓴다. 가장 긴 값이 1/4이다. 더 길게 하려면 `Gate`를 올리거나 `Time Length`를 쓴다.

## 레시피
짧게 끊기
모든 노트를 60 ms로 만든다.

```json
{"Sync On": {"item": "Off"}, "Time Length": {"text": "60 ms"}, "Gate": 100}
```

박자에 맞춘 길이
1/4의 절반 길이로 맞춘다. 템포가 바뀌어도 따라간다.

```json
{"Sync On": {"item": "On"}, "Synced Length": {"text": "1/4"}, "Gate": 50}
```

다음 음까지 잇기
음 사이의 빈틈을 없앤다. 마지막 음을 멈추는 방법은 사용자가 확인한다.

```json
{"Latch": {"item": "On"}}
```

## 한계
- 들어온 노트의 길이에 비례해 늘리거나 줄일 수 없다. 클립에 적힌 노트의 길이는 `modify_notes`로 바꾼다.
- 길이는 악기의 릴리스와 따로다. 릴리스가 긴 악기는 노트를 짧게 해도 여운이 남는다.
- `Synced Length`의 가장 작은 표시는 0이다. 그때 소리가 나는지 확인하지 못했다 [미검증].
