# Simpler

## 식별
- 키: `OriginalSimpler`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 63개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.11 Simpler(32.11.1~32.11.8), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
Simpler는 샘플 하나를 재생하는 악기다. 보이스는 샘플에서 정해 둔 구간을 재생한다. 그 소리는 필터를 지나고, 음량 엔벨로프와 `Volume`, 팬을 거쳐 나간다. 피치 엔벨로프는 음정을, 필터 엔벨로프는 컷오프를 움직인다. LFO는 음정, 컷오프, 음량, 팬을 움직인다. 재생 모드가 셋이다. Classic은 음높이가 있는 샘플을 건반으로 연주하는 모드이고 루프와 ADSR 엔벨로프를 쓴다. One-Shot은 드럼이나 짧은 구절을 한 번 재생하는 모노 모드다. Slicing은 샘플을 조각으로 나눠 건반마다 한 조각씩 재생한다. 재생 모드, 워프, 슬라이스 방식은 LOM 파라미터가 아니다. 샘플은 MCP 도구 `simpler_set_sample`(장치 경로와 오디오 파일의 절대 경로)로 넣는다. 샘플을 넣기 전에는 낼 소리가 없다. 처음 실으면 필터는 켜져 있지만 컷오프가 22 kHz로 열려 있다. 필터 엔벨로프, 피치 엔벨로프, LFO의 양은 모두 0이다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 재생 시작 위치 | `S Start` | 0~1 (0~100 %) | 샘플의 두 깃발 사이 구간에서 재생을 시작하는 위치. Classic에서 쓴다. One-Shot·Slicing에서 듣는지는 확인하지 못했다 [미검증] |
| 재생 길이 | `S Length` | 0~1 (0~100 %, 처음 100 %) | 깃발 사이 구간 가운데 재생하는 길이. 50 %면 절반만 재생한다. One-Shot에는 이 조절이 없다 |
| 샘플 루프 | `S Loop On`, `S Loop Length` | Off/On(처음 On), 0~1 (0~100 %, 처음 100 %) | 켜면 음을 누르고 있는 동안 샘플의 일부를 되풀이한다. `S Loop Length`는 되풀이하는 길이이고 루프가 켜져 있을 때만 듣는다. One-Shot에는 루프가 없다. Slicing에서도 듣지 않는 것으로 짐작한다 [미검증] |
| 루프 이음새 다듬기 | `S Loop Fade` | 0~1 (0~100 %) | 루프의 끝과 시작을 겹쳐서 이음새를 부드럽게 한다. 워프가 켜져 있으면 쓸 수 없다 |
| 0 지점에 맞추기 | `Snap` | Off/On(처음 On) | 구간과 루프의 경계를 파형이 0을 지나는 점에 맞춰 이음새의 잡음을 줄인다. 스테레오 샘플은 왼쪽 채널을 기준으로 한다 |
| 샘플 고르기 | `Sample Selector` | 0~127 | 매뉴얼의 Simpler 절에 없다. 샘플이 여러 개 든 프리셋에서 샘플을 고르는 값으로 짐작한다. 장치 객체에 `multi_sample_mode` 속성이 있다 [미검증] |
| 장치 출력 음량 | `Volume` | -36~36 dB (처음 -12 dB) | 악기 전체의 마지막 출력. 필터 뒤에 있다. raw 값이 dB 그대로다 |
| 벨로시티로 음량 바꾸기 | `Vol < Vel` | 0~1 (0~100 %, 처음 35 %) | 세게 칠수록 커지는 정도 |
| 팬 | `Pan`, `Pan < Rnd` | -1~1 (50L~50R), 0~1 (0~100 %) | 좌우 위치와, 음마다 위치를 무작위로 흔드는 양 |
| 두 겹으로 벌리기 | `Spread` | 0~100 % | 음마다 보이스 둘을 좌우로 벌리고 서로 어긋나게 해서 코러스처럼 만든다. 음이 시작할 때의 값이 그 음에 적용된다. CPU를 더 쓴다 |
| 전체 음정 옮기기 | `Transpose`, `Detune` | -48~48 st, -50~50 ct | 반음 단위와 센트 단위로 옮긴다. 옮기지 않으면 C3(MIDI 60)에서 샘플이 원래 음높이로 난다 |
| 글라이드 | `Glide Mode`, `Glide Time` | Off, Portamento, Glide / 0~1 (0.10 ms~10 s, 처음 50 ms) | 새 음이 앞 음의 음높이에서 미끄러져 온다. Glide는 모노로, Portamento는 폴리로 움직인다 |
| 음량 엔벨로프 | `Ve Attack`, `Ve Decay`, `Ve Sustain`, `Ve Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (1 ms~60 s, 처음 600 ms와 50 ms), Sustain 0~1 (-inf dB~0 dB, raw 0.5가 -20 dB, 처음 0 dB) | 음량의 어택, 디케이, 유지 레벨, 릴리스. Classic에서 쓴다. One-Shot은 엔벨로프 조절이 단순해져서 아래의 Fade In과 Fade Out을 쓴다. One-Shot·Slicing에서 이 네 값이 듣는지는 확인하지 못했다 [미검증] |
| 음량 엔벨로프 반복 | `Ve Mode` | None, Loop, Beat, Sync, Trigger | None이 아니면 음을 누르고 있는 동안 엔벨로프가 처음 값에서 다시 시작한다. Loop와 Trigger는 디케이가 끝났을 때, Beat와 Sync는 정한 박자 간격이 지났을 때 다시 시작한다. Loop와 Trigger의 차이, Beat와 Sync의 차이는 매뉴얼의 이 절에 없다 |
| 반복 시간과 간격 | `Ve Loop`, `Ve Retrig` | 0~1 (0.20 ms~20 s, 처음 100 ms), 0~14 (1/48~4, 처음 1/16) | `Ve Loop`는 Loop·Trigger에서 유지 레벨에서 처음 값으로 돌아가는 시간, `Ve Retrig`는 Beat·Sync의 간격으로 짐작한다. 매뉴얼은 이 둘을 Time과 Rate라고 부른다 [미검증] |
| One-Shot·Slicing의 페이드 | `Fade In`, `Fade Out` | 0~1 (0 ms~2 s, raw 0.5가 250 ms, 처음 둘 다 0.10 ms) | `Fade In`은 음이 최대 음량에 이르는 시간이다. `Fade Out`은 Trigger면 구간이 끝나기 전에 줄어드는 시간이고, Gate면 음을 뗀 뒤 사라지는 시간이다. Slicing에서는 재생 방식이 Mono·Poly면 조각마다, Thru면 누른 조각부터 구간 끝까지를 기준으로 잰다. Classic에서는 듣지 않는 것으로 짐작한다 [미검증] |
| 음 길이를 따를지 | `Trigger Mode` | Trigger, Gate | Trigger면 음을 떼도 끝까지 재생한다. Gate면 음을 떼는 순간 줄어들기 시작한다. One-Shot·Slicing에서 쓴다. Classic에서는 듣지 않는 것으로 짐작한다 [미검증] |
| 필터 켜기 | `F On` | Off/On(처음 On) | 필터를 켜고 끈다. 꺼져 있으면 아래 필터 파라미터를 바꿔도 소리가 변하지 않는다 |
| 필터 종류 | `Filter Type` | Lowpass, Highpass, Bandpass, Notch, Morph | 필터의 모양 |
| 필터 회로 | `Filter Circuit - LP/HP`, `Filter Circuit - BP/NO/Morph` | Clean, OSR, MS2, SMP, PRD / Clean, OSR | 필터의 성격. 종류가 Lowpass·Highpass면 앞의 파라미터를, 나머지면 뒤의 파라미터를 쓴다 |
| 필터 기울기 | `Filter Slope` | 12 dB, 24 dB(처음 24 dB) | 깎이는 가파르기. 24 dB가 CPU를 더 쓴다 |
| 필터 컷오프 | `Filter Freq` | 0~1 (30 Hz~22 kHz, 처음 22 kHz) | 필터가 걸리는 주파수. 처음에는 끝까지 열려 있다 |
| 필터 레조넌스 | `Filter Res` | 0~1.25 (0~125 %) | 컷오프 부근을 키운다 |
| 필터 모양을 연속으로 바꾸기 | `Filter Morph` | 0~1 | 종류가 Morph일 때 lowpass → bandpass → highpass → notch → lowpass로 움직인다 |
| 필터 드라이브 | `Filter Drive` | 0~24 dB | 필터 앞의 입력을 키워 찌그러뜨린다. 종류가 Lowpass·Highpass·Bandpass이고 회로가 Clean이 아닐 때만 듣는다 |
| 벨로시티·음높이로 컷오프 바꾸기 | `Filt < Vel`, `Filt < Key` | 0~1 (0~100 %), 0~1 (0~100 %, 처음 100 %) | 세게 칠수록, 높은 음일수록 컷오프가 올라가는 정도 |
| 필터 엔벨로프 켜기와 깊이 | `Fe On`, `Fe < Env` | Off/On(처음 On), -72~72(단위 표시 없음) | 필터 엔벨로프가 컷오프를 움직이는 양. 처음 0이라서 올려야 엔벨로프가 들린다. 단위는 반음으로 짐작한다 [미검증] |
| 필터 엔벨로프 | `Fe Attack`, `Fe Decay`, `Fe Sustain`, `Fe Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (1 ms~60 s), Sustain 0~1 (0~100 %, 처음 0 %) | 필터 엔벨로프의 어택, 디케이, 유지 레벨, 릴리스 |
| 피치 엔벨로프 켜기와 깊이 | `Pe On`, `Pe < Env` | Off/On(처음 On), -48~48 st | 피치 엔벨로프가 음정을 움직이는 폭. 처음 0 st라서 올리거나 내려야 들린다 |
| 피치 엔벨로프 | `Pe Attack`, `Pe Decay`, `Pe Sustain`, `Pe Release` | Attack 0~1 (0 ms~20 s), Decay·Release 0~1 (1 ms~60 s), Sustain -1~1 (-100~100 %, 처음 0 %) | 피치 엔벨로프의 어택, 디케이, 유지 레벨, 릴리스. 타악기 소리를 만들 때 쓴다 |
| LFO 켜기 | `L On` | Off/On(처음 On) | LFO를 켜고 끈다. LFO는 보이스마다 따로 돈다 |
| LFO 파형 | `L Wave` | Sine, Square, Triangle, Saw Down, Saw Up, Random | LFO의 모양 |
| LFO 속도 | `L Sync`, `L Rate`, `L Sync Rate` | Free, Sync / 0~1 (0.01 Hz~30 Hz, 처음 1 Hz) / 0~21 (1/64~8, 처음 1/16) | `L Sync`가 Free면 `L Rate`가, Sync면 `L Sync Rate`가 속도다. Sync는 템포에 맞춘다 |
| 음높이에 따른 LFO 속도 | `L R < Key` | 0~1 (0~100 %) | 높은 음일수록 LFO가 빨라지는 정도. 0이면 모든 보이스의 속도가 같다 |
| LFO가 커지는 시간 | `L Attack` | 0~1 (0.10 ms~20 s) | LFO가 최대 세기에 이르는 시간 |
| 음마다 LFO 다시 시작 | `L Retrig`, `L Offset` | Off/On(처음 On), 0~360° | 켜면 음마다 LFO의 위상이 `L Offset` 값에서 시작한다. `L Retrig`가 꺼져 있으면 `L Offset`은 듣지 않는다 |
| LFO가 흔드는 양 | `Vol < LFO`, `Pan < LFO`, `Pitch < LFO`, `Filt < LFO` | 0~1 (0~100 %), 0~1 (0~100 %), 0~1 (0~100 %, raw 0.5가 25 %), 0~24(단위 표시 없음) | LFO가 음량, 팬, 음정, 컷오프를 흔드는 양. 넷 다 처음 0이라서 올려야 LFO가 들린다 |
| 샘플 넣기·바꾸기 | 없음 | - | MCP 도구 `simpler_set_sample`에 장치 경로와 오디오 파일의 절대 경로를 준다. 이 프로젝트에서 확인된 도구다 |
| 재생 모드 | 없음 | - | Classic, One-Shot, Slicing 가운데 하나다. 장치 객체의 속성 `playback_mode`다. 샘플을 넣을 때 `simpler_set_sample`의 `playback_mode`로 함께 준다. 이 길의 쓰기는 Live에서 확인됐다. 모드만 바꿀 때는 `lom_set`으로 같은 속성을 쓴다. `lom_set`으로 쓴 기록은 없다 [미검증]. 도구 설명에는 0이 Classic, 1이 One-Shot, 2가 Slicing이라고 적혀 있다 |
| 동시 발음 수와 같은 음 끊기 | 없음 | - | 장치 화면의 Voices와 Retrig다. Retrig를 켜면 울리고 있는 음을 다시 칠 때 앞의 음이 끊긴다. One-Shot은 항상 모노다. 장치 객체에 `voices`, `retrigger` 속성이 있다. 쓰기는 확인하지 못했다 [미검증] |
| Slicing의 재생 방식 | 없음 | - | Mono, Poly, Thru 가운데 하나다. Thru는 누른 조각부터 구간 끝까지 이어서 재생한다. 장치 객체에 `slicing_playback_mode` 속성이 있다. 쓰기와 값의 대응은 확인하지 못했다 [미검증] |
| 슬라이스 방식 | 없음 | - | Slice By(Transient, Beat, Region, Manual)와 Sensitivity, Division, Regions, 조각을 옮기고 지우기는 샘플 쪽 설정이다. 장치 화면에서 한다. 장치 경로 뒤에 `sample`을 붙인 객체에 속성이 있는지는 `lom_describe`로 확인한다. 장치 객체에 `pad_slicing` 속성도 있는데 뜻은 확인하지 못했다 [미검증] |
| 워프 | 없음 | - | Warp 스위치와 워프 모드는 샘플 쪽 설정이다. 켜면 어느 음을 쳐도 샘플이 세트의 템포에 맞춰 재생된다. 장치 화면에서 한다. `sample` 객체의 속성으로 닿는지는 `lom_describe`로 확인한다. Warp as, ÷2, ×2 버튼은 장치 객체의 메서드 `warp_as`, `warp_half`, `warp_double`로 있지만 `lom_call`이 허용하는 메서드가 아니다. 사용자가 버튼을 누른다 [미검증] |
| 샘플 구간의 깃발과 샘플 Gain | 없음 | - | 재생할 수 있는 구간의 시작과 끝, 샘플 자체의 게인은 장치 화면에서 정한다. `sample` 객체의 속성으로 닿는지는 `lom_describe`로 확인한다 [미검증] |
| 뒤집기와 잘라내기 | 없음 | - | 메뉴의 Reverse와 Crop이다. 원본 파일은 그대로 두고 사본을 만든다. 장치 객체에 `reverse`, `crop` 메서드가 있고 `lom_call`이 허용한다. 호출은 Live에서 확인하지 못했다 [미검증] |
| 피치 벤드 폭 | 없음 | - | 매뉴얼에는 ±5 반음으로 적혀 있다. 장치 객체에 `pitch_bend_range`, `note_pitch_bend_range` 속성이 있다. 쓰기는 확인하지 못했다 [미검증] |
| 그 밖의 메뉴 기능 | 없음 | - | Normalize Volumes, 루프의 선형 크로스페이드, Simpler -> Sampler 변환, Slice to Drum Rack, Slice to New MIDI Track은 사용자가 장치의 메뉴에서 한다 |

