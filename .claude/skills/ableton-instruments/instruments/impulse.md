# Impulse

## 식별
- 키: `InstrumentImpulse`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 164개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.7 Impulse(32.7.1~32.7.7), https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 신호 흐름
샘플 슬롯이 여덟 개인 드럼 샘플러다. 슬롯마다 샘플 하나가 들어간다. 노트가 들어오면 그 슬롯의 샘플이 시작점, 음정, 스트레치를 거쳐 재생된다. 매뉴얼은 그다음을 필터, 새추레이터, 엔벨로프, 팬과 음량의 순서로 설명한다. 안에서도 그 순서인지는 확인하지 못했다 [미검증]. 여덟 슬롯의 소리가 합쳐지고 전체 음량을 지나 나간다. 슬롯 1이 C3에서 울리고 나머지는 C4까지 차례로 이어진다. 여덟 개이므로 흰 건반일 것이다. 번호로는 60, 62, 64, 65, 67, 69, 71, 72다 [미검증]. 벨로시티와 무작위 값이 음정, 필터, 팬 같은 파라미터를 칠 때마다 움직일 수 있다. 처음 실으면 슬롯이 비어 있어서 소리가 나지 않는다.

## 기능 → 파라미터
이름 앞의 숫자가 슬롯 번호다. 슬롯 1이 맨 왼쪽이다. 한 행의 여덟 이름은 범위와 뜻이 같다.

| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 전체 음량 | `Global Volume` | -36~36 dB (처음 0 dB) | 악기 전체의 출력. 장치 화면의 이름은 Volume이다 |
| 전체 길이 | `Global Time` | -1~1 (-100~100 %, 처음 0 %) | 모든 슬롯의 스트레치와 디케이를 함께 바꾼다. 낮추면 짧아지고 높이면 늘어진다. 장치 화면의 이름은 Time이다 |
| 전체 음정 | `Global Transpose` | -48~48 st (처음 0) | 모든 슬롯의 음정을 반음 단위로 옮긴다. 장치 화면의 이름은 Transp다 |
| 슬롯에 샘플 넣기 | 없음 | - | 사용자가 브라우저나 클립에서 슬롯으로 끌어다 놓는다 |
| 재생 시작점 | `1 Start`, `2 Start`, `3 Start`, `4 Start`, `5 Start`, `6 Start`, `7 Start`, `8 Start` | 0~100 ms (처음 0) | 샘플의 앞을 그만큼 건너뛰고 시작한다. 올리면 첫 타격이 깎인다 |
| 음정 | `1 Transpose`, `2 Transpose`, `3 Transpose`, `4 Transpose`, `5 Transpose`, `6 Transpose`, `7 Transpose`, `8 Transpose` | -48~48 st (처음 0) | 그 슬롯의 음정. 장치 화면의 이름은 Transp다 |
| 벨로시티로 음정 바꾸기 | `1 Transpose <- Vel`, `2 Transpose <- Vel`, `3 Transpose <- Vel`, `4 Transpose <- Vel`, `5 Transpose <- Vel`, `6 Transpose <- Vel`, `7 Transpose <- Vel`, `8 Transpose <- Vel` | 0~1 (0~100 %, 처음 0 %) | 노트의 벨로시티가 음정을 움직이는 정도 |
| 무작위로 음정 바꾸기 | `1 Transpose <- Random`, `2 Transpose <- Random`, `3 Transpose <- Random`, `4 Transpose <- Random`, `5 Transpose <- Random`, `6 Transpose <- Random`, `7 Transpose <- Random`, `8 Transpose <- Random` | 0~1 (0~100 %, 처음 0 %) | 칠 때마다 음정이 달라지는 정도 |
| 스트레치 방식 | `1 Stretch Mode`, `2 Stretch Mode`, `3 Stretch Mode`, `4 Stretch Mode`, `5 Stretch Mode`, `6 Stretch Mode`, `7 Stretch Mode`, `8 Stretch Mode` | Stretch Mode A, Stretch Mode B (처음 A) | A는 낮은 소리에, B는 높은 소리에 맞는다 |
| 스트레치 양 | `1 Stretch Factor`, `2 Stretch Factor`, `3 Stretch Factor`, `4 Stretch Factor`, `5 Stretch Factor`, `6 Stretch Factor`, `7 Stretch Factor`, `8 Stretch Factor` | -1~1 (-100~100 %, 처음 0 %) | 음수면 샘플이 짧아지고 양수면 길어진다. 장치 화면의 이름은 Stretch다 |
| 벨로시티로 스트레치 바꾸기 | `1 Stretch <- Vel`, `2 Stretch <- Vel`, `3 Stretch <- Vel`, `4 Stretch <- Vel`, `5 Stretch <- Vel`, `6 Stretch <- Vel`, `7 Stretch <- Vel`, `8 Stretch <- Vel` | -1~1 (-100~100 %, 처음 0 %) | 노트의 벨로시티가 스트레치를 움직이는 정도. 음수면 방향이 반대일 것이다 [미검증] |
| 새추레이터 | `1 Saturator Drive`, `2 Saturator Drive`, `3 Saturator Drive`, `4 Saturator Drive`, `5 Saturator Drive`, `6 Saturator Drive`, `7 Saturator Drive`, `8 Saturator Drive` | 0~36 (처음 0) | 신호를 키워서 찌그러뜨린다. 음량이 크게 커지므로 그 슬롯의 음량을 함께 내린다. 낮은 소리에 세게 걸면 아날로그 신스 드럼 같은 소리가 난다. 장치 화면의 이름은 Drive다 |
| 새추레이터 켜기 | 없음 | - | 장치 화면의 스위치다. 꺼져 있으면 Drive를 올려도 소리가 그대로일 것이다 [미검증] |
| 필터 켜기 | 없음 | - | 파라미터 목록에 필터 스위치가 없다. 매뉴얼에서도 찾지 못했다. 필터를 바꿔도 소리가 그대로면 장치 화면에 스위치가 있는지 사용자에게 묻는다 [미검증] |
| 필터 종류 | `1 Filter Type`, `2 Filter Type`, `3 Filter Type`, `4 Filter Type`, `5 Filter Type`, `6 Filter Type`, `7 Filter Type`, `8 Filter Type` | LP 1, LP 2, BP 1, BP 2, HP 1, HP 2, Notch (처음 LP 1) | 저역 통과, 대역 통과, 고역 통과가 둘씩이고 Notch가 하나다. 1과 2의 차이는 매뉴얼에 없다. 2가 더 가파를 것으로 본다 [미검증] |
| 필터 주파수 | `1 Filter Freq`, `2 Filter Freq`, `3 Filter Freq`, `4 Filter Freq`, `5 Filter Freq`, `6 Filter Freq`, `7 Filter Freq`, `8 Filter Freq` | 0~1 (30 Hz~18.5 kHz, 처음 18.5 kHz, raw 0.25가 149 Hz, 0.5가 745 Hz, 0.75가 3.71 kHz) | 필터가 걸리는 주파수 |
| 필터 레조넌스 | `1 Filter Res`, `2 Filter Res`, `3 Filter Res`, `4 Filter Res`, `5 Filter Res`, `6 Filter Res`, `7 Filter Res`, `8 Filter Res` | 0~1 (표시 0.30~10.0, 처음 0.70, raw 0.5가 1.73) | 필터 주파수 근처를 키운다 |
| 벨로시티로 필터 바꾸기 | `1 Filter <- Vel`, `2 Filter <- Vel`, `3 Filter <- Vel`, `4 Filter <- Vel`, `5 Filter <- Vel`, `6 Filter <- Vel`, `7 Filter <- Vel`, `8 Filter <- Vel` | 0~1 (0~100 %, 처음 0 %) | 노트의 벨로시티가 필터 주파수를 움직이는 정도 |
| 무작위로 필터 바꾸기 | `1 Filter <- Random`, `2 Filter <- Random`, `3 Filter <- Random`, `4 Filter <- Random`, `5 Filter <- Random`, `6 Filter <- Random`, `7 Filter <- Random`, `8 Filter <- Random` | 0~1 (0~100 %, 처음 0 %) | 칠 때마다 필터 주파수가 달라지는 정도 |
| 엔벨로프 방식 | `1 Envelope Type`, `2 Envelope Type`, `3 Envelope Type`, `4 Envelope Type`, `5 Envelope Type`, `6 Envelope Type`, `7 Envelope Type`, `8 Envelope Type` | Trigger, Gate (처음 Trigger) | Trigger는 노트를 떼는 때와 상관없이 잦아든다. Gate는 노트를 뗄 때까지 기다렸다가 잦아든다 |
| 디케이 | `1 Envelope Decay`, `2 Envelope Decay`, `3 Envelope Decay`, `4 Envelope Decay`, `5 Envelope Decay`, `6 Envelope Decay`, `7 Envelope Decay`, `8 Envelope Decay` | 0~1 (5 ms~10 s, 처음 2 s, raw 0.25가 33.4 ms, 0.5가 224 ms, 0.75가 1.5 s) | 소리가 사라지는 시간. 장치 화면의 이름은 Decay다 |
| 팬 | `1 Pan`, `2 Pan`, `3 Pan`, `4 Pan`, `5 Pan`, `6 Pan`, `7 Pan`, `8 Pan` | -1~1 (50L~50R, 처음 C) | 그 슬롯의 좌우 위치 |
| 벨로시티로 팬 바꾸기 | `1 Pan <- Vel`, `2 Pan <- Vel`, `3 Pan <- Vel`, `4 Pan <- Vel`, `5 Pan <- Vel`, `6 Pan <- Vel`, `7 Pan <- Vel`, `8 Pan <- Vel` | 0~1 (0~100 %, 처음 0 %) | 노트의 벨로시티가 팬을 움직이는 정도 |
| 무작위로 팬 바꾸기 | `1 Pan <- Random`, `2 Pan <- Random`, `3 Pan <- Random`, `4 Pan <- Random`, `5 Pan <- Random`, `6 Pan <- Random`, `7 Pan <- Random`, `8 Pan <- Random` | 0~1 (0~100 %, 처음 0 %) | 칠 때마다 좌우 위치가 달라지는 정도 |
| 음량 | `1 Volume`, `2 Volume`, `3 Volume`, `4 Volume`, `5 Volume`, `6 Volume`, `7 Volume`, `8 Volume` | -36~36 dB (처음 0 dB) | 그 슬롯의 음량 |
| 벨로시티로 음량 바꾸기 | `1 Volume <- Vel`, `2 Volume <- Vel`, `3 Volume <- Vel`, `4 Volume <- Vel`, `5 Volume <- Vel`, `6 Volume <- Vel`, `7 Volume <- Vel`, `8 Volume <- Vel` | 0~1 (0~100 %, 처음 70 %) | 세게 칠수록 커지는 정도. 0 %면 모든 노트가 같은 크기다 |
| 슬롯 8과 7 묶기 | 없음 | - | 장치 화면의 Link 버튼이다. 켜면 슬롯 7과 8이 서로를 끊는다. 닫힌 햇이 열린 햇을 끊을 때 쓴다 |
| 슬롯 뮤트, 솔로, 미리 듣기 | 없음 | - | 장치 화면에서 슬롯에 마우스를 올리면 나오는 버튼이다. 도구로 한 슬롯을 줄이려면 그 슬롯의 음량을 내린다 |
| 슬롯마다 다른 트랙으로 내보내기 | 없음 | - | 사용자가 오디오 트랙의 입력에서 이 트랙과 슬롯을 고른다. `set_track_routing`으로 되는지는 확인하지 못했다 [미검증] |

