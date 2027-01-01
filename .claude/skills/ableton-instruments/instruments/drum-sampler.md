# Drum Sampler

## 식별
- 키: `DrumCell`
- 종류: live
- 싣기: load_browser_item
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 40개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.4 Drum Sampler(32.4.1~32.4.5), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. `load_browser_item`으로 실리는 것과 파라미터 목록만 Live 12.4.17에서 확인했다. 소리로 확인한 줄은 없다.

## 신호 흐름
샘플 하나를 치는 원샷 악기다. 노트가 들어오면 `Start`에서 `Length`만큼의 구간을 `Transpose`와 `Detune`으로 옮긴 음정으로 낸다. 재생 효과는 아홉 가지 가운데 하나를 골라 건다. `FX Type`이 고르고 `FX On`이 켠다. 효과마다 파라미터가 둘씩 있다. 소리는 필터를 지나고, `Attack`, `Hold`, `Decay` 엔벨로프로 길이가 정해진다. 끝에서 `Volume`과 `Pan`을 거쳐 나간다. 효과, 필터, 엔벨로프가 안에서 이어진 순서는 매뉴얼에 없다 [미검증]. 벨로시티는 `Vel > Vol`로 음량을 바꾸고, 모듈레이션 하나로 다른 파라미터 하나를 더 바꾼다. 처음 실으면 샘플이 없고, 필터는 켜져 있지만 22 kHz로 열려 있으며, 재생 효과는 Stretch다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 샘플 넣기 | 없음 | - | 사용자가 브라우저에서 파형 자리로 끌어다 놓는다. `simpler_set_sample`은 Simpler에만 된다 |
| 샘플 게인 | 없음 | - | 장치 화면의 Gain이다. -70~24 dB다. 파라미터 목록에 없다. 음량은 `Volume`으로 맞춘다 |
| 음정 옮기기 | `Transpose`, `Detune` | -48~48 st (처음 0), 0~1 (-50~50 ct, raw 0.5가 0 ct) | `Transpose`는 반음 단위, `Detune`은 센트 단위로 샘플의 음정을 옮긴다 |
| 재생 시작점과 길이 | `Start`, `Length` | 0~1 (0~100 %, 처음 0 %와 100 %) | `Start`는 샘플 전체에서 재생을 시작하는 자리다. `Length`는 재생할 구간의 길이다 |
| 엔벨로프 방식 | `Env Mode` | Trigger, Gate (처음 Trigger) | Trigger는 노트를 떼도 `Hold` 동안 울리고 나서 잦아든다. Gate는 노트를 떼면 `Decay`로 잦아든다 |
| 어택 | `Attack` | 0~1 (0.10 ms~20 s, 처음 0.10 ms, raw 0.25가 2.11 ms, 0.5가 44.7 ms) | 소리가 가장 커질 때까지의 시간 |
| 홀드 | `Hold` | 0~1 (1 ms~Inf, 처음 300 ms, raw 0.25가 15.7 ms, 0.5가 245 ms) | 가장 큰 크기로 머무는 시간. Trigger에서만 듣는다. Inf면 샘플을 끝까지 낸다 |
| 디케이 | `Decay` | 0~1 (1 ms~60 s, 처음 1 s, raw 0.25가 15.7 ms, 0.5가 245 ms) | 소리가 사라지는 시간. Trigger에서는 `Hold`가 끝난 뒤, Gate에서는 노트를 뗀 뒤에 시작한다 |
| 필터 켜기 | `Filter On` | Off/On (처음 On) | 필터를 켠다 |
| 필터 종류 | `Filter Type` | Low-Pass 12dB, Low-Pass 24dB, High-Pass 24dB, Peak (처음 Low-Pass 24dB) | 저역 통과 둘, 고역 통과 하나, 한 대역을 키우거나 줄이는 Peak |
| 필터 주파수 | `Filter Freq` | 0~1 (30 Hz~22 kHz, 처음 22 kHz, raw 0.25가 156 Hz, 0.5가 812 Hz, 0.75가 4.23 kHz) | 필터가 걸리는 주파수 |
| 필터 레조넌스 | `Filter Res` | 0~1 (0~90 %, 처음 0 %) | 필터 주파수 근처를 키운다. Low-Pass와 High-Pass에서 쓴다 |
| Peak 필터의 게인 | `Filter Gain` | 0~1 (-12~12 dB, 처음 0 dB) | Peak에서 그 대역을 키우거나 줄이는 양. 다른 종류에서는 듣지 않는 것으로 본다 [미검증] |
| 출력 음량과 팬 | `Volume`, `Pan` | 0~1 (-36~36 dB, 처음 -12 dB, raw 0.5가 0 dB), 0~1 (50L~50R, 처음 C) | 이 장치의 출력 크기와 좌우 위치 |
| 벨로시티로 음량 바꾸기 | `Vel > Vol` | 0~1 (0~100 %, 처음 35 %) | 세게 칠수록 커지는 정도. 0 %면 모든 노트가 같은 크기다 |
| 모듈레이션 소스 | `Mod Src` | Velocity, Slide (처음 Velocity) | 무엇으로 움직일지. Slide는 MPE의 슬라이드다 |
| 모듈레이션 목적지 | `Mod Dest` | Filter, Attack, Hold, Decay, FX 1, FX 2 (처음 Filter) | 무엇을 움직일지. FX 1과 FX 2는 지금 고른 재생 효과의 두 파라미터다 |
| 모듈레이션 양 | `Mod Amt` | 0~1 (-100~100 %, raw 0.5가 0 %) | 움직이는 정도. 0 %면 듣지 않는다 |
| 재생 효과 켜기와 고르기 | `FX On`, `FX Type` | Off/On (처음 On), Stretch, Loop, Pitch Env, Punch, 8-Bit, FM, Ring Mod, Sub Osc, Noise (처음 Stretch) | 한 번에 하나만 걸린다. 고르지 않은 효과의 파라미터는 바꿔도 소리가 그대로다 |
| Stretch | `Stretch Factor`, `Grain Size` | 0~1 (표시 1.00~20.00, 처음 1.00, raw 0.25가 2.19, 0.5가 5.75), 0~1 (5~300 ms, 처음 100 ms) | `Stretch Factor`는 소리를 늘리는 배수다. 1이면 그대로다. `Grain Size`는 늘릴 때 쓰는 조각의 길이다. 조각이라는 뜻은 이름으로 짐작했다 [미검증] |
| Loop | `Loop Offset`, `Loop Length` | 0~1 (0~100 %, 처음 2 %), 0~1 (10~500 ms, 처음 300 ms) | 짧은 구간을 되풀이한다. `Loop Offset`은 재생 시작점에서 떨어진 자리, `Loop Length`는 되풀이할 길이다 |
| Pitch Env | `Pitch Env Amt`, `Pitch Env Decay` | 0~1 (-100~100 %, raw 0.5가 0 %), 0~1 (5 ms~2 s, 처음 300 ms, raw 0.5가 254 ms) | 음정이 움직이는 엔벨로프다. 양수면 음정이 올라간다. 높은 음에서 시작해 제 음으로 내려올 것이다 [미검증]. `Pitch Env Decay`는 돌아오는 시간이다 |
| Punch | `Punch Amt`, `Punch Release` | 0~1 (0~100 %, 처음 0 %), 0~1 (60 ms~1 s, 처음 120 ms) | `Punch Amt`는 소리를 순간적으로 눌러 낮추는 양이다. 첫 타격이 도드라질 것이다 [미검증]. `Punch Release`는 눌린 소리가 돌아오는 시간이다 |
| 8-Bit | `8-Bit Rate`, `8-Bit Flt Decay` | 0~1 (1~30 kHz, 처음 14.1 kHz), 0~1 (10 ms~Off, 처음 Off, raw 0.5가 224 ms) | `8-Bit Rate`는 샘플레이트다. 낮추면 거칠어진다. `8-Bit Flt Decay`는 안에 든 저역 통과 필터의 디케이 시간이다. 짧을수록 빨리 어두워질 것이다 [미검증] |
| FM | `FM Amt`, `FM Freq` | 0~1 (0~100 %, 처음 0 %, raw 0.5가 12 %), 0~1 (10 Hz~4.5 kHz, 처음 1 kHz) | 주파수 변조를 건다. 금속성 배음이 생길 것이다 [미검증]. `FM Amt`는 양, `FM Freq`는 흔드는 주파수다 |
| Ring Mod | `RM Amt`, `RM Freq` | 0~1 (0~100 %, 처음 0 %), 0~1 (1 Hz~5 kHz, 처음 1 kHz, raw 0.25가 5.88 Hz) | 샘플에 다른 주파수를 곱한다. 주파수가 낮으면 음량이 떨리고, 높으면 금속성 소리가 난다 |
| Sub Osc | `Sub Amt`, `Sub Freq` | 0~1 (0~100 %, 처음 0 %), 0~1 (30~120 Hz, 처음 65.4 Hz) | 낮은 음을 내는 오실레이터를 더한다. 길이는 `Attack`과 `Decay`를 따른다 |
| Noise | `Noise Amt`, `Noise Color` | 0~1 (0~100 %, 처음 0 %), 0~1 (180 Hz~15 kHz, 처음 10 kHz) | 잡음을 더한다. `Noise Color`는 잡음에 거는 필터의 주파수다. 길이는 `Attack`과 `Decay`를 따른다 |
| 음별 피치 벤드, 엔벨로프가 음정을 따라가기 | 없음 | - | 장치의 메뉴에서 Enable Per-Note Pitch Bend와 Envelope Follows Pitch로 켜고 끈다. 앞의 것은 처음부터 켜져 있다 |

