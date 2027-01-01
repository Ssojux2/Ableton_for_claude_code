# Spectral Time

## 식별
- 키: `Spectral`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 27개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.37 Spectral Time, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. Live에서 소리로 확인한 줄은 없다.

## 쓰임새
- 쓰는 곳: 소리를 주파수마다 나눠 다룬다. 한 순간의 소리를 얼려 길게 늘이거나, 고역과 저역이 서로 다른 때에 돌아오는 딜레이를 만든다.
- 놓는 자리: 패드, 보컬, 효과음 트랙에 직접 넣거나 리턴에 둔다.
- 레벨: 들어가는 크기는 `Send Gain`으로 줄인다. 출력 음량 파라미터는 없다. `Delay Feedback`이 크면 소리가 쌓인다.
- Dry/Wet: `Dry Wet`(빗금이 없다). 처음 값은 50 %다. 리턴에서는 100 %로 둔다.

## 신호 흐름
들어온 소리는 `Send Gain`을 지나 두 단을 거친다. 프리저는 어느 순간의 소리를 붙잡아 이어 준다. 스펙트럴 딜레이는 주파수마다 시간을 달리해 늦게 내보낸다. 프리저가 켜져 있으면 그 소리가 딜레이로 들어간다. 화면의 단추로 두 단의 순서를 뒤집을 수 있다. 딜레이에는 자기만의 `Delay Mix`가 있고, 끝에서 `Dry Wet`으로 원음과 섞인다. 처음 실으면 두 단이 모두 켜져 있지만 `Frozen`이 꺼져 있다. 그래서 250 ms 딜레이만 들린다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 프리저 단 켜기 | `On` | Off/On (처음 On) | 프리저를 쓸지. 꺼져 있으면 `Frozen`을 켜도 얼지 않는다. 장치 화면의 이름은 Freezer On이다 |
| 얼리기 | `Frozen` | Off/On (처음 Off) | Manual에서는 켜는 순간의 소리를 붙잡는다. Retrigger에서도 이것이 켜져 있어야 저절로 언다. 장치 화면의 이름은 Freeze다 |
| 얼리는 방식 | `Mode` | Manual, Retrigger (처음 Manual) | Manual은 직접 켜고 끈다. Retrigger는 저절로 다시 얼린다 |
| 다시 얼리는 때 | `Retrigger Mode` | Onsets, Sync (처음 Onsets) | Onsets는 소리의 타격마다, Sync는 일정한 간격마다 얼린다. `Mode`가 Retrigger일 때 쓴다 |
| 타격을 알아채는 정도 | `Sensitivity` | 0~1 (0~100 %, 처음 50 %) | 클수록 작은 타격에도 언다. Onsets에서 쓴다 |
| 간격의 단위 | `Unit` | Milliseconds, ModulationBeat (처음 Milliseconds) | 간격을 ms로 정할지 음표로 정할지. ModulationBeat가 음표 쪽이다 |
| 얼리는 간격 | `S.Rate ms`, `Sync Interval` | 0~1 (20 ms~10 s, 처음 500 ms, raw 0.5가 1.27 s), 0~21 (1/64~8, 처음 1/8, raw 9가 1/4, 15가 1) | Sync에서 쓰는 간격. 앞은 ms, 뒤는 음표다. 장치 화면의 이름은 Interval이다. raw 9는 카탈로그의 표시 몇 개에서 계산했다 [미검증] |
| 겹치는 방식 | `Fade Type` | Crossfade, Envelope (처음 Crossfade) | Crossfade는 새로 언 소리가 들어오는 동안 앞의 소리가 나간다. Envelope는 저마다 올라왔다 사라지며 여덟 개까지 겹친다. Retrigger에서 쓴다 |
| 겹치는 길이 | `XFade %` | 0~1 (0~100 %, 처음 0 %) | Crossfade에서 새 소리가 다 들어오기까지를 간격의 퍼센트로 정한다. 장치 화면의 이름은 X-Fade다 |
| 올라오고 사라지는 시간 | `Fade In`, `Fade Out` | 0~1 (2 ms~10 s, 처음 2 ms), 0~1 (20 ms~10 s, 처음 40 ms, raw 0.5가 1.27 s) | Manual과 Envelope에서 쓴다. 언 소리가 커지는 시간과 사라지는 시간이다 |
| 딜레이 단 켜기 | `Delay On` | Off/On (처음 On) | 스펙트럴 딜레이를 쓸지 정한다 |
| 딜레이 시간의 단위 | `Delay Mode` | Time, Synced, 16th, 16th Triplet, 16th Dotted (처음 Time) | 아래 세 시간 가운데 무엇을 쓸지 고른다. Synced의 화면 이름은 Notes다 |
| 딜레이 시간 | `Delay Time`, `Delay Synced`, `Delay 16th` | 0~1 (10 ms~3 s, 처음 250 ms, raw 0.5가 307 ms), 0~21 (1/64~8, 처음 1), 1~16 (처음 3) | 차례로 Time에서, Synced에서, 이름이 16th로 시작하는 셋에서 쓴다. `Delay 16th`는 숫자가 그대로 개수다 |
| 되풀이 양 | `Delay Feedback` | 0~1 (0~100 %, 처음 0 %) | 딜레이의 소리를 입력으로 되돌리는 양. 클수록 메아리가 오래 남는다 |
| 주파수마다 기울이기 | `Delay Tilt` | 0~1 (-2~2 s, 처음 0 ms, raw 0.25가 -354 ms, 0.75가 354 ms) | 양수면 고역이 더 늦고 음수면 저역이 더 늦다 |
| 주파수마다 흩뜨리기 | `Delay Spray` | 0~1 (0~400 ms, 처음 0 ms, raw 0.5가 100 ms) | 주파수마다 시간을 무작위로 달리한다. 소리가 번진다 |
| 걸리는 대역 | `Delay Mask` | 0~1 (-1~1, 처음 0) | 양수면 `Delay Tilt`와 `Delay Spray`가 고역에만, 음수면 저역에만 걸린다. 0이면 모든 대역에 걸리는 것으로 본다 [미검증] |
| 좌우로 벌리기 | `Delay Stereo Spread` | 0~1 (0~100 %, 처음 0 %) | `Delay Tilt`와 `Delay Spray`가 좌우에서 다르게 걸리는 정도. 장치 화면의 이름은 Stereo다 |
| 주파수 옮기기 | `Delay Frequency Shift` | 0~1 (-400~400 Hz, 처음 0 Hz, raw 0.25가 -39.8 Hz, 0.75가 39.8 Hz) | 메아리가 되풀이될 때마다 주파수를 그만큼 옮긴다. 장치 화면의 이름은 Shift다 |
| 딜레이 단의 비율 | `Delay Mix` | 0~1 (0~100 %, 처음 50 %) | 딜레이 단 안에서 늦은 소리와 그대로인 소리의 비율. 장치 화면에서는 Delay 영역의 Dry/Wet이다 |
| 들어가는 크기 | `Send Gain` | 0~1 (-inf dB~0 dB, 처음 0 dB, raw 0.5가 -6 dB) | 장치에 들어가는 소리를 줄인다. 장치 화면의 이름은 Input Send다 |
| 원음과 섞는 양 | `Dry Wet` | 0~1 (0~100 %, 처음 50 %) | 장치 전체의 비율. 100 %면 처리된 소리만 나간다 |
| 두 단의 순서 | 없음 | - | 화면의 Frz > Dly와 Dly > Frz 단추로 사용자가 고른다 |
| 해상도 | 없음 | - | 화면의 스펙트로그램 오른쪽 위에 있다. 낮추면 지연이 줄고 소리가 거칠어진다. 사용자가 고른다 |
| 원음의 지연 없애기 | 없음 | - | 오른쪽 클릭 메뉴의 Zero Dry Signal Latency다. 연주하며 들을 때 사용자가 켠다 |