## 헷갈리는 이름
- 슬롯 번호는 노트 번호가 아니다. `3 Volume`은 왼쪽에서 셋째 슬롯이다. 어느 슬롯에 어떤 소리가 있는지는 도구로 알 수 없다. 사용자에게 묻는다.
- "킥만"처럼 한 소리를 말하면 그 슬롯의 파라미터를 쓴다. `Global`로 시작하는 셋은 모든 슬롯에 걸린다.
- "짧게 끊어줘"는 그 슬롯의 `1 Envelope Decay`다. `1 Stretch Factor`를 내려도 짧아지지만 소리의 결이 달라진다. 킷 전체는 `Global Time`이다.
- 어택이 없다. 첫 타격을 무디게 하려면 `1 Start`를 올린다. 천천히 올라오는 소리는 만들 수 없다.
- 이름에 `<-`가 있으면 왼쪽이 움직이는 대상이고 오른쪽이 움직이는 것이다. `1 Filter <- Vel`은 벨로시티가 필터를 움직이는 양이고 필터 주파수가 아니다. 주파수는 `1 Filter Freq`다.
- 벨로시티로 움직이는 것은 음정, 스트레치, 필터, 팬, 음량이다. 무작위로 움직이는 것은 음정, 필터, 팬이다. 음량에는 무작위가 없다.
- `1 Volume`과 `1 Saturator Drive`는 다르다. Drive도 소리를 키우지만 찌그러뜨린다.
- 슬롯의 파라미터를 바꾸면 그다음에 시작하는 노트부터 들린다. 울리고 있는 노트는 그대로다.
- `Drum Rack`과 다른 장치다. 패드와 체인이 없고 `pads`도 나오지 않는다. 슬롯마다 이펙트를 걸 수 없다.

