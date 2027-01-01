# Shifter

## 식별
- 키: `Shifter`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 36개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.35 Shifter, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 소리의 음정을 반음으로 옮기거나(Pitch), 모든 주파수를 같은 Hz만큼 밀거나(Freq), 링 모듈레이션을 만든다(Ring). 화음이나 드럼에도 쓴다.
- 놓는 자리: 바꿀 트랙에 직접 넣는다. 드럼을 겹칠 때는 드럼 트랙을 복제해서 복제한 쪽에 넣는다.
- 레벨: 출력 파라미터가 없다. `Delay Feedback`과 `RM Drive Gain`을 올리면 커지므로 트랙 볼륨으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 처음 값은 100 %다. Freq의 페이징은 50 %에서 가장 크다.

## 신호 흐름
들어온 소리의 음정이나 주파수를 `Mode`가 고른 방식으로 옮긴다. 옮기는 양은 모드마다 다른 파라미터가 정한다. Pitch는 `Pitch Coarse`와 `Pitch Fine`, Freq는 `FShift Coarse`와 `Mod Fine`, Ring은 `RM Coarse`와 `Mod Fine`이다. 여기에 LFO와 엔벨로프 팔로어의 움직임이 더해진다. 딜레이를 켜면 옮긴 소리가 메아리로 되풀이된다. 되풀이될 때마다 음정이 더 옮겨지는지는 매뉴얼에 없다 [미검증]. `Tone`은 그 되먹임의 고역을 깎는다. 마지막에 `Dry/Wet`에서 원음과 섞인다. 처음 실으면 Pitch이고 옮기는 양은 0이다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 모드 | `Mode` | Pitch, Freq, Ring (처음 Pitch) | Pitch는 음정을 옮긴다. Freq는 같은 Hz만큼 밀어 배음이 어긋난다. Ring은 그 Hz를 더한 소리와 뺀 소리를 함께 낸다 |
| 음정(반음) | `Pitch Coarse` | -24~24 st (처음 0 st) | Pitch에서만 쓴다. 장치 화면의 이름은 Coarse다 |
| 음정(센트) | `Pitch Fine` | 0~1 (-100~100 ct, 처음 0 ct, raw 0.5가 0 ct) | Pitch에서만 쓴다. 장치 화면의 이름은 Fine이다 |
| 주파수 밀기 | `FShift Coarse` | 0~1 (-10~10 kHz, 처음 0 Hz, raw 0.5가 0 Hz) | Freq에서만 쓴다. 크게 밀면 금속성 소리가 난다. 장치 화면의 이름은 Coarse다 |
| 링 모듈레이션 주파수 | `RM Coarse` | 0~1 (1 Hz~10 kHz, 처음 1 kHz, raw 0.25가 10 Hz, 0.5가 100 Hz) | Ring에서만 쓴다. 20 Hz쯤보다 낮으면 트레몰로처럼 들린다. 장치 화면의 이름은 Coarse다 |
| 주파수 미세 조정 | `Mod Fine` | 0~1 (-500~500 Hz, 처음 0 Hz, raw 0.25가 -62.5 Hz, 0.75가 62.5 Hz) | Freq에서 쓰는 Fine이다. 2 Hz 안쪽이면 페이징이 된다. Ring에서도 쓰는 것으로 본다 [미검증] |
| 좌우 반대로 옮기기 | `Wide` | Off/On (처음 Off) | 켜면 좌우가 반대 방향으로 옮겨진다. 매뉴얼은 Spread라는 값의 방향이 오른쪽에서 뒤집힌다고 설명하는데 그런 이름의 파라미터는 없다. 미세 조정 값을 뒤집는 것으로 본다 [미검증] |
| 처리 창의 길이 | `Pitch Window` | 0~1 (10~350 ms, 처음 80 ms, raw 0.5가 52.5 ms) | Pitch에서만 쓴다. 낮은 소리에는 길게, 높은 소리에는 짧게 둔다. 장치 화면의 이름은 Window다 |
| 링 모드의 드라이브 | `RM Drive`, `RM Drive Gain` | Off/On (처음 Off), 0~1 (0~24 dB, 처음 0 dB) | Ring에서만 쓴다. 켜고 올리면 찌그러진다 |
| 딜레이 켜기 | `Delay On` | Off/On (처음 Off) | 꺼져 있으면 아래의 딜레이 값이 듣지 않는다 |
| 딜레이 시간 | `Delay Sync`, `Delay Time`, `Delay Synced` | Off/On (처음 On), 0~1 (10 ms~8 s, 처음 250 ms, raw 0.5가 805 ms), 0~17 (1/64~2, 처음 1/4) | `Delay Sync`가 On이면 `Delay Synced`, Off면 `Delay Time`만 쓴다 |
| 딜레이 되먹임 | `Delay Feedback` | 0~1 (0~150 %, 처음 0 %, raw 0.5가 43 %, 0.75가 89 %) | 반복되는 양. 100 %를 넘으면 반복할수록 커질 것으로 본다 [미검증] |
| 되먹임의 고역 | `Tone` | 0~1 (300 Hz~22 kHz, 처음 22 kHz, raw 0.5가 3.01 kHz) | 딜레이 되먹임의 고역을 깎는다. 딜레이를 쓰지 않으면 듣지 않는다 |
| LFO 깊이 | `LFO Amt St`, `LFO Amt Hz` | 0~1 (0~24 st, 처음 0 st, raw 0.5가 3 st), 0~1 (0~5 kHz, 처음 0 Hz, raw 0.5가 312 Hz) | LFO가 옮기는 양을 흔드는 폭. 단위로 보아 `LFO Amt St`는 Pitch에서, `LFO Amt Hz`는 Freq와 Ring에서 쓴다 [미검증] |
| LFO 파형 | `LFO Wave` | Sine, Triangle, Triangle Analog, Triangle 8, Triangle 16, Saw Up, Saw Down, Rectangle, Random, Random S&H (처음 Triangle) | 흔들리는 모양 |
| LFO 속도 | `LFO Sync`, `LFO Freq`, `LFO Synced` | Off/On (처음 Off), 0~1 (0.01~50 Hz, 처음 0.5 Hz, raw 0.5가 0.71 Hz), 0~21 (8~1/64, 처음 1/4) | Off면 `LFO Freq`, On이면 `LFO Synced`만 쓴다 |
| LFO 좌우 관계 | `LFO Stereo Mode` | Phase, Spin (처음 Spin) | 좌우 LFO의 시점을 어긋나게 할지 빠르기를 어긋나게 할지. Random에서는 Phase만, Random S&H에서는 `LFO Width`만 쓴다 |
| LFO 좌우 시점 차이 | `LFO Phase` | 0~1 (0~360°, 처음 180°) | `LFO Stereo Mode`가 Phase일 때 쓴다. 180°면 좌우가 반대로 움직인다 |
| LFO 좌우 빠르기 차이 | `LFO Spin` | 0~1 (0~50 %, 처음 0 %) | `LFO Stereo Mode`가 Spin일 때 쓴다. 0 %면 좌우가 같다 |
| LFO 시작 위치 | `LFO Offset` | 0~1 (0~360°, 처음 0°) | 시작점을 옮긴다. `LFO Sync`가 On일 때만 쓴다 |
| LFO 좌우 폭 | `LFO Width` | 0~1 (0~100 %, 처음 0 %) | Random S&H에서만 쓴다. 0 %면 좌우가 같고 100 %면 서로 반대다 |
| LFO 파형 치우침 | `LFO Morph` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 파형이 주기의 앞이나 뒤로 몰린다. 장치 화면의 이름은 Duty Cycle이다 |
| 엔벨로프 켜기 | `Env On` | Off/On (처음 Off) | 켜면 입력의 크기가 옮기는 양을 움직인다. 장치 화면의 이름은 Env Fol이다 |
| 엔벨로프 양 | `Env Amount St`, `Env Amount Hz` | 0~1 (-24~24 st, 처음 0 st, raw 0.75가 3 st), 0~1 (-5~5 kHz, 처음 0 Hz, raw 0.75가 312 Hz) | `Env Amount St`는 Pitch에서, `Env Amount Hz`는 Freq와 Ring에서 쓴다. 둘 다 raw 0.5가 0이다 |
| 엔벨로프 빠르기 | `Env Attack`, `Env Release` | 0~1 (0.10~30 ms, 처음 6 ms), 0~1 (0.10~400 ms, 처음 200 ms) | 소리가 커질 때와 작아질 때 따라가는 시간 |
| MIDI로 음정 정하기 | 없음 | - | Internal과 MIDI 가운데 고르기, MIDI 소스, 피치 벤드 폭(0~24 st)은 장치 화면의 사이드체인 영역에서 사용자가 고른다. 소스를 뺀 둘은 장치의 속성에도 있다. `## 한계`를 본다 |
| MIDI 글라이드 | `MidiPitch Glide` | 0~1 (0 ms~20 s, 처음 0 ms, raw 0.25가 78.1 ms, 0.5가 1.25 s) | MIDI로 음정을 정할 때 다음 음까지 미끄러지는 시간. 장치 화면의 이름은 Glide다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %면 옮긴 소리만 나간다 |