## 헷갈리는 이름
- "짧게 끊어줘"는 `Hold`와 `Decay`를 함께 줄인다. Trigger에서 `Hold`가 300 ms면 `Decay`만 줄여도 길게 남는다. Gate에서는 `Hold`가 듣지 않고 노트 길이와 `Decay`가 정한다.
- 릴리스라는 이름이 없다. Gate에서 노트를 뗀 뒤의 길이는 `Decay`다. `Punch Release`는 Punch 효과의 파라미터다.
- 길이가 셋이다. `Length`는 샘플에서 쓸 구간, `Hold`와 `Decay`는 음량 엔벨로프, `Loop Length`는 Loop 효과의 되풀이 구간이다.
- 디케이가 셋이다. `Decay`는 음량, `Pitch Env Decay`는 음정, `8-Bit Flt Decay`는 8-Bit 효과의 필터다.
- 재생 효과의 양을 올려도 소리가 그대로면 `FX Type`을 본다. `Sub Amt`는 `FX Type`이 Sub Osc일 때만 듣는다. 효과를 바꿀 때는 `FX Type`과 그 효과의 두 파라미터를 함께 쓴다.
- `FX Type`의 항목은 Noise다. 장치 화면의 이름은 Noise Osc다.
- `Mod Dest`의 FX 1과 FX 2는 효과를 바꾸면 가리키는 파라미터도 바뀐다.
- `Volume`은 처음에 -12 dB다. 소리가 작으면 이것부터 본다. raw 0.5가 0 dB이므로 `{"db": -6}`처럼 쓴다.
- Simpler와 이름이 비슷하지만 다르다. Simpler의 `Filter Freq`, `Transpose`와 뜻은 같아도 나머지 이름은 그대로 쓰지 않는다.

