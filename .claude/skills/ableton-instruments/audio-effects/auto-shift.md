# Auto Shift

## 식별
- 키: `AutoShift`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 44개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.4 Auto Shift, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 단음 소리의 음높이를 실시간으로 알아내 음계에 맞춘다. 보컬 보정, 음정 옮기기, 포먼트 바꾸기, 비브라토, MIDI 음으로 부르는 하모니에 쓴다.
- 놓는 자리: 보컬이나 단음 악기 트랙의 앞쪽, 리버브와 딜레이보다 앞에 넣는다. 화음이나 드럼에는 맞지 않는다.
- 레벨: 음량을 맞추는 것은 `Input Gain` 하나다. 출력 파라미터는 없으니 트랙 볼륨으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 보정에는 100 %로 둔다. 50 %면 두 사람이 부르는 것처럼 겹친다.

## 신호 흐름
`Input Gain`을 지난 소리에서 음높이를 찾는다. Quantizer가 켜져 있으면 `Root`와 `Scale`의 음 가운데 가까운 음으로 당긴다. 당기는 세기는 `Strength`, 옮겨 가는 부드러움은 `Smooth Time`이 정한다. MIDI 입력을 켜면 Quantizer 대신 다른 트랙의 MIDI 음을 목표로 삼는다. 그다음 `Pitch St.`와 `Pitch Fine`으로 음을 옮기고 `Formant Shift`로 목소리의 굵기를 바꾼다. 비브라토와 LFO는 보정을 켜지 않아도 듣는다. 마지막에 `Dry/Wet`에서 원음과 섞인다. 처음 실으면 Quantizer는 On, `Strength`는 100 %, `Scale`은 Custom이다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 입력 크기 | `Input Gain` | 0~1 (-24~24 dB, 처음 0 dB, raw 0.5가 0 dB) | 음높이를 찾기 전의 크기 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 0 %는 원음, 100 %는 처리된 소리만 나간다 |
| 입력 음역과 지연 | 없음 | - | High, Mid, Bass 가운데 고르는 음역과 Live Mode는 장치 화면에서 사용자가 바꾼다. 음역마다 지연이 다르다. Live Mode는 지연을 줄이지만 음이 시작하거나 빠르게 변할 때 잡음이 날 수 있다 |
| 음계 보정 켜기 | `Quantizer On` | Off/On (처음 On) | 켜면 소리를 음계의 음으로 당긴다. 뜻은 이름으로 짐작했다 [미검증] |
| 으뜸음 | `Root` | C, C♯, D, D♯, E, F, F♯, G, G♯, A, A♯, B (처음 C) | 음계의 시작 음. 샵은 `♯` 글자다 |
| 음계 | `Scale` | Custom, Chromatic, Major, Minor, Dorian, Mixolydian, Lydian, Phrygian, Locrian 등 37개 (처음 Custom) | 당길 음의 모음. Minor Pentatonic, Major Pentatonic, Harmonic Minor, Melodic Minor, Minor Blues도 있다. 전체 항목은 `get_device`로 본다 |
| 음계의 음을 직접 고르기 | 없음 | - | Custom에서 어느 음을 넣을지는 장치 화면의 건반에서 사용자가 누른다 |
| 클립의 음계 따르기 | `Scale Aware` | Off/On (처음 Off) | 켜면 클립의 음계를 따르고 `Root`와 `Scale`은 쓰지 않는다. 장치 화면의 Use Current Scale로 본다 [미검증] |
| 당기는 세기 | `Strength` | 0~1 (0~100 %, 처음 100 %) | 클수록 목표 음에 딱 맞는다. 작으면 원래 음정의 흔들림이 남는다 |
| 옮겨 가는 부드러움 | `Smooth On`, `Smooth Time` | Off/On (처음 On), 0~1 (0~200 ms, 처음 50 ms, raw 0.5가 12.5 ms) | 음이 바뀔 때 미끄러지는 시간. 길면 자연스러운 비브라토가 남고 0에 가까우면 로봇처럼 뚝뚝 바뀐다 |
| 보정 뒤 음계 안에서 옮기기 | `Pitch Scale Deg.` | -12~12 sd (처음 0 sd) | 음계의 음 몇 칸을 옮긴다. 보정한 뒤에 적용된다. Quantizer에 있는 Pitch Shift다 |
| 반음으로 옮기기 | `Pitch St.`, `Pitch Fine` | -12~12 st (처음 0 st), 0~1 (-100~100 ct, 처음 0 ct, raw 0.5가 0 ct) | 음 전체를 반음과 센트로 옮긴다. 보정을 켜지 않아도 듣는다 |
| 포먼트 | `Formant Shift` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 음높이는 두고 목소리의 굵기를 바꾼다. 올리면 밝고 가늘게, 내리면 굵게 들린다 |
| 포먼트가 음을 따라가는 양 | `Formant Follow` | 0~1 (0~100 %, 처음 0 %) | 음을 옮길 때 포먼트가 함께 움직이는 정도. 올리면 더 자연스럽다 |
| MIDI 입력 켜기와 고르기 | 없음 | - | MIDI On, 소스 트랙, Mono와 Poly, 보이스 수(2, 4, 8)는 장치 화면에서 사용자가 고른다 |
| MIDI 글라이드 | `Glide Time` | 0~1 (0 ms~2 s, 처음 0 ms, raw 0.5가 500 ms) | Mono에서 겹쳐 친 음 사이를 미끄러지는 시간. MIDI 입력에서만 쓴다 |
| MIDI 피치 벤드 폭 | `PB Range` | 0~48 st (처음 6 st) | 들어온 피치 벤드가 옮기는 폭. MIDI 입력에서만 쓴다 |
| MIDI 음의 시작과 끝 | `Attack Time`, `Release Time` | 0~1 (0 ms~1 s, 처음 20 ms, raw 0.5가 250 ms), 0~1 (0 ms~5 s, 처음 20 ms, raw 0.5가 625 ms) | MIDI 음에 따라 소리가 커지고 사라지는 시간으로 본다. MIDI 입력에서만 쓴다 [미검증] |
| MIDI 음 붙잡기 | `Latch` | Gate, Latch (처음 Gate) | Latch면 다음 음이 올 때까지 앞 음을 붙잡는다. MIDI 입력에서만 쓴다 |
| 비브라토 양과 속도 | `Vibrato Amt`, `Vibrato Rate` | 0~1 (0~200 ct, 처음 0 ct), 0~1 (2~15 Hz, 처음 6 Hz, raw 0.5가 6.6 Hz) | 음정을 흔드는 폭과 빠르기. 폭이 0이면 비브라토가 없다 |
| 비브라토 들어오기 | `Vibrato Fade-In` | 0~1 (0 ms~2 s, 처음 0 ms, raw 0.5가 500 ms) | 비브라토가 서서히 커지는 시간 |
| 자연스러운 비브라토 | `Vibrato Natural` | Off/On (처음 Off) | 켜면 폭과 빠르기가 조금씩 달라져 사람이 부르는 것에 가깝다 |
| LFO 켜기 | `LFO On` | Off/On (처음 Off) | 꺼져 있으면 아래의 LFO 값이 모두 듣지 않는다 |
| LFO 파형 | `LFO Wave` | Sine, Triangle, Triangle 8, Triangle 16, Saw Up, Saw Down, Rectangle, Random, Random S&H (처음 Triangle) | 흔들리는 모양. Triangle 8과 16은 계단으로 나뉜 삼각파다 |
| LFO 속도 | `LFO Sync`, `LFO Freq`, `LFO Synced` | Off/On (처음 Off), 0~1 (0.01~20 Hz, 처음 0.5 Hz), 0~21 (8~1/64, 처음 1/4) | `LFO Sync`가 Off면 `LFO Freq`, On이면 `LFO Synced`만 쓴다 |
| LFO 시작 | `LFO Retrig On`, `LFO Delay`, `LFO Attack` | Off/On (처음 On), 0~1 (0 ms~1.5 s, 처음 0 ms, raw 0.5가 93.8 ms), 0~1 (0 ms~2 s, 처음 0 ms, raw 0.5가 500 ms) | `LFO Retrig On`은 음이 시작될 때마다 LFO를 처음부터 돌린다. 장치 화면의 이름은 LFO Reset이다. `LFO Delay`는 기다리는 시간, `LFO Attack`은 다 커지기까지의 시간이다 |
| LFO가 움직이는 양 | `LFO > Pitch`, `LFO > Form.`, `LFO > Vol`, `LFO > Pan` | 0~1 (0~12 st, raw 0.5가 0.57 st), 0~1 (-100~100 %, raw 0.5가 0 %), 0~1 (0~100 %), 0~1 (0~100 %). 처음은 모두 0 | LFO가 음정, 포먼트, 음량, 팬을 움직이는 폭. 모두 0이면 LFO를 켜도 소리가 그대로다 |
| MIDI 변조 소스 | `MIDI > Pitch Src`, `MIDI > Form. Src`, `MIDI > Vol Src`, `MIDI > Pan Src` | None, Velocity, Pressure, Mod Wheel, Pitch Bend, Note PB, Slide (처음 None) | 음정, 포먼트, 음량, 팬을 무엇으로 움직일지. MIDI 입력에서만 쓴다 |
| MIDI 변조 양 | `MIDI > Pitch`, `MIDI > Form.`, `MIDI > Vol`, `MIDI > Pan` | 0~1 (0~12 st), 0~1 (-100~100 %, raw 0.5가 0 %), 0~1 (0~100 %), 0~1 (0~100 %). 처음은 모두 0 | 고른 소스가 움직이는 폭. 소스가 None이면 듣지 않는다 |