## 헷갈리는 이름
- 컷오프는 `Filter Freq`다. 처음에는 22 kHz로 열려 있어서 필터가 켜져 있어도 소리가 그대로다. `F On`이 Off면 `Filter Freq`를 바꿔도 소리가 변하지 않는다. 처음 실은 상태에서는 `F On`이 On이다. 프리셋에서는 `get_device`로 `F On`을 먼저 본다. Operator의 스위치 이름은 `Filter On`이고 여기서는 `F On`이다.
- 엔벨로프 이름의 앞 글자가 주인을 뜻한다. `Ve`는 음량, `Fe`는 필터, `Pe`는 피치다. Operator에서 오실레이터마다 있던 `Ae`~`De`의 자리에 Simpler는 `Ve` 하나가 있다. `Le`는 없다. LFO가 커지는 시간은 `L Attack`이다.
- "어택을 느리게"는 Classic에서는 `Ve Attack`, "릴리스를 길게"는 `Ve Release`다. One-Shot과 Slicing에서는 `Fade In`과 `Fade Out`이 그 자리에 있다. 어느 모드인지는 파라미터 목록에 나오지 않는다. `lom_get`으로 장치 객체의 `playback_mode`를 읽는다.
- 엔벨로프의 깊이는 `Fe < Env`와 `Pe < Env`다. Operator의 `Fe Amount`, `Pe Amount`와 이름도 단위도 다르다(`Pe < Env`는 반음이고 Operator의 `Pe Amount`는 %다). 둘 다 처음 0이라서 `Fe Decay`나 `Pe Decay`만 바꾸면 소리가 변하지 않는다. `Fe On`과 `Pe On`은 처음부터 On이다.
- LFO는 `L On`이 처음부터 On이지만 `Vol < LFO`, `Pan < LFO`, `Pitch < LFO`, `Filt < LFO`가 모두 0이라서 들리지 않는다. `Filt < LFO`는 Operator에서는 Off/On 스위치이고 여기서는 0~24의 양이다. Operator의 `LFO Rate`, `LFO Type`, `LFO Retrigger`는 여기서 `L Rate`, `L Wave`, `L Retrig`다.
- 음량에 닿는 것이 셋이다. `Volume`은 악기 전체의 출력이고 raw 값이 dB다(Operator의 `Volume`은 raw 0~1이다). `Ve Sustain`은 엔벨로프의 유지 레벨이다. 샘플의 Gain은 `Volume`과 따로 있는 샘플 쪽 게인이고 LOM 파라미터가 아니다. "소리가 작다"면 `Volume`을 쓴다.
- "옥타브 올려줘"는 `Transpose` 12다. `Detune`은 ±50 ct의 미세 조율이고 소리를 두껍게 하지 않는다. "디튠해서 두껍게"는 `Spread`다. `Pe < Env`는 시간에 따라 움직이는 음정이다.
- Loop가 둘이다. `S Loop On`과 `S Loop Length`는 샘플의 루프다. `Ve Mode`의 Loop와 `Ve Loop`는 음량 엔벨로프의 반복이다. Trigger도 둘이다. `Trigger Mode`의 Trigger는 음 길이를 무시하고 끝까지 재생하는 것이고, `Ve Mode`의 Trigger는 엔벨로프 반복 방식이다.
- Retrig가 셋이다. `Ve Retrig`는 Beat·Sync 모드의 반복 간격이다. `L Retrig`는 LFO를 음마다 다시 시작한다. 장치 화면의 Retrig(장치 객체의 `retrigger`)는 같은 음을 다시 칠 때 앞의 음을 끊는다.
- Operator의 `Panorama`는 여기서 `Pan`이다. Operator의 `Glide On`은 없고 `Glide Mode`에서 Off, Portamento, Glide를 고른다. 리버브 같은 이펙트는 Simpler 안에 없다. 트랙에 이펙트 장치를 따로 넣는다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 것이다. 소리는 Live에서 확인하지 않았다 [미검증]. 모두 `simpler_set_sample`로 샘플을 넣은 뒤에 쓴다. 재생 모드는 `params`에 넣을 수 없어서 레시피마다 전제로 적었다.

