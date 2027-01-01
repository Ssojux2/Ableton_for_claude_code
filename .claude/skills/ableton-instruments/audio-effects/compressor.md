# Compressor

## 식별
- 키: `Compressor2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 23개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.9 Compressor, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 큰 소리를 줄여 음량 차이를 좁힌다. 어택을 살리거나 누르고, 킥에 맞춰 베이스나 패드를 낮추는 사이드체인에도 쓴다.
- 놓는 자리: 다듬을 트랙에 직접 넣는다. 원음과 섞는 병렬 압축은 `Dry/Wet`으로 한다.
- 레벨: 압축한 만큼 소리가 작아진다. `Output`으로 맞추거나 `Makeup`을 켠다.
- Dry/Wet: `Dry/Wet`. 보통 100 %로 둔다.

## 신호 흐름
들어온 소리의 크기를 재고, 그 크기가 `Threshold`를 넘으면 `Ratio`만큼 줄인다. 크기를 재는 신호는 처음에 들어온 소리 자신이다. 사이드체인을 켜면 다른 트랙의 소리로 잴 수 있다. 사이드체인 EQ를 켜면 잴 때만 특정 대역을 본다. `Model`이 크기를 재는 방식을, `Attack`과 `Release`가 줄이고 되돌리는 빠르기를 정한다. 줄인 소리는 `Output`을 지나고 `Dry/Wet`에서 원음과 섞여 나간다. 처음 실으면 `Model`은 RMS, `Ratio`는 4:1, `Threshold`는 0 dB다. 그래서 0 dB에 가까운 소리만 눌린다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 압축이 시작되는 크기 | `Threshold` | 0~1 (-inf dB~6 dB, 처음 0 dB, raw 0.5가 -14 dB, 0.75가 -4 dB) | 이보다 큰 소리를 줄인다. 내릴수록 많이 눌린다 |
| 줄이는 비율 | `Ratio` | 0~1 (1:1~inf:1, 처음 4:1, raw 0.5가 2:1) | `Threshold`를 넘은 크기를 얼마로 줄일지. 4:1이면 4 dB 넘은 소리가 1 dB만 넘게 된다. 1:1이면 줄지 않는다 |
| 키우는 비율 | `Expansion Ratio` | 1~2 (1:1~1:2, 처음 1:1.15) | `Model`이 Expand일 때 쓰는 비율. 1:2면 1 dB 넘은 소리가 2 dB 넘게 된다. Expand에서만 듣는 것으로 본다 [미검증] |
| 경계의 부드러움 | `Knee` | 0~18 dB (처음 6 dB) | 0이면 `Threshold`에서 바로 비율이 다 걸린다. 크면 그 앞뒤에서 서서히 걸린다. 10 dB이고 `Threshold`가 -20 dB면 -30 dB에서 걸리기 시작해 -10 dB에서 다 걸린다 |
| 누르는 빠르기 | `Attack` | 0~1 (0.01 ms~1 s, 처음 1 ms, raw 0.5가 3.16 ms, 0.75가 56.2 ms) | `Threshold`를 넘은 뒤 다 눌리기까지의 시간. 10~50 ms면 첫 타격이 지나간 뒤에 눌려서 펀치가 남는다. 아주 짧으면 생기가 없어지고 찌그러질 수 있다 |
| 되돌아오는 빠르기 | `Release` | 0~1 (1 ms~3 s, 처음 30 ms, raw 0.25가 82.6 ms, 0.5가 459 ms) | 소리가 `Threshold` 아래로 내려간 뒤 원래 크기로 돌아오는 시간. 짧으면 음량이 출렁이는 펌핑이 생길 수 있다 |
| 릴리스 자동 | `Auto Release On/Off` | Off/On (처음 Off) | 켜면 들어오는 소리에 맞춰 릴리스가 저절로 바뀐다. 이때 `Release`는 듣지 않는 것으로 본다 [미검증] |
| 미리 보기 | `LookAhead` | 0 ms, 1 ms, 10 ms (처음 0 ms) | 들어올 소리를 그만큼 미리 보고 반응한다. 빠른 피크를 놓치지 않으려고 쓴다 |
| 출력 음량 | `Output` | -36~36 dB (처음 0 dB) | 압축으로 작아진 소리를 맞춘다. 장치 화면의 이름은 Out이다 |
| 출력 자동 보정 | `Makeup` | Off/On (처음 Off) | 켜면 `Threshold`와 `Ratio`를 바꿀 때 출력을 저절로 맞춘다. 외부 사이드체인을 쓰는 동안은 쓸 수 없다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 압축된 소리만, 0 %는 원음만 나간다 |
| 크기를 재는 방식 | `Model` | Peak, RMS, Expand (처음 RMS) | Peak는 짧은 피크에도 반응한다. RMS는 짧은 피크를 덜 보고 귀에 들리는 크기에 가깝게 반응한다. Expand는 거꾸로 `Threshold`를 넘은 소리를 더 키운다 |
| 엔벨로프 모양 | `Env Mode` | Lin, Log (처음 Log) | Lin은 `Attack`과 `Release`만으로 빠르기를 정한다. Log는 많이 눌린 피크일수록 릴리스가 빨라서 더 부드럽게 들린다 |
| 외부 사이드체인 켜기 | `S/C On` | Off/On (처음 Off) | 켜면 고른 트랙의 소리로 크기를 잰다. 눌리는 것은 이 트랙의 소리다 |
| 사이드체인 입력 고르기 | 없음 | - | 어느 트랙의 어느 지점을 들을지 고른다. 장치의 속성 `input_routing_type`과 `input_routing_channel`이다. 고를 수 있는 것은 `available_input_routing_types`와 `available_input_routing_channels`에 있다. `lom_get`으로 읽는다. `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증]. 안 되면 사용자가 장치 화면에서 고른다 |
| 사이드체인 입력 크기 | `S/C Gain` | 0~1 (-inf dB~24 dB, 처음 0 dB, raw 0.5가 4 dB) | 크기를 재는 신호만 키우거나 줄인다. 이 소리는 믹스에 들리지 않는다 |
| 사이드체인 섞는 양 | `S/C Mix` | 0~1 (0~100 %, 처음 100 %) | 100 %면 고른 트랙에만 반응한다. 0 %면 사이드체인을 쓰지 않는 것과 같다. 장치 화면에서는 사이드체인 영역의 Dry/Wet이다 |
| 사이드체인 EQ 켜기 | `S/C EQ On` | Off/On (처음 On) | 켜면 크기를 잴 때 EQ를 거친 소리를 본다. 나가는 소리의 음색은 바꾸지 않는다. 외부 사이드체인이 꺼져 있으면 이 트랙의 소리에 건다 |
| 사이드체인 EQ 종류 | `S/C EQ Type` | Low Shelf, Bell, High Shelf, Low pass, Peak, High pass (처음 High pass) | Low pass로 두면 킥처럼 낮은 소리에만 반응한다. High pass로 두면 낮은 소리에 덜 반응한다. High pass 쪽은 이름으로 짐작했다 [미검증] |
| 사이드체인 EQ 주파수 | `S/C EQ Freq` | 0~1 (30 Hz~15 kHz, 처음 80 Hz, raw 0.25가 142 Hz, 0.5가 671 Hz) | EQ가 걸리는 주파수. 이름으로 짐작했다 [미검증] |
| 사이드체인 EQ 폭과 양 | `S/C EQ Q`, `S/C EQ Gain` | 0~1 (0.10~12, 처음 0.71), -15~15 dB (처음 0 dB) | `S/C EQ Q`는 걸리는 폭이고, `S/C EQ Gain`은 키우거나 줄이는 양이다. 게인은 Low Shelf, Bell, High Shelf에서만 들을 것이다. 모두 이름으로 짐작했다 [미검증] |
| 사이드체인 듣기 | `S/C Listen` | Off/On (처음 Off) | 켜면 압축된 소리 대신 크기를 재는 신호가 나간다. 확인할 때만 켜고 다시 끈다 |
| 게인 리덕션 보기 | 없음 | - | 얼마나 줄었는지는 장치 화면의 GR 미터로 본다. 파라미터 목록에 없다 |

