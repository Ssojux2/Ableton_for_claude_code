# Cabinet

## 식별
- 키: `Cabinet`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 6개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.6 Cabinet, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 기타 앰프의 스피커 통과 그 앞에 세운 마이크를 흉내 낸다. 앰프 소리를 완성하거나, 신스와 드럼에 스피커를 지난 느낌을 준다.
- 놓는 자리: 보통 `Amp` 바로 뒤에 넣는다. 혼자 써도 된다.
- 레벨: 음량을 맞추는 파라미터가 없다. 달라지면 뒤에 `Utility`를 넣어 맞춘다.
- Dry/Wet: `Dry/Wet`. 보통 100 %로 둔다.

## 신호 흐름
들어온 소리가 고른 스피커 통에서 울린다. 그 소리를 고른 마이크가 고른 자리에서 받는다. 받은 소리는 `Dry/Wet`에서 원음과 섞여 나간다. 왜곡을 더하는 단은 없다. 왜곡은 앞에 둔 `Amp`나 다른 장치가 만든다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 스피커 종류 | `Cabinet Type` | 1x12, 2x12, 4x12, 4x10, 4x10 Bass (처음 1x12) | 앞 숫자는 스피커의 수, 뒤 숫자는 인치로 잰 크기다. 4x12는 12인치 넷이다. 수가 많고 클수록 대체로 큰 소리를 내는 통이다. 장치 화면의 이름은 Speaker다 |
| 마이크 자리 | `Microphone Position` | Near On-Axis, Near Off-Axis, Far (처음 Near On-Axis) | Near On-Axis는 스피커 정면 가까이라 밝고 또렷하다. Near Off-Axis는 가까이에서 옆으로 비켜서 울림이 더 있고 조금 덜 밝다. Far는 멀어서 고르게 들리고 방의 울림이 조금 섞인다. 장치 화면에서는 Microphone 메뉴다 |
| 마이크 종류 | `Microphone Type` | Condenser, Dynamic (처음 Condenser) | Condenser는 원래 소리에 더 가깝고 먼 자리에서 많이 쓴다. Dynamic은 더 거칠고 큰 소리를 가까이에서 받을 때 많이 쓴다 |
| 모노·스테레오 처리 | `Dual Mono` | Off/On (처음 Off) | 장치 화면의 Output 스위치(Mono, Dual)다. 이름으로 보아 Off가 Mono, On이 Dual이다 [미검증]. Dual은 좌우를 따로 처리하고 CPU를 두 배쯤 쓴다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 스피커를 지난 소리만, 0 %는 원음만 나간다 |

## 헷갈리는 이름
- 마이크 파라미터가 둘이다. `Microphone Type`은 마이크의 종류, `Microphone Position`은 놓은 자리다. "마이크 멀리"는 `Microphone Position`의 Far다.
- "더 어둡게"는 `Microphone Position`을 Near Off-Axis로 바꾼다. EQ 파라미터는 없다.
- "더 찌그러지게"는 이 장치로 안 된다. 앞의 `Amp`에서 `Input Gain`을 올린다.
- 4x10과 4x10 Bass는 다른 항목이다. 베이스에는 4x10 Bass를 쓴다.

## 레시피
가까이에서 받은 록 기타
큰 통을 거친 마이크로 가까이에서 받는다.

```json
{"Cabinet Type": {"item": "4x12"}, "Microphone Type": {"item": "Dynamic"}, "Microphone Position": {"item": "Near Off-Axis"}, "Dry/Wet": {"norm": 1.0}}
```

방 울림이 있는 맑은 소리
작은 통을 멀리서 받는다.

```json
{"Cabinet Type": {"item": "2x12"}, "Microphone Type": {"item": "Condenser"}, "Microphone Position": {"item": "Far"}}
```

베이스
베이스용 통을 원음과 섞어 저역을 지킨다.

```json
{"Cabinet Type": {"item": "4x10 Bass"}, "Microphone Type": {"item": "Dynamic"}, "Microphone Position": {"item": "Near On-Axis"}, "Dry/Wet": {"norm": 0.6}}
```

## 한계
- 마이크는 한 번에 하나다. 여러 마이크를 섞으려면 `Audio Effect Rack`의 체인마다 이 장치를 하나씩 넣고 자리나 종류를 다르게 한다. 체인 볼륨으로 비율을 맞춘다.
- 모든 파라미터가 항목이거나 섞는 양이다. 스피커의 밝기나 방의 크기를 숫자로 바꿀 수 없다.