## 헷갈리는 이름
- 음을 옮기는 파라미터가 둘이다. `Pitch St.`는 반음, `Pitch Scale Deg.`는 음계의 칸이다. "3도 위 하모니"는 `Scale`을 정하고 `Pitch Scale Deg.`를 2로 둔다. 이름 끝의 마침표까지 쓴다.
- "오토튠 세게"는 `Strength`를 100 %로 두고 `Smooth Time`을 0에 가깝게 내리는 것이다. `Dry/Wet`이 아니다.
- 이름이 시간인 값이 여럿이다. `Attack Time`과 `Release Time`은 MIDI 음, `LFO Attack`은 LFO, `Smooth Time`은 음정이 옮겨 가는 시간이다.
- 비브라토가 둘이다. 평소에는 `Vibrato Amt`를 쓴다. 박자에 맞추거나 포먼트, 음량, 팬까지 흔들려면 LFO를 쓴다.
- `Root`에 `C#`이라고 쓰면 C와 C♯ 가운데 고를 수 없어 거부된다. `{"item": "C♯"}`이나 raw 1로 쓴다.
- Shifter도 음을 옮기지만 음높이를 알아내지 않고 음계 보정이 없다. 화음이나 드럼의 음을 옮길 때는 Shifter를 쓴다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름).

