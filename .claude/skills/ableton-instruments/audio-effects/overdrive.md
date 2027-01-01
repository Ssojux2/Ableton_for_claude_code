# Overdrive

## 식별
- 키: `Overdrive`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 7개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.27 Overdrive, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 기타 페달처럼 한 대역을 골라 세게 찌그러뜨린다. 베이스, 신스, 드럼을 앞으로 나오게 할 때 쓴다.
- 놓는 자리: 트랙에 직접 넣는다. 리턴에 두고 센드로 섞어도 된다.
- 레벨: 출력 음량 파라미터가 없다. `Preserve Dynamics`가 낮으면 음량이 저절로 보정된다. 더 맞추려면 뒤에 `Utility`를 넣는다.
- Dry/Wet: `Dry/Wet`. 처음 50 %다. 리턴 트랙에서는 100 %로 둔다.

## 신호 흐름
들어온 소리는 먼저 밴드패스 필터를 지난다. `Filter Freq`가 중심을, `Filter Width`가 폭을 정한다. 걸러진 소리를 `Drive`만큼 찌그러뜨린다. 그 뒤에 `Tone`이 높은 쪽의 양을 다듬는다. 안에 있는 컴프레서가 왜곡이 늘 때 소리를 누르고 음량을 채운다. 그 정도를 `Preserve Dynamics`가 정한다. 마지막에 `Dry/Wet`에서 원음과 섞인다. 처음 실으면 `Drive` 50 %, `Dry/Wet` 50 %라서 바로 찌그러진 소리가 난다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 찌그러뜨릴 대역의 중심 | `Filter Freq` | 0~1 (50 Hz~20 kHz, 처음 1.25 kHz, raw 0.25가 224 Hz, 0.5가 1 kHz, 0.75가 4.47 kHz) | 왜곡 앞에 있는 밴드패스 필터의 중심 주파수. 디스플레이의 가로축이다 |
| 찌그러뜨릴 대역의 폭 | `Filter Width` | 0.5~9 (처음 6.5) | 밴드패스 필터의 폭. 낮으면 좁은 대역만, 높으면 넓은 대역이 왜곡으로 가는 것으로 본다. 방향은 이름으로 짐작했다 [미검증]. 디스플레이의 세로축이다 |
| 왜곡의 양 | `Drive` | 0~100 % (처음 50 %) | 찌그러뜨리는 정도. 0 %라도 왜곡이 조금 있다 |
| 왜곡 뒤의 밝기 | `Tone` | 0~100 % (처음 50 %) | 왜곡 뒤에 거는 EQ. 올리면 높은 쪽이 늘어난다 |
| 강약 살리기 | `Preserve Dynamics` | 0~1 (0~100 %, 처음 50 %) | 낮으면 왜곡이 늘수록 안의 컴프레서가 더 누르고 음량을 채운다. 높으면 덜 눌러서 강약이 남는다. 장치 화면의 이름은 Dynamics다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~100 % (처음 50 %) | 100 %는 찌그러진 소리만, 0 %는 원음만 나간다 |

## 헷갈리는 이름
- raw 범위가 섞여 있다. `Drive`, `Tone`, `Dry/Wet`은 raw가 0~100이다. 숫자 0.5는 0.5 %가 된다. `Preserve Dynamics`는 raw가 0~1이다. `{"norm": 0.5}`로 쓰면 모두 50 %다.
- `Filter Freq`는 나가는 소리의 컷오프가 아니다. 왜곡으로 보낼 대역을 고른다. "어둡게"는 `Tone`을 낮춘다.
- "왜곡을 꺼줘"는 `Drive` 0 %로 안 된다. `Dry/Wet`을 0 %로 하거나 `set_device`의 `on`으로 장치를 끈다.
- 저역이 사라지면 원음이 적게 섞인 것이다. `Dry/Wet`을 낮추거나 `Filter Freq`를 낮추고 `Filter Width`를 넓힌다.
- Pedal의 종류에도 Overdrive가 있다. 이 장치와 다르다.

## 레시피
베이스 앞으로 꺼내기
중역만 찌그러뜨리고 저역은 원음으로 지킨다.

```json
{"Filter Freq": {"text": "900 Hz"}, "Filter Width": 4, "Drive": {"text": "40 %"}, "Tone": {"text": "45 %"}, "Preserve Dynamics": {"norm": 0.5}, "Dry/Wet": {"text": "35 %"}}
```

신스 리드를 세게
넓은 대역을 많이 찌그러뜨리고 고르게 누른다.

```json
{"Filter Freq": {"text": "1.5 kHz"}, "Filter Width": 8, "Drive": {"text": "75 %"}, "Tone": {"text": "60 %"}, "Preserve Dynamics": {"norm": 0.2}, "Dry/Wet": {"text": "80 %"}}
```

드럼 리턴
센드로 보내 쓰는 병렬 왜곡이다. 강약을 남긴다.

```json
{"Filter Freq": {"text": "2 kHz"}, "Filter Width": 6, "Drive": {"text": "55 %"}, "Tone": {"text": "50 %"}, "Preserve Dynamics": {"norm": 0.7}, "Dry/Wet": {"text": "100 %"}}
```

## 한계
- 왜곡의 종류를 고를 수 없다. 종류가 필요하면 `Pedal`, `Saturator`, `Roar`를 쓴다.
- 출력 음량 파라미터가 없다. 바꾼 뒤 `get_meters`로 재고 뒤의 `Utility`로 맞춘다.