## 헷갈리는 이름
- 비율이 둘이다. `Model`이 Peak나 RMS면 `Ratio`를, Expand면 `Expansion Ratio`를 쓴다. Expand에서 `Ratio`가 안 듣는지는 확인하지 못했다 [미검증].
- 음량이 셋이다. `Output`은 나가는 소리다. `S/C Gain`은 크기를 재는 신호라서 들리지 않는다. `S/C EQ Gain`은 그 신호의 한 대역이다. "컴프 게인 올려줘"는 `Output`이다.
- 섞는 양이 둘이다. `Dry/Wet`은 원음과 압축된 소리, `S/C Mix`는 크기를 재는 두 신호의 비율이다.
- 켜는 스위치가 둘이다. `S/C On`은 외부 사이드체인, `S/C EQ On`은 크기를 재는 신호에 거는 EQ다. `S/C EQ On`은 처음부터 켜져 있다.
- "더 세게 눌러줘"는 `Threshold`를 내리는 것이 먼저다. `Ratio`만 올리면 `Threshold`를 넘는 소리가 없을 때 아무 일도 없다.
- "어택 느리게"는 `Attack`의 값을 올리는 것이다. 악기의 어택과 달리 소리의 앞부분이 더 살아난다.

## 레시피
`Threshold`는 들어오는 크기에 따라 다르다. 아래 값은 시작점이다. 사용자가 GR 미터를 보고 맞춘다.
`Expansion Ratio`는 표시가 `1 : 1.50` 꼴이라 `text`로 쓰면 앞의 1로 읽힌다. raw 숫자로 쓴다.

