# Reverb

## 식별
- 키: `Reverb`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 33개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.32 Reverb, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 소리에 공간의 울림을 더한다. 여러 트랙을 한 공간에 모으거나 소리를 뒤로 물릴 때 쓴다.
- 놓는 자리: 보통 리턴에 두고 센드로 보낸다. 한 소리만의 효과면 트랙에 직접 넣는다.
- 레벨: 울림의 크기는 `Reflect Level`과 `Diffuse Level`로 맞춘다. 전체 출력 음량 파라미터는 없다.
- Dry/Wet: `Dry/Wet`. 처음 값은 55 %다. 리턴에서는 100 %, 트랙에 직접 넣으면 10~25 %에서 시작한다.

## 신호 흐름
들어온 소리는 입력 필터로 저역과 고역을 덜고 `Predelay`만큼 늦어진다. 그 다음 벽에 처음 부딪힌 소리인 초기 반사가 나오고, 이어서 촘촘한 꼬리인 확산이 나온다. 꼬리는 `Decay Time` 동안 줄어들고, 고역과 저역 필터가 대역마다 더 빨리 줄어들게 한다. 코러스가 꼬리를 살짝 흔든다. 초기 반사는 `Reflect Level`, 꼬리는 `Diffuse Level`로 크기를 정하고 `Dry/Wet`에서 원음과 섞는다. 처음 실으면 꼬리는 1.2초이고 입력의 고역 자르기가 켜져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 울림이 시작되기까지 | `Predelay` | 0~1 (0.5~250 ms, 처음 2.5 ms, raw 0.5가 11.2 ms, 0.75가 52.9 ms) | 원음 뒤 첫 반사까지의 시간. 자연스러운 공간은 1~25 ms다. 길면 원음이 또렷하게 앞에 남는다 |
| 입력 저역 자르기 | `In Lo Cut On` | Off/On (처음 Off) | 울림에 들어가는 소리의 저역을 던다. 장치 화면의 이름은 Lo Cut이다 |
| 입력 고역 자르기 | `In Hi Cut On` | Off/On (처음 On) | 울림에 들어가는 소리의 고역을 던다. 장치 화면의 이름은 Hi Cut이다 |
| 입력 필터의 자리와 폭 | `Input Freq`, `Input Width` | 0~1 (50 Hz~18 kHz, 처음 830 Hz), 0~1 (0.50~9.00, 처음 5.85) | 두 자르기가 함께 쓰는 가운데 주파수와 남길 폭. 폭이 작으면 가운데만 남는다 |
| 초기 반사 흔들기 | `ER Spin On` | Off/On (처음 On) | 초기 반사를 천천히 흔든다. 끄면 CPU를 조금 아낀다 |
| 흔드는 속도와 깊이 | `ER Spin Rate`, `ER Spin Amount` | 0~1 (0.07~1.3 Hz, 처음 0.3 Hz), 0~1 (2~55, 처음 17.5) | 깊이를 올리면 꼬리의 음색 치우침이 준다. 속도가 너무 빠르면 음이 흔들리고 좌우로 돈다 |
| 초기 반사의 모양 | `ER Shape` | 0~1 (0~1, 처음 0.5) | 작으면 반사가 천천히 줄고 꼬리가 일찍 시작된다. 크면 반사가 빨리 줄고 꼬리가 늦게 시작된다. 크면 원음이 더 잘 들린다 |
| 꼬리의 고역 줄이기 | `Diff. Hi On` | Off/On (처음 On) | 켜면 꼬리의 고역이 더 빨리 사라진다. 공기와 벽이 흡수하는 것을 흉내 낸다 |
| 고역 필터의 종류 | `Diff. Hi Type` | Shelf, Lowpass (처음 Shelf) | Shelf는 고역을 일정하게 낮추고, Lowpass는 위로 갈수록 더 없앤다. 이름으로 짐작했다 [미검증] |
| 고역 필터의 자리와 정도 | `Diff. Hi Freq`, `HiShelf Gain` | 0~1 (20 Hz~16 kHz, 처음 4.5 kHz), 0~1 (0.20~1.00, 처음 0.70) | 이 주파수 위가 빨리 줄어든다. `HiShelf Gain`은 작을수록 더 빨리 줄고 1이면 그대로일 것이다. Shelf에서만 들을 것이다 [미검증] |
| 꼬리의 저역 줄이기 | `Diff. Lo On` | Off/On (처음 Off) | 켜면 꼬리의 저역이 더 빨리 사라진다. 웅웅거릴 때 쓴다 |
| 저역 필터의 자리와 정도 | `Diff. Lo Freq`, `LowShelf Gain` | 0~1 (20 Hz~15 kHz, 처음 90 Hz), 0~1 (0.20~1.00, 처음 0.75) | 이 주파수 아래가 빨리 줄어든다. `Diff. Lo On`이 꺼져 있으면 바꿔도 소리가 그대로다. 작을수록 더 빨리 준다고 본다 [미검증] |
| 꼬리 흔들기 | `Chorus On`, `Chorus Rate`, `Chorus Amount` | Off/On (처음 On), 0~1 (0.01~8 Hz, 처음 0.02 Hz), 0~1 (0.01~4.00, 처음 0.02) | 꼬리를 흔들어 부드럽게 한다. 속도와 깊이를 정한다 |
| 울림의 길이 | `Decay Time` | 0~1 (200 ms~60 s, 처음 1.2 s, raw 0.25가 832 ms, 0.5가 3.46 s, 0.75가 14.4 s) | 꼬리가 60 dB 작아지기까지의 시간. 장치 화면의 이름은 Decay다 |
| 꼬리의 촘촘함 | `Diffusion`, `Scale` | 0~1 (0.1~96 %, 처음 60 %), 0~1 (5~100 %, 처음 40 %) | `Diffusion`은 반사가 모인 정도, `Scale`은 그 결의 거칠기다. 공간이 아주 작을 때 음색이 크게 달라진다 |
| 공간의 크기 | `Room Size` | 0~1 (0.22~500, 처음 100, raw 0.5가 10.54) | 크면 메아리처럼 흩어진다. 아주 작으면 금속 같은 음색이 난다. 장치 화면의 이름은 Size다 |
| 크기를 바꿀 때의 처리 | `Size Smoothing` | None, Slow, Fast (처음 Fast) | None은 바로 바꿔 잡음이 날 수 있다. Slow와 Fast는 미끄러지듯 바꾼다. 장치 화면의 이름은 Smooth다 |
| 좌우 넓이 | `Stereo Image` | 0~1 (0~120, 처음 100) | 0이면 모노, 120이면 좌우가 서로 다른 울림을 듣는다. 단위는 도다. 장치 화면의 이름은 Stereo다 |
| 품질 | `Density` | Sparse, Low, Mid, High (처음 Low) | High가 가장 풍부하고 CPU를 가장 많이 쓴다. Sparse가 가장 적게 쓴다 |
| 꼬리 붙잡기 | `Freeze On` | Off/On (처음 Off) | 켜면 지금의 꼬리가 거의 끝없이 이어진다 |
| 붙잡은 동안 꼬리 유지 | `Flat On` | Off/On (처음 On) | `Freeze On`일 때 고역과 저역 필터를 건너뛰어 꼬리가 줄지 않게 한다. 끄면 그 대역은 계속 줄어든다 |
| 붙잡은 동안 입력 막기 | `Cut On` | Off/On (처음 On) | `Freeze On`일 때 새 소리가 꼬리에 더해지지 않게 한다. 끄면 계속 쌓인다 |
| 초기 반사의 크기 | `Reflect Level` | 0~1 (-30~6 dB, 처음 0 dB, raw 0.25가 -5.7 dB) | 공간의 벽이 가까이 느껴지게 하는 소리. 장치 화면의 이름은 Reflect다 |
| 꼬리의 크기 | `Diffuse Level` | 0~1 (-30~6 dB, 처음 0 dB, raw 0.25가 -5.7 dB) | 길게 남는 소리. 장치 화면의 이름은 Diffuse다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 55 %) | 100 %면 울림만 나간다 |