- `LFO Fade-In` → `LFO Attack`
- `LFO Rate` → `LFO Freq`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증]. `Root`와 `Scale`은 곡의 조로 바꿔 쓴다.

자연스러운 보컬 보정
원래 음정의 흔들림을 남긴다.

```json
{"Quantizer On": {"item": "On"}, "Root": {"item": "A"}, "Scale": {"item": "Minor"}, "Strength": {"text": "60 %"}, "Smooth On": {"item": "On"}, "Smooth Time": {"text": "100 ms"}}
```

딱딱한 오토튠
음이 계단처럼 바뀐다.

```json
{"Quantizer On": {"item": "On"}, "Root": {"item": "A"}, "Scale": {"item": "Minor"}, "Strength": {"text": "100 %"}, "Smooth On": {"item": "Off"}}
```

굵은 목소리
한 옥타브 내리고 포먼트를 조금 내린다.

```json
{"Pitch St.": {"text": "-12 st"}, "Formant Shift": {"text": "-20 %"}, "Dry/Wet": {"text": "100 %"}}
```

3도 위 하모니
음계 안에서 두 칸 올리고 원음과 반씩 섞는다.

```json
{"Quantizer On": {"item": "On"}, "Root": {"item": "C"}, "Scale": {"item": "Major"}, "Pitch Scale Deg.": {"text": "2 sd"}, "Formant Follow": {"text": "50 %"}, "Dry/Wet": {"text": "50 %"}}
```

## 한계
- MIDI 입력을 켜는 스위치와 소스는 파라미터가 아니다. 켠 뒤에는 MIDI 음이 들어올 때만 소리가 난다. 소리가 없으면 사용자에게 MIDI On을 확인받는다.
- MIDI 입력에서는 음계를 따르지 않는다. MIDI를 보내는 트랙에 Scale 장치를 넣고 탭 지점을 그 뒤로 잡는다.
- 음높이 감지 결과, 지연 시간, 보정 미터는 읽을 수 없다. 장치 화면에서 사용자가 본다.
- 단음 소리를 위한 장치다. 화음에서 어떻게 들리는지는 확인하지 못했다 [미검증].
