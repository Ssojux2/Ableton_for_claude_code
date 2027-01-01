# Filter Delay

## 식별
- 키: `FilterDelay`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 35개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.19 Filter Delay, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 딜레이 셋을 나란히 돌린다. 저마다 대역과 시간과 자리를 달리해 넓고 복잡한 메아리를 만든다.
- 놓는 자리: 리턴에 두거나 트랙에 직접 넣는다. 리턴에서는 `Dry`를 가장 작게 한다.
- 레벨: 메아리는 `1 Volume`, `2 Volume`, `3 Volume`으로, 원음은 `Dry`로 맞춘다. 처음 값은 1번 4 dB, 2번 -4 dB, 3번 6 dB, `Dry` -5 dB다.
- Dry/Wet: 없음. `Dry`와 세 딜레이의 음량으로 비율을 정한다.

## 신호 흐름
딜레이 1은 왼쪽 입력을, 딜레이 2는 좌우를 합친 입력을, 딜레이 3은 오른쪽 입력을 받는다. 저마다 필터를 지나 딜레이로 들어간다. 나온 소리의 일부는 피드백으로 필터 앞으로 돌아가서, 되풀이될수록 대역이 더 좁아진다. 그 뒤에 팬과 음량을 거쳐 합쳐지고 `Dry`만큼의 원음이 더해진다. 처음 실으면 셋 다 켜져 있고 박자에 맞춰 있다. 시간은 16분음표로 1번이 3개, 2번이 1개, 3번이 5개다. 팬은 왼쪽 끝, 가운데, 오른쪽 끝이다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 딜레이 켜기 | `1 Input On`, `2 Input On`, `3 Input On` | Off/On (처음 On) | 그 딜레이에 소리를 넣을지. 장치 화면의 단추는 L, L+R, R이다. 끌 때 남은 메아리도 바로 끊기는지는 확인하지 못했다 [미검증] |
| 필터 켜기 | `1 Filter On`, `2 Filter On`, `3 Filter On` | Off/On (처음 On) | 켜면 정한 대역만 딜레이로 들어간다 |
| 필터 주파수 | `1 Filter Freq`, `2 Filter Freq`, `3 Filter Freq` | 0~1 (50 Hz~18 kHz, 처음 704 Hz, 449 Hz, 918 Hz, raw 0.5가 949 Hz) | 남길 대역의 자리. 화면에서는 X-Y 판의 가로축이다 |
| 필터 폭 | `1 Filter Width`, `2 Filter Width`, `3 Filter Width` | 0.5~9 (처음 4) | 남길 대역의 폭. 작을수록 얇은 소리만 남는다. 화면에서는 X-Y 판의 세로축이다 |
| 박자에 맞추기 | `1 Delay Mode`, `2 Delay Mode`, `3 Delay Mode` | Off/On (처음 On) | 켜면 16분음표 개수로, 끄면 ms로 시간을 정한다. 장치 화면의 이름은 Sync다 |
| 박자 단위 시간 | `1 Beat Delay`, `2 Beat Delay`, `3 Beat Delay` | 1, 2, 3, 4, 5, 6, 8, 16 (처음 3, 1, 5) | 딜레이 시간을 16분음표 몇 개로 할지. 4가 한 박이다. Sync가 켜져 있을 때 쓴다 |
| 박자에서 밀기 | `1 Beat Swing`, `2 Beat Swing`, `3 Beat Swing` | -0.333~0.333 (-33.3~33.3 %, 처음 0 %) | 박자에 맞춘 시간을 조금 줄이거나 늘려 스윙을 만든다. 장치 화면에는 시간 옆의 퍼센트 칸으로 나온다 |
| ms 단위 시간 | `1 Time Delay`, `2 Time Delay`, `3 Time Delay` | 1~999 ms (처음 10 ms) | Sync가 꺼져 있을 때 쓰는 시간. 켜져 있으면 바꿔도 소리가 그대로다 |
| 되풀이 양 | `1 Feedback`, `2 Feedback`, `3 Feedback` | 0~1 (0~100 %, 처음 21 %, 46 %, 24 %) | 나온 소리를 필터 앞으로 되돌리는 양. 아주 크면 소리가 걷잡을 수 없이 커질 수 있다 |
| 놓이는 자리 | `1 Pan`, `2 Pan`, `3 Pan` | -1~1 (50L~50R, 처음 50L, C, 50R) | 그 딜레이가 나오는 좌우 자리. 입력은 바꾸지 않는다 |
| 딜레이 음량 | `1 Volume`, `2 Volume`, `3 Volume` | 0~1 (-inf dB~6 dB, 처음 4 dB, -4 dB, 6 dB, raw 0.75가 -4 dB) | 메아리의 크기. 필터로 얇아진 소리를 키울 때 쓴다 |
| 원음 음량 | `Dry` | 0~1 (-inf dB~0 dB, 처음 -5 dB, raw 0.5가 -20 dB) | 처리하지 않은 소리의 크기. 리턴에서는 가장 작게 한다 |