## 헷갈리는 이름
- 화면의 Coarse 하나가 파라미터 셋이다. `Mode`에 맞는 `Pitch Coarse`, `FShift Coarse`, `RM Coarse`를 쓴다. 다른 모드의 값은 써도 소리가 그대로다.
- Fine도 둘이다. Pitch는 `Pitch Fine`(센트), 나머지는 `Mod Fine`(Hz)이다.
- "한 옥타브 내려줘"는 Pitch에서 `Pitch Coarse`를 -12로 하는 것이다. Freq로 밀면 배음의 비율이 깨져 음정이 달라진다.
- LFO와 엔벨로프의 양은 반음과 Hz로 나뉜다. 이름 끝의 St와 Hz를 `Mode`에 맞춘다.
- `Tone`은 전체 소리의 톤이 아니다. 딜레이 되먹임에만 걸린다.
- `Wide`는 좌우 폭을 정하는 양이 아니라 스위치다. `LFO Width`는 Random S&H에서만 쓴다.
- Auto Shift는 단음의 음높이를 알아내 음계에 맞춘다. Shifter는 음높이를 알아내지 않는다. 보컬 보정은 Auto Shift로 한다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름). 옛 이름이 거부되지 않고 비슷한 이름에 들어갈 수 있다. `Lfo Rate Hz`를 쓰면 `LFO Amt Hz`가, `Lfo Spin`을 쓰면 `LFO Spin`이 바뀐다 [미검증]. `LFO Stereo Mode`는 항목도 Off, On에서 Phase, Spin으로 바뀌었다.

