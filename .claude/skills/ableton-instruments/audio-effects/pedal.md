# Pedal

## 식별
- 키: `Pedal`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.28 Pedal, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 기타용 왜곡 페달의 소리를 낸다. 기타, 베이스, 신스, 드럼에 쓴다. 저역을 채우는 스위치가 있어서 킥과 베이스에도 맞는다.
- 놓는 자리: 트랙에 직접 넣는다. 앞에 `Compressor`를 두면 왜곡이 고르게 걸린다. 앞에 둔 EQ나 필터로 한 대역을 세게 올리면 그 대역이 거칠게 튀어나온다.
- 레벨: `Drive`를 올리면 커진다. `Output`으로 맞춘다.
- Dry/Wet: `Dry/Wet`. 보통 100 %로 두고, 드럼 묶음에는 낮춰서 섞는다.

## 신호 흐름
들어온 소리를 `Drive`만큼 키워 `Type`에서 고른 회로로 찌그러뜨린다. 그 뒤에 3밴드 EQ(`Bass`, `Mid`, `Treble`)와 `Sub`가 음색을 다듬는다. EQ는 많이 올릴수록 그 자리가 더 뾰족하게 울린다. 끝으로 `Output`이 크기를 맞추고 `Dry/Wet`이 원음과 섞는다. 처음 실으면 `Drive`가 0 %지만 왜곡이 아예 없지는 않다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 페달 종류 | `Type` | Overdrive, Distortion, Fuzz (처음 Overdrive) | Overdrive는 따뜻하고 부드럽다. Distortion은 단단하고 공격적이다. Fuzz는 고장 난 앰프처럼 불안정하다 |
| 왜곡의 양 | `Drive` | 0~1 (0~100 %, 처음 0 %) | 찌그러뜨리는 정도. 0 %라도 왜곡이 조금 있다. 0 %에서 시작해 천천히 올린다. 장치 화면의 이름은 Gain이다 |
| 출력 음량 | `Output` | -20~20 dB (처음 0 dB) | 나가는 크기를 맞춘다 |
| 저역 | `Bass` | -1~1 (-100~100 %, 처음 0 %) | 100 Hz 근처를 올리거나 내린다. 킥과 베이스의 타격을 키우거나 기타의 저역을 덜어 낸다 |
| 중역 | `Mid` | -1~1 (-100~100 %, 처음 0 %) | `Mid Freq`가 고른 자리를 올리거나 내린다 |
| 중역의 자리 | `Mid Freq` | Low, Mid, High (처음 Mid) | Low는 500 Hz이고 폭이 좁다. Mid는 1 kHz다. High는 2 kHz이고 폭이 넓다 |
| 고역 | `Treble` | -1~1 (-100~100 %, 처음 0 %) | 3.3 kHz 위를 올리거나 내린다. 거친 느낌을 줄이거나 밝게 한다 |
| 저역 채우기 | `Sub` | Off/On (처음 Off) | 켜면 250 Hz 아래가 커진다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 찌그러진 소리만, 0 %는 원음만 나간다 |
| Hi-Quality 모드 | 없음 | - | 높은 소리에서 생기는 디지털 잡음을 줄이고 CPU를 조금 더 쓴다. 사용자가 장치 제목 줄의 메뉴에서 켠다 |

## 헷갈리는 이름
- "게인"은 `Drive`다. 음량을 뜻하면 `Output`이다.
- 저역 파라미터가 둘이다. `Bass`는 100 Hz 근처의 산이고, `Sub`는 250 Hz 아래를 통째로 올리는 스위치다. 둘을 다 올리면 저역이 넘치기 쉽다. `Sub`를 켜고 `Bass`를 내리거나, `Sub`를 끄고 `Bass`를 올린다.
- `Mid`는 양이고 `Mid Freq`는 자리다. `Mid`가 0 %면 `Mid Freq`를 바꿔도 거의 달라지지 않는다 [미검증].
- EQ의 단위는 dB가 아니라 %다. raw는 -1~1이라서 `{"norm": 0.5}`가 0 %다. `{"text": "30 %"}`처럼 쓴다.
- "왜곡을 꺼줘"는 `Drive` 0 %로 안 된다. `Dry/Wet`을 0 %로 하거나 장치를 끈다. 들어오는 소리가 커서 왜곡이 남으면 앞에 `Utility`를 두고 줄인다.

## 레시피
단단한 킥
저역을 채우고 타격을 앞으로 꺼낸다.

```json
{"Type": {"item": "Distortion"}, "Drive": {"norm": 0.3}, "Sub": {"item": "On"}, "Mid Freq": {"item": "High"}, "Mid": {"text": "30 %"}, "Treble": {"text": "-20 %"}, "Output": {"db": -6}}
```

서브 베이스 데우기
낮은 사인 베이스에 배음을 조금 더해 작은 스피커에서도 들리게 한다.

```json
{"Type": {"item": "Overdrive"}, "Drive": {"norm": 0.2}, "Sub": {"item": "On"}, "Bass": {"text": "15 %"}, "Mid Freq": {"item": "Low"}, "Mid": {"text": "15 %"}, "Output": {"db": -4}}
```

드럼 묶음에 거친 고역 섞기
저역과 중역을 빼고 찌그러진 고역만 얇게 섞는다.

```json
{"Type": {"item": "Fuzz"}, "Drive": {"norm": 0.5}, "Sub": {"item": "Off"}, "Bass": {"text": "-100 %"}, "Mid": {"text": "-80 %"}, "Treble": {"text": "80 %"}, "Output": {"db": -14}, "Dry/Wet": {"norm": 0.2}}
```

## 한계
- 왜곡의 양은 들어오는 크기에 따라 다르다. 레시피의 값은 시작점이다.
- EQ의 주파수는 `Mid Freq`의 세 자리 말고는 바꿀 수 없다. 더 다듬으려면 뒤에 `EQ Eight`를 넣는다.
- Hi-Quality 모드는 사용자가 켠다.