## 헷갈리는 이름
- "리버브 길게"는 `Decay Time`이다. `Room Size`는 공간의 크기라서 꼬리의 길이보다 소리의 결을 바꾼다.
- 저역과 고역을 더는 자리가 둘이다. `In Lo Cut On`과 `In Hi Cut On`은 울림에 들어가기 전이고, `Diff. Lo On`과 `Diff. Hi On`은 꼬리가 줄어드는 빠르기다. "리버브가 웅웅거려"는 `In Lo Cut On`부터 켠다.
- `Input Freq`는 자르는 경계가 아니라 남길 대역의 가운데다. 저역을 덜 자르려면 `Input Freq`를 내리거나 `Input Width`를 넓힌다.
- `Diffusion`은 결의 촘촘함이고 `Diffuse Level`은 꼬리의 음량이다.
- `HiShelf Gain`과 `LowShelf Gain`은 dB가 아니라 0.20~1.00의 배율이다.
- `Flat On`과 `Cut On`은 `Freeze On`이 꺼져 있으면 들리지 않는다. `Cut On`은 저역을 자르는 스위치가 아니다.
- Hybrid Reverb의 길이는 `Decay`이고 여기서는 `Decay Time`이다.

## 레시피
리턴에 두는 기본 울림
저역을 덜고 원음과 조금 떨어뜨린 2.5초 울림.