원샷 드럼. 재생 모드가 One-Shot인 것이 전제다. 음 길이로 꼬리를 자르도록 Gate로 바꾸고 짧게 페이드한다.

```json
{"Trigger Mode": {"item": "Gate"}, "Fade Out": {"text": "30 ms"}, "Vol < Vel": {"text": "60 %"}, "Volume": {"db": -6}}
```

루프 패드. 재생 모드가 Classic이고 워프가 꺼져 있는 것이 전제다. 샘플의 절반을 되풀이하고 이음새를 겹친다. 어택과 릴리스를 길게 하고 Spread로 벌린다.

```json
{"S Loop On": 1, "S Loop Length": {"text": "50 %"}, "S Loop Fade": {"text": "20 %"}, "Ve Attack": {"text": "800 ms"}, "Ve Release": {"text": "2 s"}, "Spread": 40, "Filter Freq": {"text": "2 kHz"}, "Filter Res": {"text": "20 %"}}
```

플럭. 재생 모드가 Classic인 것이 전제다. 로우패스를 낮추고 필터 엔벨로프로 짧게 연다. 음량도 빨리 줄인다.

```json
{"Filter Type": {"item": "Lowpass"}, "Filter Freq": {"text": "300 Hz"}, "Filter Res": {"text": "30 %"}, "Fe < Env": 36, "Fe Decay": {"text": "250 ms"}, "Ve Decay": {"text": "400 ms"}, "Ve Sustain": 0, "Ve Release": {"text": "150 ms"}}
```