## 헷갈리는 이름
- 번호는 대역이 아니라 입력이다. 1은 왼쪽, 2는 좌우 합, 3은 오른쪽이다. 저음용 딜레이처럼 쓰려면 그 번호의 필터를 옮긴다.
- 왼쪽에만 있는 소리는 딜레이 3에 들어가지 않는다. 가운데 있는 소리는 셋에 모두 들어간다.
- `1 Delay Mode`는 Delay의 `L Sync`와 같은 스위치다. On이 박자에 맞춘 상태다.
- `1 Beat Delay`의 raw 값은 순서다. 숫자 4를 쓰면 다섯째 항목인 5가 된다. `{"item": "4"}`로 쓴다.
- `1 Time Delay`는 ms 숫자가 그대로 raw 값이다. `1 Beat Swing`의 raw 값은 퍼센트가 아니라 비율이다. 10 %는 `{"text": "10 %"}`나 0.1로 쓴다.
- "메아리를 줄여줘"는 세 `Volume`을 내리는 것이고, "메아리를 빨리 사라지게"는 세 `Feedback`을 내리는 것이다.

## 레시피
리턴에 두는 세 갈래 메아리
왼쪽은 점8분 간격의 중역, 가운데는 4분 간격의 저역, 오른쪽은 점4분 간격의 고역이다.

```json
{"Dry": {"norm": 0.0}, "1 Beat Delay": {"item": "3"}, "1 Filter Freq": {"text": "900 Hz"}, "1 Feedback": {"text": "30 %"}, "1 Volume": {"db": 0}, "2 Beat Delay": {"item": "4"}, "2 Filter Freq": {"text": "350 Hz"}, "2 Feedback": {"text": "35 %"}, "2 Volume": {"db": -6}, "3 Beat Delay": {"item": "6"}, "3 Filter Freq": {"text": "3 kHz"}, "3 Feedback": {"text": "30 %"}, "3 Volume": {"db": 0}}
```

짧은 시간으로 넓히기
좌우에 다른 짧은 시간을 주고 가운데 딜레이는 끈다. 트랙에 직접 넣는다.

```json
{"Dry": {"db": 0}, "2 Input On": {"item": "Off"}, "1 Delay Mode": {"item": "Off"}, "1 Time Delay": 17, "1 Filter Width": 9, "1 Feedback": {"text": "0 %"}, "1 Volume": {"db": -8}, "3 Delay Mode": {"item": "Off"}, "3 Time Delay": 26, "3 Filter Width": 9, "3 Feedback": {"text": "0 %"}, "3 Volume": {"db": -8}}
```

전화기 같은 메아리 하나
딜레이 2만 쓰고 폭을 좁힌다.

```json
{"1 Input On": {"item": "Off"}, "3 Input On": {"item": "Off"}, "2 Beat Delay": {"item": "4"}, "2 Filter Freq": {"text": "1.6 kHz"}, "2 Filter Width": 1.5, "2 Feedback": {"text": "45 %"}, "2 Volume": {"db": 0}, "Dry": {"db": 0}}
```

## 한계
- 전체 출력 음량과 Dry/Wet이 없다. 비율을 바꾸려면 `Dry`와 세 음량을 함께 쓴다.
- 딜레이 시간을 흔드는 LFO가 없다. 흔들림이 필요하면 Delay나 Echo를 쓴다.
- 딜레이마다 받는 입력은 바꿀 수 없다.
- 피드백은 100 %까지 올라간다. 80 %를 넘길 때는 사용자에게 소리가 커질 수 있다고 알린다.