```json
{"Decay Time": {"text": "2.5 s"}, "Predelay": {"text": "20 ms"}, "In Lo Cut On": {"item": "On"}, "In Hi Cut On": {"item": "On"}, "Input Freq": {"text": "1.5 kHz"}, "Input Width": {"text": "5.0"}, "Density": {"item": "High"}, "Dry/Wet": {"norm": 1.0}}
```

작은 방
드럼이나 기타에 짧은 공간감을 준다. 트랙에 직접 넣는 비율이다.

```json
{"Decay Time": {"text": "500 ms"}, "Predelay": {"text": "3 ms"}, "Room Size": {"text": "20"}, "Reflect Level": {"db": 2}, "Diffuse Level": {"db": -6}, "Dry/Wet": {"norm": 0.15}}
```

어둡고 긴 패드 울림
고역이 먼저 사라지고 꼬리가 넓게 퍼진다.

```json
{"Decay Time": {"text": "7 s"}, "Predelay": {"text": "30 ms"}, "Diff. Hi On": {"item": "On"}, "Diff. Hi Freq": {"text": "2.5 kHz"}, "HiShelf Gain": {"text": "0.50"}, "Diff. Lo On": {"item": "On"}, "Diff. Lo Freq": {"text": "200 Hz"}, "Chorus On": {"item": "On"}, "Chorus Amount": {"text": "0.5"}, "Chorus Rate": {"text": "0.3 Hz"}, "Stereo Image": {"text": "120"}, "Density": {"item": "High"}, "Dry/Wet": {"norm": 1.0}}
```

울림 붙잡기
소리가 나는 동안 켜면 그 순간의 꼬리가 이어진다. 끝낼 때 `Freeze On`을 끈다.

```json
{"Freeze On": {"item": "On"}, "Flat On": {"item": "On"}, "Cut On": {"item": "On"}}
```

## 한계
- 전체 출력 음량이 없다. 리턴에서는 리턴 트랙의 음량으로 맞춘다.
- 실제 공간을 녹음한 임펄스 응답은 쓸 수 없다. 그런 울림은 Hybrid Reverb를 쓴다.
- `Density`의 Low와 Mid는 매뉴얼에 따로 설명이 없다.
