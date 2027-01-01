# Hybrid Reverb

## 식별
- 키: `Hybrid`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 54개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.23 Hybrid Reverb, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 출처(장치 속성): Cycling '74 Live Object Model, HybridReverbDevice, https://docs.cycling74.com/apiref/lom/hybridreverbdevice/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 실제 공간을 녹음한 임펄스 응답(IR)과 계산으로 만든 울림을 함께 쓴다. 사실적인 방부터 반짝이거나 일렁이는 긴 울림까지 만든다.
- 놓는 자리: 보통 리턴에 두고 센드로 보낸다. 패드를 바꾸는 효과로 쓸 때는 트랙에 직접 넣는다.
- 레벨: 울림에 들어가는 크기는 `Send Gain`으로 줄인다. 출력 음량 파라미터는 없다.
- Dry/Wet: `Dry/Wet`. 처음 값은 50 %다. 리턴에서는 100 %로 둔다.

## 신호 흐름
들어온 소리는 `Send Gain`을 지나 프리딜레이에서 늦어진다. 그 뒤 두 엔진으로 간다. 컨볼루션 엔진은 IR로 울림을 만들고, 알고리즘 엔진은 `Algo Type`에서 고른 방식으로 만든다. `Routing`이 둘을 잇는 방식을 정한다. Serial이면 컨볼루션의 소리가 알고리즘으로 들어가고, Parallel이면 나란히 돈다. 나머지 둘은 한 엔진만 쓴다. 엔진의 소리는 EQ를 지난다. 출력 단에서 `Vintage`, `Bass Mono`, `Width`로 다듬고 `Dry/Wet`에서 원음과 섞는다. 이 셋의 순서는 매뉴얼에 없다. 처음 실으면 `Routing`은 Parallel, `Algo Type`은 Dark Hall, `Decay`는 3.5초, EQ는 켜진 채 80 Hz 아래를 자른다.

## 기능 → 파라미터
이름 앞의 `DH`는 Dark Hall, `Qz`는 Quartz, `Sh`는 Shimmer, `Ti`는 Tides, `Pr`은 Prism에서만 쓴다.

| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 울림에 보내는 크기 | `Send Gain` | 0~1 (-inf dB~0 dB, 처음 0 dB, raw 0.5가 -6 dB) | 울림에 들어가는 소리만 줄인다. 원음은 그대로다. 장치 화면의 이름은 Send다 |
| 프리딜레이 단위 | `Predelay Sync` | Off/On (처음 Off) | 끄면 ms, 켜면 16분음표 개수를 쓴다 |
| 첫 반사까지의 시간 | `Predelay`, `Predelay 16th` | 0~1 (0 ms~4 s, 처음 10 ms, raw 0.25가 39.6 ms, 0.5가 398 ms), 0~16 (0~16/16, 처음 2/16) | 앞은 ms, 뒤는 박자로 정할 때 쓴다. 자연스러운 공간은 1~25 ms다 |
| 프리딜레이 되풀이 | `Predelay FB`, `Predel. FB 16th` | 0~1 (0~95 %, 처음 0 %), 0~1 (0~95 %, 처음 0 %) | 프리딜레이의 소리를 입력으로 되돌려 메아리를 만든다. 앞은 ms, 뒤는 박자로 정할 때 쓴다. 장치 화면의 이름은 Feedback이다 |
| 두 엔진을 잇는 방식 | `Routing` | Serial, Parallel, Algorithm, Convolution (처음 Parallel) | Algorithm과 Convolution은 그 엔진만 쓴다 |
| 두 엔진의 비율 | `Blend` | 0~1 (100/0~0/100, 처음 50/50) | 0이면 컨볼루션만, 1이면 알고리즘만 들린다. Serial에서 1이면 컨볼루션을 먹인 알고리즘이 들린다. `Routing`이 Algorithm이나 Convolution이면 듣지 않는다 |
| IR 고르기 | 없음 | - | 파라미터가 아니라 장치의 속성이다. `ir_category_list`와 `ir_file_list`가 목록이고 `ir_category_index`와 `ir_file_index`가 고른 번호다. `lom_get`으로 읽는다. 번호를 `lom_set`으로 바꾸는 것은 확인하지 못했다 [미검증]. 사용자의 오디오 파일은 사용자가 화면에 끌어 넣는다 |
| IR의 모양 | 없음 | - | 화면의 Attack, Decay, Size. 장치의 속성 `ir_attack_time`, `ir_decay_time`, `ir_size_factor`다. 켜는 스위치는 `ir_time_shaping_on`이다. 시간의 단위가 초인지, 크기의 범위가 0~1인지, `lom_set`으로 쓸 수 있는지는 확인하지 못했다 [미검증] |
| 알고리즘 고르기 | `Algo Type` | Dark Hall, Quartz, Shimmer, Tides, Prism (처음 Dark Hall) | Dark Hall은 부드러운 중간~긴 홀이다. Quartz는 반사가 또렷해 목소리와 드럼에 맞는다. Shimmer는 음을 옮기며 쌓인다. Tides는 필터가 일렁인다. Prism은 밝고 인공적이며 드럼에 맞는다 |
| 알고리즘만 더 늦추기 | `Algo Delay` | 0~1 (0 ms~1 s, 처음 0 ms, raw 0.5가 99.4 ms) | `Predelay`에 더해 알고리즘 엔진만 더 늦춘다. 장치 화면의 이름은 Delay다 |
| 울림의 길이 | `Decay` | 0~1 (100 ms~60 s, 처음 3.5 s, raw 0.25가 1 s, 0.75가 15 s) | 알고리즘 꼬리가 60 dB 작아지기까지의 시간. 컨볼루션의 길이는 바꾸지 않는다 |
| 공간의 크기 | `Size` | 0~1 (0~100 %, 처음 50 %) | 알고리즘이 흉내 내는 방의 크기. Shimmer에서는 메아리 사이의 간격이 달라진다 |
| 고역 줄이기 | `Damping` | 0~1 (0~100 %, 처음 50 %) | 클수록 꼬리가 어둡다. Prism에는 없다 |
| 반사의 촘촘함 | `Diffusion` | 0~1 (0~100 %, 처음 100 %) | 작으면 성기고 크면 촘촘하다. Quartz와 Shimmer에서 쓴다. Shimmer에서 10 % 아래면 딜레이처럼 들린다 |
| 꼬리 흔들기 | `Modulation` | 0~1 (0~100 %, 처음 50 %) | 꼬리에 코러스 같은 움직임을 주고 울리는 음을 줄인다. Dark Hall, Quartz, Shimmer에서 쓴다. 장치 화면의 이름은 Mod다 |
| 꼬리 붙잡기 | `Freeze` | Off/On (처음 Off) | 새 소리를 막고 알고리즘의 꼬리를 끝없이 잇는다 |
| 붙잡은 꼬리에 쌓기 | `Freeze In` | Off/On (처음 Off) | `Freeze`가 켜져 있을 때 들어오는 소리를 꼬리에 더한다. `Freeze`가 꺼져 있으면 듣지 않는다 |
| Dark Hall의 공간 모양 | `DH Shape` | 0~1 (0~100, 처음 50) | 작으면 좁고 울리는 공간, 크면 넓고 퍼지는 공간이다 |
| Dark Hall의 저역 | `DH BassMult`, `DH Bass X` | 0~1 (25~400 %, 처음 100 %), 0~1 (80 Hz~1 kHz, 처음 440 Hz) | `DH Bass X` 아래의 꼬리 길이를 `DH BassMult`배로 한다. 100 %면 그대로다 |
| Quartz의 저역 줄이기 | `Qz Low Damp` | 0~1 (0~100 %, 처음 50 %) | 클수록 저역이 줄어 밝아진다 |
| Quartz의 반사 거리 | `Qz Distance` | 0~1 (0~100 %, 처음 50 %) | 작으면 반사가 가깝고 촘촘하다. 크면 시간 간격이 벌어진다 |
| Shimmer의 양 | `Sh Shimmer` | 0~1 (0~100 %, 처음 50 %) | 음을 옮긴 소리를 피드백에 섞는 양. 0 %면 음을 옮기지 않는다 |
| Shimmer의 음높이 | `Sh Pitch Shift` | 0~1 (-12~12 st, 처음 12 st, raw 0.5가 0 st) | 되풀이될 때마다 옮겨지는 반음 수. 장치 화면의 이름은 Pitch다 |
| Tides의 세기 | `Ti Tide` | 0~1 (0~100 %, 처음 50 %) | 필터가 일렁이는 정도 |
| Tides의 속도 | `Ti Rate` | 0~29 (1/128 T~4 D, 처음 1, raw 13이 1/8, 16이 1/4, 19가 1/2) | 일렁이는 속도. T는 셋잇단, D는 점음표다. raw가 클수록 느리다. |
| Tides의 파형과 좌우 | `Ti Waveform`, `Ti Phase` | 0~1 (0~100 %, 처음 50 %), 0~1 (0~180°, 처음 90°) | 파형은 0 %가 잡음, 50 %가 사인, 100 %가 사각이다. 위상 180°면 좌우가 반대로 움직인다. 장치 화면의 이름은 Wave와 Phase다 |
| Prism의 대역별 길이 | `Pr Low Mult`, `Pr High Mult`, `Pr X Over` | 0~1 (10~500 %, 처음 100 %), 0~1 (10~500 %, 처음 100 %), 0~1 (400 Hz~5.5 kHz, 처음 800 Hz) | `Pr X Over`에서 저역과 고역을 나누고 저마다 꼬리 길이에 배율을 건다 |
| Prism의 나머지 둘 | `Pr Sixth`, `Pr Seventh` | 0~1 (처음 0), 0~1 (처음 0) | 매뉴얼에 없다. 뜻을 확인하지 못했다 [미검증] |
| EQ 켜기 | `EQ On` | Off/On (처음 On) | 울림에만 거는 EQ |
| EQ 자리 | `EQ Pre Algo` | Off/On (처음 Off) | 끄면 두 엔진 뒤에 있다. 켜면 알고리즘 엔진 앞으로 옮긴다 |
| EQ 저역 | `EQ Lo Type`, `EQ Lo Freq` | Cut, Shelf (처음 Cut), 0~1 (20 Hz~20 kHz, 처음 80 Hz, raw 0.25가 112 Hz) | Cut은 그 아래를 잘라 내고 Shelf는 통째로 올리거나 내린다 |
| EQ 고역 | `EQ Hi Type`, `EQ Hi Freq` | Cut, Shelf (처음 Shelf), 0~1 (20 Hz~20 kHz, 처음 5 kHz, raw 0.75가 3.56 kHz) | Cut은 그 위를 잘라 내고 Shelf는 통째로 올리거나 내린다 |
| EQ 양 끝의 기울기 | `EQ Lo Slope`, `EQ Hi Slope` | 0~9 (옥타브마다 6~96 dB, 처음 12 dB, 36 dB) | Cut이 얼마나 가파른지. Shelf에서는 듣지 않는 것으로 본다 [미검증] |
| EQ 양 끝의 게인 | `EQ Lo Gain`, `EQ Hi Gain` | 0~1 (-12~12 dB, 처음 0 dB) | Shelf의 양. Cut에서는 듣지 않는 것으로 본다 [미검증] |
| EQ 가운데 두 밴드 | `EQ Peak 1 Freq`, `EQ Peak 2 Freq`, `EQ Peak 1 Gain`, `EQ Peak 2 Gain`, `EQ Peak 1 Q`, `EQ Peak 2 Q` | 주파수 0~1 (20 Hz~20 kHz, 처음 700 Hz, 1.5 kHz), 게인 0~1 (-12~12 dB, 처음 0 dB), Q 0~1 (0.10~4.00, 처음 0.71) | 고른 자리를 올리거나 내린다. Q가 클수록 좁다 |
| 음질 낮추기 | `Vintage` | 0~4 (Off, Subtle, Old, Older, Extreme, 처음 Off) | 샘플레이트와 비트를 낮춰 옛 디지털 리버브처럼 만든다. 항목 이름으로 쓸 수 없다. raw 숫자 0~4로 쓴다 |
| 울림의 폭 | `Width` | 0~1 (0~200 %, 처음 100 %) | 0 %면 모노, 100 %를 넘으면 넓어진다. 장치 화면의 이름은 Stereo다 |
| 저역 모노 | `Bass Mono` | Off/On (처음 Off) | 180 Hz 아래의 울림을 모노로 모은다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 50 %) | 100 %면 울림만 나간다 |