드럼 펀치
첫 타격은 지나가게 두고 뒤를 누른다.

```json
{"Model": {"item": "Peak"}, "Threshold": {"db": -18}, "Ratio": {"text": "4.00 : 1"}, "Attack": {"text": "20 ms"}, "Release": {"text": "80 ms"}}
```

베이스·보컬 고르게
천천히 부드럽게 눌러 음량 차이를 좁힌다.

```json
{"Model": {"item": "RMS"}, "Threshold": {"db": -20}, "Ratio": {"text": "3.00 : 1"}, "Attack": {"text": "15 ms"}, "Release": {"text": "150 ms"}, "Knee": 10}
```

킥 사이드체인
킥이 칠 때마다 이 트랙이 낮아진다. 입력으로 쓸 킥 트랙은 사용자가 장치 화면에서 고른다.

```json
{"S/C On": {"item": "On"}, "S/C Mix": {"norm": 1.0}, "Makeup": {"item": "Off"}, "Threshold": {"db": -24}, "Ratio": {"text": "4.00 : 1"}, "Attack": {"text": "1 ms"}, "Release": {"text": "150 ms"}}
```

타격 키우기
Expand로 큰 소리를 더 크게 한다. 피크가 커지므로 `Output`을 함께 내린다.

```json
{"Model": {"item": "Expand"}, "Expansion Ratio": 1.5, "Threshold": {"db": -18}, "Attack": {"text": "1 ms"}, "Release": {"text": "60 ms"}, "Output": -3}
```

## 한계
- 사이드체인 입력은 파라미터가 아니라 장치의 속성이다. `S/C On`만 켜고 입력을 고르지 않으면 원하는 대로 눌리지 않는다. 속성으로 고르지 못하면 사용자에게 어느 트랙을 고를지 알려 준다.
- 게인 리덕션을 읽을 수 없다. `get_meters`로 트랙 음량을 앞뒤로 재거나 사용자에게 GR 미터를 물어본다.
- 화면 보기(Transfer Curve, Activity, 접기)는 장치 화면에서 바꾼다.
- 매뉴얼은 사이드체인 EQ의 종류, 주파수, Q, 게인을 따로 설명하지 않는다. 표의 해당 행은 이름과 범위로 짐작한 것이다.