## 레시피
슬롯에 샘플이 들어 있어야 들린다. 슬롯 번호는 예시다. 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증]. 새추레이터 스위치는 도구로 켤 수 없다. `Saturator Drive`를 쓰는 레시피는 사용자가 그 슬롯의 스위치를 켠 뒤에 들린다.

찌그러진 신스 킥. 슬롯 1의 낮은 소리를 세게 밀고 음량을 내린다.

```json
{"1 Saturator Drive": 18, "1 Volume": -9, "1 Transpose": -3, "1 Envelope Decay": {"text": "400 ms"}, "1 Filter Type": {"item": "LP 2"}, "1 Filter Freq": {"text": "4 kHz"}}
```

사람이 친 듯한 햇. 슬롯 7의 음정, 필터, 팬을 칠 때마다 조금씩 다르게 한다.

```json
{"7 Transpose <- Random": {"text": "3 %"}, "7 Filter Freq": {"text": "9 kHz"}, "7 Filter <- Random": {"text": "15 %"}, "7 Pan <- Random": {"text": "15 %"}, "7 Volume <- Vel": {"text": "85 %"}}
```

노트 길이를 따르는 열린 햇. 슬롯 8을 Gate로 두면 노트를 뗄 때 잦아든다.

```json
{"8 Envelope Type": {"item": "Gate"}, "8 Envelope Decay": {"text": "120 ms"}, "8 Stretch Mode": {"item": "Stretch Mode B"}}
```

킷 전체를 짧고 낮게. 여덟 슬롯을 한꺼번에 바꾼다.

```json
{"Global Time": {"text": "-40 %"}, "Global Transpose": -2, "Global Volume": -3}
```

## 한계
- 샘플을 넣는 도구가 없다. `simpler_set_sample`은 Simpler에만 된다. 빈 Impulse를 싣지 말고 `browser_search "Impulse" roots=["instruments"]`에 나온 프리셋(`Impulse 808.adv` 등)을 싣거나, 사용자에게 샘플을 넣어 달라고 한다.
- `.adg` 프리셋은 랙으로 실릴 것이다. 그러면 Impulse는 체인 안에 있다. 결과의 `chain_guides`에서 경로를 본다 [미검증].
- `compose_drums`의 이름(kick 36, snare 38, hh 42)은 이 악기의 노트와 맞지 않는다. 이름 대신 MIDI 번호를 쓴다. 번호는 위의 `## 신호 흐름`에 있다. 쓰기 전에 사용자에게 소리를 확인받는다 [미검증].
- 새추레이터 스위치, 슬롯 8의 Link, 슬롯의 뮤트와 솔로는 장치 화면에서만 바꾼다.
- 슬롯이 여덟 개뿐이다. 더 많은 소리나 슬롯마다의 이펙트가 필요하면 `Drum Rack`을 쓴다.
