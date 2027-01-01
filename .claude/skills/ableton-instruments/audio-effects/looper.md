# Looper

## 식별
- 키: `Looper`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 9개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.25 Looper, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 출처(장치 속성): Cycling '74 Live Object Model, LooperDevice, https://docs.cycling74.com/apiref/lom/looperdevice/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어오는 소리를 녹음해 바로 되풀이하고 그 위에 겹쳐 녹음한다. 연주하면서 층을 쌓는 루프 페달과 같다.
- 놓는 자리: 연주를 받는 오디오 트랙이나 악기 뒤에 직접 넣는다. 리턴에 두면 `Monitor`를 Never로 한다.
- 레벨: 음량 파라미터가 없다. 겹칠수록 소리가 커진다. 트랙 음량으로 맞추거나 `Feedback`을 내려 옛 층을 줄인다.
- Dry/Wet: 없음. 들어오는 소리가 들릴지는 `Monitor`로 정한다.

## 신호 흐름
들어온 소리는 `Monitor`에 따라 바로 나가거나 막힌다. `State`가 Record면 버퍼에 새로 녹음하고, Overdub면 재생하면서 겹쳐 녹음한다. 버퍼의 소리는 `Speed`와 `Reverse`를 거쳐 나온다. Live가 재생 중이면 상태는 `Quantization`이 정한 박자에서 바뀐다. Live가 멈춰 있으면 바로 바뀐다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 녹음과 재생 | `State` | Stop, Record, Play, Overdub (처음 Stop) | Record는 버퍼에 있던 것을 덮어쓰고 새로 녹음한다. Overdub는 겹쳐 녹음한다. Play는 재생만 한다. Stop은 멈춘다 |
| 옛 층이 남는 양 | `Feedback` | 0~1 (0~100 %, 처음 100 %) | Overdub 동안 앞에 녹음한 소리를 얼마나 남길지. 50 %면 한 바퀴마다 절반으로 작아진다. 바꾼 값은 다음 바퀴부터 듣고, Play에서는 듣지 않는다 |
| 거꾸로 재생 | `Reverse` | Off/On (처음 Off) | 녹음한 소리를 뒤에서부터 재생한다. 켠 동안 겹친 소리는 바로 재생되고, 끄면 거꾸로 재생된다 |
| 들어오는 소리 듣기 | `Monitor` | Always, Never, Rec/OVR, Rec/OVR/Stop (처음 Always) | Always는 늘 들린다. Never는 들리지 않는다. Rec/OVR은 녹음과 겹치기 동안만, Rec/OVR/Stop은 Play가 아닐 때만 들린다. 장치 화면의 이름은 Input -> Output이다 |
| 재생 속도 | `Speed` | -36~36 (처음 0) | 속도를 바꾸면 음높이도 함께 바뀐다. 화면의 화살표는 한 옥타브씩 움직인다. 단위는 반음으로 보고, -12면 반 속도다 [미검증] |
| 바뀌는 박자 | `Quantization` | Global, None, 8 Bars, 4 Bars, 2 Bars, 1 Bar, 1/2, 1/2T, 1/4, 1/4T, 1/8, 1/8T, 1/16, 1/16T, 1/32 (처음 Global) | 상태, 속도 화살표, `Reverse`가 바뀌는 시점. Global은 Live의 실행 퀀타이즈를 따른다 |
| 곡의 재생과 잇기 | `Song Control` | None, Start Song, Start & Stop Song (처음 Start Song) | Start Song은 Play나 Overdub가 될 때 곡을 재생한다. Start & Stop Song은 Stop일 때 곡도 멈춘다. None은 곡에 영향을 주지 않는다 |
| 템포 맞추기 | `Tempo Control` | None, Follow song tempo, Set & Follow song tempo (처음 Set & Follow song tempo) | Follow는 루프가 곡의 템포를 따라간다. Set & Follow는 녹음한 길이로 곡의 템포까지 바꾼다. None은 서로 따로 간다 |
| 녹음 길이 정하기 | 없음 | - | 화면의 Record Length에서 마디 수를 고른다. 장치의 속성에도 있다. `record_length_list`가 목록, `record_length_index`가 고른 번호, `overdub_after_record`가 녹음 뒤에 할 일이다. `lom_get`으로 읽는다. `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증] |
| 버퍼 길이와 템포 보기 | 없음 | - | 장치의 속성 `loop_length`, `tempo`를 `lom_get`으로 읽는다 |
| 지우기, 되돌리기, 두 배, 절반 | 없음 | - | 화면의 Clear, Undo, ×2, ÷2 단추다. bridge의 `lom_call`이 허용하지 않으므로 사용자가 누른다 |
| 녹음한 소리 꺼내기 | 없음 | - | 사용자가 화면의 Drag me!를 트랙으로 끌어 클립으로 만든다 |

## 헷갈리는 이름
- `Feedback`은 딜레이의 피드백과 다르다. 되풀이 횟수가 아니라 겹쳐 녹음할 때 옛 소리를 남기는 비율이다. 재생만 하는 동안은 바꿔도 소리가 그대로다.
- `State`의 Record와 Overdub는 다르다. Record를 다시 쓰면 지금까지의 루프가 사라진다. 층을 더하려면 Overdub를 쓴다.
- `Monitor`는 트랙의 모니터 설정이 아니다. 이 장치를 지나는 입력만 정한다.
- `Tempo Control`의 처음 값은 곡의 템포를 바꿀 수 있다. 이미 만든 세트에서는 녹음하기 전에 Follow song tempo로 바꾼다.

## 레시피
만든 곡에 맞춰 녹음할 준비
곡의 템포와 재생을 건드리지 않고 마디에 맞춰 녹음한다. 녹음을 시작할 때 `State`를 따로 쓴다.

```json
{"Tempo Control": {"item": "Follow song tempo"}, "Song Control": {"item": "None"}, "Quantization": {"item": "1 Bar"}, "Monitor": {"item": "Always"}, "Feedback": {"norm": 1.0}}
```

서서히 사라지는 층
겹쳐 녹음할 때마다 옛 층이 조금씩 작아진다. 루프가 이미 있을 때 쓴다.

```json
{"Feedback": {"norm": 0.7}, "State": {"item": "Overdub"}}
```

느리게 거꾸로
녹음한 루프를 한 옥타브 낮춰 거꾸로 돌린다.

```json
{"State": {"item": "Play"}, "Speed": -12, "Reverse": {"item": "On"}}
```

## 한계
- `State`에 Record를 쓰면 버퍼의 소리가 사라진다. 쓰기 전에 사용자에게 묻는다.
- 녹음은 들어오는 소리가 있어야 한다. 연주와 입력 고르기는 사용자가 한다.
- 도구로 `State`를 쓸 때도 `Quantization`을 따르는지는 확인하지 못했다 [미검증]. 쓴 값을 바로 다시 읽으면 옛 상태가 나올 수 있다.