## 헷갈리는 이름
- `Decay`는 알고리즘만 바꾼다. Parallel에서 `Decay`를 줄여도 컨볼루션의 긴 꼬리가 남는다. 길이를 확실히 정하려면 `Routing`을 Algorithm으로 하거나 `Blend`를 1로 올린다.
- `Routing`이 Convolution이면 `Algo Type`, `Decay`, `Size`, `Damping`이 모두 들리지 않는다.
- 늦추는 것이 둘이다. `Predelay`는 두 엔진 모두, `Algo Delay`는 알고리즘만 늦춘다.
- 피드백이 둘이다. `Predelay Sync`가 꺼져 있으면 `Predelay FB`, 켜져 있으면 `Predel. FB 16th`를 쓴다.
- 밝기를 바꾸는 자리가 셋이다. `Damping`은 꼬리의 고역이 줄어드는 정도, `EQ Hi Freq`는 울림 전체의 음색, `Vintage`는 음질이다. "리버브 어둡게"는 `Damping`을 올리거나 `EQ Hi Gain`을 내린다.
- `Send Gain`은 트랙의 센드가 아니다. 이 장치 안에서 울림에 들어가는 크기다.
- `Blend`의 표시는 컨볼루션이 앞이다. 30/70이면 알고리즘이 더 크다. `norm`으로 쓰는 것이 안전하다.
- `Width`는 스테레오 폭이고 `Size`는 공간의 크기다.
- `Ti Rate`는 `text`로 쓰지 않는다. 1/8과 1/8 T를 같은 숫자로 읽는다. raw 숫자로 쓰고 결과의 `text`를 본다.