- `Lfo Amount Hz` → `LFO Amt Hz`
- `Lfo Amount St` → `LFO Amt St`
- `Lfo Waveform` → `LFO Wave`
- `Lfo Sync` → `LFO Sync`
- `Lfo Rate Hz` → `LFO Freq`
- `Lfo S. Rate` → `LFO Synced`
- `Lfo Spin` → `LFO Stereo Mode`
- `Lfo Phase` → `LFO Phase`
- `Lfo Spin Amount` → `LFO Spin`
- `Lfo Offset` → `LFO Offset`
- `Lfo Width` → `LFO Width`
- `Lfo Duty Cycle` → `LFO Morph`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증].

한 옥타브 아래 겹치기
원음에 낮은 소리를 더한다. 낮은 소리라서 창을 길게 둔다.

```json
{"Mode": {"item": "Pitch"}, "Pitch Coarse": {"text": "-12 st"}, "Pitch Window": {"text": "120 ms"}, "Dry/Wet": {"text": "40 %"}}
```

좌우로 벌리는 디튠
좌우를 조금씩 반대로 옮겨 넓힌다.

```json
{"Mode": {"item": "Pitch"}, "Pitch Coarse": {"text": "0 st"}, "Pitch Fine": {"text": "8 ct"}, "Wide": {"item": "On"}, "Dry/Wet": {"text": "50 %"}}
```

천천히 도는 페이징
주파수를 아주 조금 밀고 원음과 반씩 섞는다.

```json
{"Mode": {"item": "Freq"}, "FShift Coarse": {"text": "0 Hz"}, "Mod Fine": {"text": "0.5 Hz"}, "Dry/Wet": {"text": "50 %"}}
```

높은 메아리
한 옥타브 올린 소리가 8분음표로 되풀이된다. 되먹임은 100 %보다 낮게 둔다.

```json
{"Mode": {"item": "Pitch"}, "Pitch Coarse": {"text": "12 st"}, "Delay On": {"item": "On"}, "Delay Sync": {"item": "On"}, "Delay Synced": {"text": "1/8"}, "Delay Feedback": {"text": "45 %"}, "Tone": {"text": "6 kHz"}, "Dry/Wet": {"text": "30 %"}}
```

## 한계
- MIDI로 음정을 정하는 모드와 피치 벤드 폭은 파라미터가 아니라 장치의 속성이다. `pitch_mode_index`가 모드의 번호, `pitch_mode_list`가 이름의 목록, `pitch_bend_range`가 피치 벤드 폭이다. `lom_get`으로 읽는다. 번호는 Max의 LOM 문서(ShifterDevice, https://docs.cycling74.com/apiref/lom/shifterdevice/)에서 0이 Internal, 1이 MIDI다. 이 짝과 `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증].
- MIDI 소스 트랙은 사용자가 장치 화면에서 고른다. MIDI 모드에서는 화면의 Coarse와 Fine 대신 들어온 음이 옮기는 양을 정한다.
- 모드마다 쓰지 않는 파라미터도 목록에 그대로 있고 값도 써진다. `Mode`를 먼저 읽는다.
- 저역이 많은 소리를 크게 옮기면 떨리거나 흐려질 수 있다. 이때 `Pitch Window`를 바꿔 본다 [미검증].
