# Vocoder

## 식별
- 키: `Vocoder`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 24개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.42 Vocoder, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 한 소리의 움직임(모듈레이터, 보통 목소리)을 다른 소리(캐리어, 보통 신스)에 입힌다. 로봇 목소리, 말하는 신스, 드럼 리듬을 입힌 패드를 만든다.
- 놓는 자리: 모듈레이터 트랙에 넣는다. 목소리 트랙에 넣고 캐리어로 쓸 신스 트랙은 장치 화면에서 고른다. 신스 트랙에 넣지 않는다.
- 레벨: 캐리어와 밴드에 따라 음량이 크게 달라진다. `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 보통 100 %로 둔다. 내리면 원래 목소리가 섞인다.

## 신호 흐름
이 트랙의 소리(모듈레이터)와 캐리어가 저마다 여러 개의 밴드패스 필터로 나뉜다. 모듈레이터의 밴드마다 크기를 재고, 그 크기로 캐리어의 같은 밴드를 키우고 줄인다. 캐리어는 Noise, External, Modulator, Pitch Tracking 가운데 하나다. 'ㅅ'이나 'ㅍ' 같은 무성음은 따로 감지해 잡음으로 채울 수 있다. 밴드를 모두 더한 소리가 `Output`을 지나고 `Dry/Wet`에서 원음과 섞인다. 캐리어의 종류와 밴드의 수는 파라미터 목록에 없어서 사용자가 장치 화면에서 고른다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 캐리어 고르기 | 없음 | - | Carrier에서 Noise, External, Modulator, Pitch Tracking을 고른다. External이면 Audio From에서 트랙과 탭 지점도 고른다. 장치 화면에서 사용자가 한다. 장치의 속성에도 없어서 도구로 할 수 없다 |
| 밴드 수와 밴드별 크기 | 없음 | - | Bands의 수와 가운데 디스플레이의 밴드별 크기는 장치 화면에서 바꾼다. 밴드가 많으면 말이 또렷하고 CPU를 더 쓴다 |
| 밴드의 범위 | `Lower Filter Band`, `Upper Filter Band` | 1.30~3.30 (20 Hz~2 kHz, 처음 80 Hz), 2.30~4.26 (200 Hz~18 kHz, 처음 12 kHz) | 필터들이 차지하는 주파수의 아래와 위 끝. 소리가 따가우면 위를, 웅웅거리면 아래를 좁힌다. 장치 화면의 이름은 Range다 |
| 밴드 폭 | `Filter Width` | 0.1~2 (10~200 %, 처음 100 %) | 밴드마다 걸리는 폭. 작으면 몇 개의 높이만 남아 가늘게 들린다. 100 %가 가장 정확하다. 장치 화면의 이름은 BW다 |
| 밴드의 성격 | `Precise/Retro` | Off/On (처음 Off) | Precise는 밴드의 폭과 크기가 모두 같다. Retro는 높은 밴드일수록 좁고 크다. On이 Retro인 것으로 본다 [미검증] |
| 포먼트 | `Formant Shift` | -36~36 (처음 0) | 캐리어 쪽 필터의 주파수를 옮긴다. 목소리의 굵기가 바뀐다. 조금만 바꿔도 많이 달라진다. 장치 화면의 이름은 Formant다 |
| 모듈레이터를 따르는 정도 | `Envelope Depth` | 0~2 (0~200 %, 처음 100 %) | 0 %면 목소리의 움직임이 사라지고 캐리어만 남는다. 100 %가 보통의 보코더다. 200 %면 큰 피크만 남는다. 장치 화면의 이름은 Depth다 |
| 반응 빠르기 | `Attack Time`, `Release Time` | 0~3 (1 ms~1 s, 처음 1 ms), 1~4.48 (10 ms~30 s, 처음 150 ms) | 모듈레이터의 크기 변화를 따라가는 시간. 아주 짧으면 찌그러질 수 있다. 릴리스가 길면 소리가 이어져 말이 뭉개진다 |
| 게이트 | `Gate Threshold` | -60~12 dB (처음 -60이고 표시는 -inf dB) | 이보다 작은 밴드는 소리를 내지 않는다. 목소리 트랙의 잡음을 막는다. 장치 화면의 이름은 Gate다 |
| 캐리어 밝게 | `Enhance` | Off/On (처음 Off) | 캐리어의 주파수 균형과 크기를 고르게 해서 밝게 만든다. External 캐리어에서 말이 또렷해진다 |
| 무성음의 크기 | `Unvoiced Level` | 0~1 (-inf~0 dB, 처음 -inf dB, raw 0.5가 -20 dB, 0.75가 -10 dB) | 무성음 자리에 넣는 잡음의 크기. 처음에는 꺼진 것과 같다. 장치 화면의 이름은 Unvoiced다 |
| 무성음 감지 | `Unvoiced Sensitivity`, `Unvoiced Speed` | 0~1 (0~100 %, 처음 50 %), Fast/Slow (처음 Fast) | `Unvoiced Sensitivity`가 100 %면 잡음이 늘 나고 0 %면 캐리어만 쓴다. 장치 화면의 이름은 Sens.다. `Unvoiced Speed`는 유성음과 무성음을 오가는 빠르기다 |
| 채널 | `Mono/Stereo` | Mono, Stereo, L/R (처음 Stereo) | Mono는 둘 다 모노, Stereo는 캐리어만 스테레오, L/R은 둘 다 스테레오다 |
| 잡음 캐리어의 색 | `Noise Rate`, `Noise Crackle` | 2~4.30 (100 Hz~20 kHz, 처음 20 kHz), 0~1 (0~100 %, 처음 100 %) | 캐리어가 Noise일 때만 쓴다. `Noise Rate`를 내리면 음질이 떨어지고, `Noise Crackle`을 내리면 잡음이 성기게 튄다. 장치 화면에서는 X-Y 디스플레이다. 가로와 세로를 두 이름에 이은 것은 이름으로 짐작했다 [미검증] |
| 음높이 감지 범위 | `Lower Pitch Detection`, `Upper Pitch Detection` | 1.48~2.48 (30~300 Hz, 처음 80 Hz), 2.48~3.48 (300 Hz~3 kHz, 처음 500 Hz) | 캐리어가 Pitch Tracking일 때만 쓴다. 목소리의 음역에 맞추면 음을 덜 놓친다. 장치 화면의 이름은 Low와 High다 |
| 내장 오실레이터 | `Oscillator Waveform`, `Oscillator Pitch` | Saw, Pulse10, Pulse25, Pulse48 (처음 Saw), -36~36 (처음 0) | 캐리어가 Pitch Tracking일 때만 쓴다. 파형과 음정을 정한다. 음정의 단위는 반음으로 본다 [미검증] |
| 외부 캐리어의 크기 | `Ext. In Gain` | 0~1 (-inf~24 dB, 처음 0 dB, raw 0.5가 4 dB) | 캐리어가 External일 때 들어오는 소리의 크기. 매뉴얼에 없어 이름으로 짐작했다 [미검증] |
| 출력 음량 | `Output` | -24~24 dB (처음 0 dB) | 처리된 소리의 크기. 장치 화면의 이름은 Level이다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %면 보코더 소리만 나간다 |

## 헷갈리는 이름
- 포먼트와 음정은 다르다. `Formant Shift`는 목소리의 굵기다. 음정은 캐리어가 정한다. External이면 신스가 치는 음이다. Pitch Tracking이면 목소리의 음을 따라가고 `Oscillator Pitch`가 거기서 얼마나 옮길지 정한다.
- 시간과 주파수의 raw 값이 Hz나 ms가 아니다. `Attack Time`의 raw 2는 100 ms이고 `Lower Filter Band`의 raw 2는 100 Hz다. `{"text": "100 Hz"}`처럼 쓴다.
- `Filter Width`와 `Envelope Depth`는 raw 1이 100 %다. `{"norm": 1.0}`은 200 %가 된다.
- "말이 안 들려"는 `Unvoiced Level`과 `Enhance`를 올리는 것이 먼저다. `Output`만 올리면 뭉개진 채로 커진다.
- 크기가 넷이다. `Output`은 나가는 소리, `Ext. In Gain`은 캐리어, `Unvoiced Level`은 무성음의 잡음, `Gate Threshold`는 밴드를 막는 기준이다.
- `Noise Rate`와 `Noise Crackle`은 무성음의 잡음이 아니라 Noise 캐리어의 값이다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증]. 캐리어는 파라미터가 아니므로 사용자가 먼저 장치 화면에서 고른다.

노래하는 신스와 로봇 목소리
사용자가 Carrier를 External로, Audio From을 신스 트랙으로 고른다. 배음이 많은 톱니파 신스가 잘 맞는다.

```json
{"Envelope Depth": {"text": "100 %"}, "Enhance": {"item": "On"}, "Unvoiced Level": {"text": "-15 dB"}, "Unvoiced Sensitivity": {"text": "50 %"}, "Attack Time": {"text": "2 ms"}, "Release Time": {"text": "80 ms"}, "Dry/Wet": {"text": "100 %"}}
```

목소리 굵기 바꾸기
사용자가 Carrier를 Modulator로 고른다. 내리면 굵어지고 올리면 가늘어진다.

```json
{"Envelope Depth": {"text": "100 %"}, "Enhance": {"item": "On"}, "Formant Shift": -4}
```

목소리를 따라가는 오실레이터
사용자가 Carrier를 Pitch Tracking으로 고른다. 단음 목소리에서만 음을 제대로 따라간다.

```json
{"Oscillator Waveform": {"item": "Pulse25"}, "Oscillator Pitch": -12, "Lower Pitch Detection": {"text": "80 Hz"}, "Upper Pitch Detection": {"text": "500 Hz"}, "Unvoiced Level": {"text": "-20 dB"}, "Enhance": {"item": "On"}}
```

## 한계
- 캐리어의 종류, 외부 캐리어의 트랙, 밴드의 수는 파라미터가 아니다. 처음 실었을 때 무엇이 골라져 있는지도 카탈로그에 없다. 레시피를 쓰기 전에 사용자에게 Carrier를 확인받는다.
- 캐리어 종류에 맞지 않는 파라미터도 목록에 그대로 있고 값도 써진다.
- External 캐리어는 신스가 소리를 내고 있어야 들린다. 목소리와 신스가 함께 재생되는지 확인한다. 신스의 원래 소리가 함께 들리면 사용자에게 신스 트랙의 출력을 줄일지 묻는다.
- Pitch Tracking은 화음이나 드럼에서 음이 마구 튄다.
- Live Intro와 Lite에는 이 장치가 없다.