## 레시피
리턴에 두는 부드러운 홀
알고리즘만 쓴다. 저역을 잘라 믹스가 탁해지지 않게 한다.

```json
{"Routing": {"item": "Algorithm"}, "Algo Type": {"item": "Dark Hall"}, "Decay": {"text": "2.5 s"}, "Predelay": {"text": "20 ms"}, "Damping": {"norm": 0.55}, "EQ On": {"item": "On"}, "EQ Lo Type": {"item": "Cut"}, "EQ Lo Freq": {"text": "200 Hz"}, "Dry/Wet": {"norm": 1.0}}
```

실제 공간에 긴 꼬리 잇기
컨볼루션의 첫 반사에 알고리즘의 꼬리를 붙인다. IR은 사용자가 화면에서 고른다.

```json
{"Routing": {"item": "Serial"}, "Blend": {"norm": 0.5}, "Algo Type": {"item": "Quartz"}, "Decay": {"text": "4 s"}, "Qz Distance": {"norm": 0.4}, "Bass Mono": {"item": "On"}, "Dry/Wet": {"norm": 1.0}}
```

반짝이는 패드
되풀이될수록 한 옥타브씩 올라간다.

```json
{"Routing": {"item": "Algorithm"}, "Algo Type": {"item": "Shimmer"}, "Sh Shimmer": {"norm": 0.5}, "Sh Pitch Shift": {"text": "12 st"}, "Decay": {"text": "8 s"}, "Size": {"norm": 0.7}, "Damping": {"norm": 0.5}, "EQ Lo Freq": {"text": "250 Hz"}, "Width": {"text": "130 %"}, "Dry/Wet": {"norm": 0.4}}
```

박자에 맞춰 일렁이는 울림
한 박마다 필터가 움직인다.

```json
{"Routing": {"item": "Algorithm"}, "Algo Type": {"item": "Tides"}, "Ti Tide": {"norm": 0.7}, "Ti Rate": 16, "Ti Waveform": {"norm": 0.5}, "Ti Phase": {"text": "180°"}, "Decay": {"text": "6 s"}, "Dry/Wet": {"norm": 0.35}}
```

## 한계
- IR의 종류와 모양은 `set_device`로 바꿀 수 없다. 장치의 속성에 있다. 쓴 뒤에 `lom_get`으로 바뀌었는지 본다. `lom_set`은 `batch` 안에서 쓸 수 없다.
- 어느 알고리즘의 전용 파라미터가 지금 들리는지는 `get_device`의 값만으로 알 수 없다. `Routing`과 `Algo Type`을 먼저 읽는다.
- 사용자가 끌어 넣은 IR은 장치를 지웠다가 다시 실으면 목록에서 사라진다. 다시 끌어 넣어야 한다.
