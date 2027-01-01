# Auto Pan-Tremolo

## 식별
- 키: `AutoPan2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 20개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.3 Auto Pan-Tremolo, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: LFO로 소리를 좌우로 움직이거나(Panning) 음량을 흔든다(Tremolo). 박자에 맞춘 게이트나 펌핑도 만든다.
- 놓는 자리: 움직일 트랙에 직접 넣는다. 리버브 앞에 두면 마른 소리만 움직이고, 뒤에 두면 잔향까지 함께 움직인다.
- 레벨: 음량을 주기적으로 줄이므로 평균 음량이 작아질 수 있다. 출력 파라미터가 없으니 트랙 볼륨으로 맞춘다.
- Dry/Wet: 없음

## 신호 흐름
LFO가 들어온 소리의 음량을 움직인다. Panning에서는 좌우 채널을 번갈아 키우고 줄여 소리가 좌우로 오간다. Tremolo에서는 음량이 커졌다 작아진다. 파형은 `LFO Wave`, 빠르기는 `LFO Mode`가 고른 단위의 파라미터, 깊이는 `LFO Amount`가 정한다. 입력의 첫 타격은 `LFO Attack`으로 비켜 갈 수 있고, 입력의 크기는 `Dyn LFO Mod`로 LFO의 빠르기를 바꾼다. 처음 실으면 Panning, 사인파, 1 Hz, 50 %다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 모드 | `Mode` | Panning, Tremolo (처음 Panning) | 좌우로 움직일지 음량을 흔들지 |
| 깊이 | `LFO Amount` | 0~1 (0~100 %, 처음 50 %) | LFO의 세기. 두 모드가 값 하나를 같이 쓴다. 장치 화면의 이름은 Amount다 |
| 파형 | `LFO Wave` | Sine, Triangle, Shark Tooth, Saw Up, Saw Down, Square, Random, Wander, S & H (처음 Sine) | 움직이는 모양. Square는 뚝뚝 끊기고 뒤의 셋은 불규칙하다 |
| 파형 뒤집기 | `LFO Invert` | Off/On (처음 Off) | LFO의 위아래를 뒤집는다. Saw Up이 Saw Down이 된다. 경사진 파형에서 Off는 게이트, On은 덕킹처럼 들린다 |
| 속도 단위 | `LFO Mode` | Rate, Time, Synced, Triplet, Dotted, 16th (처음 Rate) | Rate는 Hz, Time은 시간, Synced는 박자, Triplet은 셋잇단, Dotted는 점음표, 16th는 16분음표의 개수다 |
| 속도(Hz) | `LFO Freq` | 0~1 (0.10~60 Hz, 처음 1 Hz, raw 0.5가 2.45 Hz) | `LFO Mode`가 Rate일 때 쓴다 |
| 속도(시간) | `LFO Time` | 0~1 (100 ms~200 s, 처음 1 s, raw 0.5가 20 s) | `LFO Mode`가 Time일 때 쓴다. 한 번 도는 데 걸리는 시간이라 크면 느리다 |
| 속도(박자) | `LFO Synced` | 0~21 (8~1/64, 처음 1, raw 4가 2, 12가 1/4) | `LFO Mode`가 Synced일 때 쓴다. 1이 한 마디, 1/4이 4분음표다. Triplet과 Dotted에서도 이 값을 읽는 것으로 본다 [미검증] |
| 속도(16분음표) | `LFO 16th` | 1~64 (1/16~64/16, 처음 16/16) | `LFO Mode`가 16th일 때 쓴다. raw 값이 16분음표의 개수다 |
| 좌우 관계 고르기 | `LFO Stereo Mode` | Phase, Spin (처음 Phase) | Phase는 좌우 LFO의 시점을, Spin은 좌우 LFO의 빠르기를 어긋나게 한다. Random, Wander, S & H에서는 Phase만 쓸 수 있다 |
| 좌우 시점 차이 | `LFO Phase` | 0~1 (0~360°, 처음 180°) | `LFO Stereo Mode`가 Phase일 때 쓴다. 180°면 한쪽이 가장 클 때 다른 쪽이 가장 작다. 0°면 좌우가 함께 움직여 좌우 이동이 없어진다 [미검증] |
| 좌우 빠르기 차이 | `LFO Spin` | 0~1 (0~50 %, 처음 0 %) | `LFO Stereo Mode`가 Spin일 때 쓴다. 좌우가 조금씩 다른 빠르기로 돈다 |
| 시작 위치 | `LFO Offset` | 0~1 (0~360°, 처음 0°) | 박자에 대한 LFO의 시작점을 옮긴다. `LFO Mode`가 박자 단위(Synced, Triplet, Dotted, 16th)일 때만 쓴다. 장치 화면의 이름은 Phase Offset이다. Random, Wander, S & H에서는 좌우 폭을 정한다 |
| 파형 모양(Panning) | `LFO Morph` | 0~1 (0~100 %, 처음 0 %) | 올리면 파형이 위아래 끝으로 밀려 좌우로 넘어가는 순간이 급해진다. 장치 화면의 이름은 Shape다. Panning에서 쓰는 값으로 본다 [미검증] |
| 파형 모양(Tremolo) | `Tremolo Morph` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 양수면 꼭대기가 둥글게 넓어지고 음수면 뾰족해진다. 장치 화면의 이름은 Shape다. Tremolo에서 쓰는 값으로 본다 [미검증] |
| 첫 타격 지키기 | `LFO Attack` | 0~1 (0 ms~5 s, 처음 0 ms, raw 0.25가 49.4 ms, 0.5가 497 ms) | 타격을 감지한 뒤 LFO가 제 깊이에 이르는 시간. 길면 첫 타격은 그대로 두고 뒤의 소리만 흔든다. 장치 화면의 이름은 Attack Time이다 |
| 입력 크기로 속도 바꾸기 | `Dyn LFO Mod` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 양수면 큰 소리에서 LFO가 빨라지고 음수면 느려진다. 장치 화면의 이름은 Dynamic Frequency Modulation이다 |
| 고역·저역 번갈아 흔들기 | `Harmonic` | Off/On (처음 Off) | Tremolo에서만 쓴다. 600 Hz를 경계로 높은 소리와 낮은 소리를 번갈아 흔든다 |
| 옛 앰프 느낌 | `Vintage` | Off/On (처음 Off) | Tremolo에서만 쓴다. 음량이 곧지 않은 곡선으로 움직여 따뜻하고 거칠어진다 |

## 헷갈리는 이름
- 이 장치의 예전 이름은 Auto Pan이다. "오토팬"은 `Mode`를 Panning으로, "트레몰로"는 Tremolo로 둔다.
- 원음과 섞는 파라미터가 없다. 효과를 줄이려면 `LFO Amount`를 내린다.
- 속도 파라미터가 넷이다. `LFO Mode`가 고른 하나만 듣는다. `LFO Synced`를 쓰기 전에 `LFO Mode`를 Synced로 바꾼다.
- `LFO Mode`의 Rate는 Hz다. 박자 단위 이름은 Synced다. 16분음표 항목의 이름은 16th이고, Auto Filter에서는 같은 항목이 Sixteenth다.
- 모양이 둘이다. `LFO Morph`는 0~100 %, `Tremolo Morph`는 -100~100 %다. 지금의 `Mode`에 맞는 쪽을 쓴다. `Tremolo Morph`의 `{"norm": 0}`은 0 %가 아니라 -100 %다.
- `LFO Attack`은 음량 엔벨로프의 어택이 아니다. 타격 뒤에 흔들림이 시작되기까지의 시간이다.
- "더 빠르게"는 `LFO Freq`를 올리거나 `LFO Synced`를 더 작은 박자로 바꾸는 것이다. `LFO Time`은 내려야 빨라진다.
- `LFO Phase`와 `LFO Offset`은 다르다. 앞은 좌우의 차이, 뒤는 박자에 대한 시작점이다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증].

천천히 좌우로 움직이기
한 마디에 한 번 좌우를 오간다.

```json
{"Mode": {"item": "Panning"}, "LFO Wave": {"item": "Sine"}, "LFO Mode": {"item": "Synced"}, "LFO Synced": {"text": "1"}, "LFO Stereo Mode": {"item": "Phase"}, "LFO Phase": {"text": "180°"}, "LFO Amount": {"text": "60 %"}}
```

일렉트릭 피아노 트레몰로
Hz로 부드럽게 흔들고 고역과 저역을 번갈아 움직인다.

```json
{"Mode": {"item": "Tremolo"}, "LFO Wave": {"item": "Sine"}, "LFO Mode": {"item": "Rate"}, "LFO Freq": {"text": "5 Hz"}, "LFO Amount": {"text": "45 %"}, "Harmonic": {"item": "On"}, "Vintage": {"item": "On"}}
```

16분음표 게이트
패드를 잘게 끊는다. 좌우가 함께 끊기도록 `LFO Phase`를 0°로 둔다.

```json
{"Mode": {"item": "Tremolo"}, "LFO Wave": {"item": "Square"}, "LFO Mode": {"item": "Synced"}, "LFO Synced": {"text": "1/16"}, "LFO Phase": {"text": "0°"}, "LFO Amount": {"text": "100 %"}}
```

사이드체인 없는 펌핑
4분음표마다 음량이 내려갔다 올라온다. 방향이 반대로 들리면 `LFO Invert`를 Off로 바꾼다.

```json
{"Mode": {"item": "Tremolo"}, "LFO Wave": {"item": "Saw Down"}, "LFO Invert": {"item": "On"}, "LFO Mode": {"item": "Synced"}, "LFO Synced": {"text": "1/4"}, "LFO Phase": {"text": "0°"}, "LFO Amount": {"text": "70 %"}}
```

## 한계
- 사이드체인 입력이 없다. 다른 트랙의 소리에 맞춰 낮추려면 Compressor를 쓴다.
- 매뉴얼은 Tremolo에서 `LFO Phase`가 어떻게 듣는지 적지 않는다. 좌우가 따로 흔들리면 0°로 둔다 [미검증].
- 소리가 지금 어느 위치에 있는지는 읽을 수 없다. 장치 화면의 디스플레이로 본다.
- 정해진 곡선대로 팬을 움직이려면 이 장치 대신 `set_automation`으로 트랙의 팬을 움직인다.