음정이 떨어지는 타악기. 재생 모드가 Classic인 것이 전제다. 루프를 끈다. 피치 엔벨로프로 음정이 12반음 위에서 시작해 빠르게 내려오게 한다.

```json
{"S Loop On": 0, "Pe < Env": 12, "Pe Decay": {"text": "60 ms"}, "Ve Release": {"text": "200 ms"}}
```

## 한계
- 샘플은 `simpler_set_sample`로 넣는다. 오디오 파일의 절대 경로가 있어야 한다. 이 도구는 경로가 꼭 있어야 해서, 모드만 바꿀 때는 `lom_set`으로 `playback_mode`를 쓴다. 쓴 뒤에 `lom_get`으로 값을 다시 읽는다.
- 재생 모드, 보이스 수, Slicing의 재생 방식, 워프, 슬라이스 방식, 샘플 구간의 깃발, 샘플 Gain은 LOM 파라미터가 아니다. 장치 객체에 `playback_mode`, `voices`, `retrigger`, `slicing_playback_mode`, `pitch_bend_range`, `note_pitch_bend_range`, `multi_sample_mode`, `pad_slicing` 속성과 `reverse`, `crop`, `warp_as`, `warp_double`, `warp_half` 메서드가 있다는 것까지만 확인됐다. Live에서 쓰기가 확인된 것은 `simpler_set_sample`을 거친 `playback_mode`뿐이다.
- 모드에 따라 듣지 않는 파라미터가 있다. 매뉴얼에 적힌 것은 One-Shot에 Length, 루프, Voices가 없다는 것과, Fade In·Fade Out·Trigger와 Gate가 One-Shot과 Slicing의 조절이라는 것이다. 나머지 조합은 표에 [미검증]으로 적었다. 값을 쓴 뒤에 사용자에게 소리를 확인받는다.
- 슬라이스의 위치와 개수, 워프 마커는 사용자가 장치 화면에서 다룬다. 조각을 Drum Rack으로 나누는 것도 사용자가 메뉴에서 한다.
- `Fade In`과 `Fade Out`은 카탈로그의 기본 raw 값(0과 0.135721)이 처음 표시(둘 다 0.10 ms)와 맞지 않는다. raw 숫자 대신 `{"text": "30 ms"}`처럼 쓴다.
- 프리셋이 랙으로 실리면 Simpler는 체인 안에 있다. Drum Rack의 패드에 든 Simpler도 체인 안의 장치다.
