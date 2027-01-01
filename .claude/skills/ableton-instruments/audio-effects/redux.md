# Redux

## 식별
- 키: `Redux2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.30 Redux(30.30.1 Downsampling, 30.30.2 Bit Reduction), https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 샘플레이트와 비트 수를 일부러 낮춰 옛날 디지털 기기처럼 거칠게 만든다. 로파이 드럼, 8비트 느낌의 신스에 쓴다.
- 놓는 자리: 트랙에 직접 넣는다. 리턴에 두고 센드로 섞어도 된다.
- 레벨: 출력 음량 파라미터가 없다. `DC Shift`를 켜면 커진다. 달라지면 뒤에 `Utility`를 넣어 맞춘다.
- Dry/Wet: `Dry/Wet`. 리턴 트랙에서는 100 %로 둔다.

## 신호 흐름
먼저 샘플레이트를 낮추고 다음에 비트 수를 줄인다. 샘플레이트 쪽은 앞 필터(`Pre-Filter On`), 낮추는 단(`Sample Rate`, `Jitter`), 뒤 필터(`Post-Filter On`, `Post-Filter`)의 순서다. 비트 쪽은 `DC Shift`로 신호를 한쪽으로 밀고 `Bit Depth`의 단계 수로 끊는다. 단계를 나누는 모양은 `Quantizer Shape`가 정한다. 마지막에 `Dry/Wet`에서 원음과 섞인다. 처음 실으면 40 kHz에 16비트라서 변화가 거의 없다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 샘플레이트 | `Sample Rate` | 0~1 (20 Hz~40 kHz, 처음 40 kHz, raw 0.25가 414 Hz, 0.5가 3.99 kHz, 0.75가 15.3 kHz) | 소리를 1초에 몇 번 끊어 적을지. 낮출수록 원래 없던 쇳소리 같은 음이 늘어난다. 장치 화면의 이름은 Rate다 |
| 끊는 간격 흔들기 | `Jitter` | 0~1 (0~100 %, 처음 0 %, raw 0.25가 6.2 %, 0.5가 25 %) | 끊는 간격을 불규칙하게 한다. 높이면 잡음이 늘고 좌우로 넓어진다 |
| 앞 필터 | `Pre-Filter On` | Off/On (처음 Off) | 켜면 샘플레이트를 낮추기 전에 높은 소리를 깎아서 쇳소리가 준다. `Jitter`를 쓰는 중이면 좌우 폭도 좁아진다 |
| 뒤 필터 켜기 | `Post-Filter On` | Off/On (처음 Off) | 켜면 샘플레이트를 낮춘 뒤에 로패스 필터를 걸어 쇳소리를 줄인다 |
| 뒤 필터의 자리 | `Post-Filter` | 0~1 (표시 -4~4, 처음 0) | 뒤 필터의 컷오프. 단위는 옥타브이고 기준은 `Sample Rate`의 절반이다. 음수면 어둡고 양수면 쇳소리가 더 남는 것으로 본다 [미검증]. 장치 화면의 이름은 Octave다 |
| 비트 수 | `Bit Depth` | 1~16 (처음 16) | 소리의 크기를 몇 단계로 적을지. 줄이면 잡음과 왜곡이 늘고 강약의 폭이 준다. 1~2면 사각파처럼 뭉개진다. 장치 화면의 이름은 Bits다 |
| 단계의 모양 | `Quantizer Shape` | 0~1 (0~100 %, 처음 0 %) | 높이면 작은 소리에 단계를 더 많이 쓴다. 비트 수를 줄여도 작은 소리가 살아남는다. 장치 화면의 이름은 Shape다 |
| 한쪽으로 밀기 | `DC Shift` | Off/On (처음 Off) | 켜면 비트를 줄이기 전에 신호를 한쪽으로 민다. 왜곡의 성격이 바뀌고 더 크고 거칠어진다. `Bit Depth`가 낮을 때 크게 들린다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 처리한 소리만, 0 %는 원음만 나간다 |

## 헷갈리는 이름
- `Sample Rate`는 값이 낮을수록 효과가 세다. `Bit Depth`도 같다. "더 거칠게"는 둘을 내린다.
- 이름이 비슷한 셋이 있다. `Pre-Filter On`은 앞 필터의 스위치, `Post-Filter On`은 뒤 필터의 스위치, `Post-Filter`는 뒤 필터의 주파수다. 앞 필터에는 주파수 파라미터가 없다.
- `Post-Filter On`이 꺼져 있으면 `Post-Filter`를 바꿔도 소리가 그대로다.
- `Post-Filter`는 Hz가 아니다. `Sample Rate`를 바꾸면 실제 컷오프도 따라 움직인다.
- `Jitter`는 표시와 raw가 비례하지 않는다. 15 %면 `{"text": "15 %"}`로 쓴다.

## 레시피
로파이 드럼 약하게
샘플레이트와 비트를 조금 낮추고 필터로 부드럽게 한다.

```json
{"Sample Rate": {"text": "15 kHz"}, "Bit Depth": 12, "Post-Filter On": {"item": "On"}, "Post-Filter": {"text": "0"}, "Dry/Wet": {"norm": 0.7}}
```

8비트 게임기 느낌
두 쪽을 다 세게 낮춘다.

```json
{"Sample Rate": {"text": "8 kHz"}, "Bit Depth": 5, "Quantizer Shape": {"norm": 0.3}, "Jitter": {"norm": 0.0}, "Dry/Wet": {"norm": 1.0}}
```

좌우로 퍼지는 잡음
간격을 흔들어 거칠고 넓게 만든다.

```json
{"Sample Rate": {"text": "6 kHz"}, "Jitter": {"text": "25 %"}, "Pre-Filter On": {"item": "Off"}, "Post-Filter On": {"item": "On"}, "Post-Filter": {"text": "1"}, "Dry/Wet": {"norm": 0.4}}
```

## 한계
- 출력 음량 파라미터가 없다. 바꾼 뒤 `get_meters`로 재고 뒤의 `Utility`로 맞춘다.
- `Bit Depth`는 정수로 표시된다. 소수를 쓰면 표시는 반올림된다. 소리도 정수 단계로 바뀌는지는 확인하지 않았다 [미검증].