## 헷갈리는 이름
- `On`은 장치를 켜는 스위치가 아니라 프리저 단의 스위치다. 장치 전체는 `set_device`의 `on`으로 켜고 끈다.
- `On`과 `Frozen`은 다르다. `On`은 단을 쓸지, `Frozen`은 지금 얼릴지다. 얼리려면 둘 다 켜져 있어야 한다.
- `Mode`는 프리저의 방식, `Delay Mode`는 딜레이 시간의 단위다.
- 섞는 양이 둘이다. `Delay Mix`는 딜레이 단 안의 비율, `Dry Wet`은 장치 전체의 비율이다. "효과를 더 세게"는 `Dry Wet`이 먼저다.
- `Sync Interval`과 `Delay Synced`는 raw가 클수록 길다. Delay와 Echo의 `LFO Synced`는 거꾸로 raw가 클수록 짧다.
- `Delay Tilt`는 음색을 기울이는 EQ가 아니라 시간을 기울인다.
- `XFade %`는 Crossfade에서, `Fade In`과 `Fade Out`은 Manual과 Envelope에서 듣는다.

## 레시피
지금 소리 얼리기
소리가 나는 동안 쓴다. 끝낼 때 `Frozen`을 끈다. 딜레이는 꺼서 언 소리만 듣는다.

```json
{"On": {"item": "On"}, "Mode": {"item": "Manual"}, "Fade In": {"text": "200 ms"}, "Fade Out": {"text": "800 ms"}, "Frozen": {"item": "On"}, "Delay On": {"item": "Off"}, "Dry Wet": {"norm": 1.0}}
```

박자마다 다시 얼리기
4분음표마다 소리를 새로 붙잡아 계단처럼 잇는다.

```json
{"On": {"item": "On"}, "Mode": {"item": "Retrigger"}, "Retrigger Mode": {"item": "Sync"}, "Unit": {"item": "ModulationBeat"}, "Sync Interval": {"text": "1/4"}, "Fade Type": {"item": "Crossfade"}, "XFade %": {"norm": 0.2}, "Frozen": {"item": "On"}, "Dry Wet": {"norm": 0.7}}
```

번지는 메아리
고역이 늦게 따라오고 주파수마다 시간이 흩어진다.

```json
{"On": {"item": "Off"}, "Delay On": {"item": "On"}, "Delay Mode": {"item": "Time"}, "Delay Time": {"text": "350 ms"}, "Delay Feedback": {"norm": 0.45}, "Delay Tilt": {"text": "150 ms"}, "Delay Spray": {"text": "80 ms"}, "Delay Stereo Spread": {"norm": 0.6}, "Delay Mix": {"norm": 1.0}, "Dry Wet": {"norm": 0.35}}
```

## 한계
- 처리에 시간이 걸려 소리가 늦게 나온다. 연주를 녹음할 때는 사용자가 해상도를 낮춘다.
- 얼린 소리는 켜는 순간에 달려 있다. 도구로 켜면 때를 정확히 맞추기 어렵다. 정확히 맞추려면 `Frozen`에 클립 자동화를 쓴다.