## 레시피
샘플이 들어 있어야 들린다. 아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

킥에 저음 더하기. Sub Osc로 바닥을 깔고 위쪽은 조금 닫는다. 킥의 음정에 맞게 `Sub Freq`를 고친다.

```json
{"FX On": {"item": "On"}, "FX Type": {"item": "Sub Osc"}, "Sub Amt": {"text": "50 %"}, "Sub Freq": {"text": "50 Hz"}, "Decay": {"text": "400 ms"}, "Filter Type": {"item": "Low-Pass 12dB"}, "Filter Freq": {"text": "8 kHz"}}
```

탐이나 킥에 떨어지는 음정. 높은 음에서 시작해 빠르게 내려온다.

```json
{"FX On": {"item": "On"}, "FX Type": {"item": "Pitch Env"}, "Pitch Env Amt": {"text": "40 %"}, "Pitch Env Decay": {"text": "60 ms"}}
```

짧고 마른 햇. `Hold`와 `Decay`를 줄이고 낮은 소리를 걷어 낸다. 벨로시티의 차이를 키운다.

```json
{"Env Mode": {"item": "Trigger"}, "Hold": {"norm": 0.25}, "Decay": {"text": "50 ms"}, "Filter Type": {"item": "High-Pass 24dB"}, "Filter Freq": {"text": "400 Hz"}, "Vel > Vol": {"text": "60 %"}}
```

거친 로파이 스네어. 샘플레이트를 낮추고, 세게 칠수록 필터가 열리게 한다.

```json
{"FX On": {"item": "On"}, "FX Type": {"item": "8-Bit"}, "8-Bit Rate": {"text": "6 kHz"}, "8-Bit Flt Decay": {"norm": 0.6}, "Filter Type": {"item": "Low-Pass 12dB"}, "Filter Freq": {"text": "3 kHz"}, "Mod Src": {"item": "Velocity"}, "Mod Dest": {"item": "Filter"}, "Mod Amt": {"text": "30 %"}}
```

## 한계
- `insert_device`로 실리지 않는다. `load_browser_item`에 `uri`는 `query:Synths#Drum%20Sampler`, `root`는 `instruments`, `name_path`는 `["Drum Sampler"]`를 준다. 악기가 있는 트랙에 실으면 있던 악기가 교체된다.
- 샘플을 넣는 도구가 없다. 실은 뒤에 사용자에게 샘플을 넣어 달라고 한다. 도구로 샘플까지 넣어야 하면 Simpler와 `simpler_set_sample`을 쓴다.
- 샘플 게인은 `set_device`로 쓸 수 없다. Live의 API 문서에는 장치의 `gain` 속성이 있다. `lom_get`으로 읽히는지는 확인하지 못했다 [미검증].
- `Drum Rack`의 패드에 든 것은 체인 경로로 만진다. 패드를 찾는 법은 `drum-rack` 문서에 있다. 체인에 이 장치를 바로 넣을 수는 없다.
- 오실레이터로 음을 내는 악기가 아니다. 멜로디용 멀티샘플은 Sampler를 쓴다.
- 비슷한 샘플로 바꾸기, Simpler로 바꾸기, 기본 패드로 저장하기는 장치 화면과 메뉴에서만 된다.
