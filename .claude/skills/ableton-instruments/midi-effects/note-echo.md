# Note Echo

## 식별
- 키: `Note Echo`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 13개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.3.5 Note Echo, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 쓰임새
- 쓰는 곳: 노트를 되풀이해 아르페지오나 플램, 음이 옮겨 가는 메아리를 만든다.
- 놓는 자리: 악기 앞에 넣는다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 노트를 일정한 간격으로 되풀이하는 MIDI 딜레이다. 소리가 아니라 노트를 더 만든다. 간격은 `Delay Mode`에 따라 박자나 ms로 정한다. 메아리의 벨로시티를 `Delay`로 정하고, `Fback`만큼 다시 되돌려 여러 번 되풀이한다. 되풀이마다 `Pitch`만큼 음을 옮긴다. `Thru/Mute`로 원래 노트를 함께 낼지 정한다. 처음 실으면 1/8 간격이고 `Fback`은 50 %다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 간격의 단위 | `Delay Mode` | Time, Sync (처음 Sync) | Sync는 박자로, Time은 ms로 간격을 정한다. 장치 화면에서는 Sync 스위치다 |
| 박자 간격 | `Beat Division` | 1, 2, 3, 4, 5, 6, 8, 16 (처음 2) | Sync일 때의 간격. 16분음표의 개수다. 2면 8분음표, 3이면 점8분음표, 4면 한 박이다. 숫자만 쓰면 항목의 순서로 들어가므로 `item`으로 쓴다 |
| 간격 조금 밀기 | `Beat Offset Percentage` | -33.33~33.33 (-33.3~33.3 %, 처음 0 %) | Sync일 때 간격을 조금 늘이거나 줄여서 스윙 느낌을 낸다. 양수가 늘이는 쪽인 것으로 본다 [미검증] |
| 시간 간격 | `Ms Delay` | 1~2000 (1 ms~2 s, 처음 500 ms) | Time일 때의 간격 |
| 메아리의 벨로시티 | `Delay` | 0~100 (0~100 %, 처음 100 %) | 메아리에 거는 벨로시티의 양. 낮출수록 메아리가 약해지는 것으로 본다 [미검증] |
| 되풀이하는 정도 | `Fback` | 0~100 (0~100 %, 처음 50 %) | 나간 노트를 다시 딜레이에 넣는 양. 높일수록 메아리가 많아진다 |
| 되풀이마다 음 옮기기 | `Pitch` | -12~12 st (처음 0 st) | 메아리가 한 번 돌 때마다 옮기는 반음 수 |
| 원래 노트 내보내기 | `Thru/Mute` | Thru, Mute (처음 Thru) | Thru는 원래 노트와 메아리를 함께 낸다. Mute는 메아리만 낸다. 장치 화면의 이름은 Input이다 |
| MPE도 되풀이하기 | `MPE On` | Off/On (처음 Off) | 켜면 음마다의 MPE 정보도 메아리에 담긴다. 끄면 걸러진다 |
| MPE 정보마다 남는 정도 | `Press Fback`, `Slide Fback`, `Note PB Fback` | 0~100 (0~100 %, 처음 100 %) | 압력, 슬라이드, 음별 피치 벤드가 메아리마다 남는 정도. 100 %보다 낮으면 되풀이할수록 작아진다. `MPE On`이 꺼져 있으면 듣지 않는다 |

## 헷갈리는 이름
- `Delay`는 시간이 아니라 벨로시티다. 간격은 `Beat Division`이나 `Ms Delay`다. "딜레이 짧게"는 간격이다.
- `Beat Division`에 숫자 4를 쓰면 다섯째 항목인 5가 된다. `{"item": "4"}`처럼 쓴다.
- `Pitch`는 들어온 노트를 옮기지 않고 메아리만 옮긴다. 전체를 옮기려면 MIDI 이펙트 `Pitch`를 쓴다.
- 오디오 이펙트 `Delay`, `Echo`와 다르다. 이 장치의 메아리는 새 노트라서 악기의 보이스를 쓰고, 악기의 음색이 매번 새로 시작한다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

점8분 메아리
원래 노트와 함께 점8분 간격으로 되풀이한다.

```json
{"Delay Mode": {"item": "Sync"}, "Beat Division": {"item": "3"}, "Delay": {"text": "70 %"}, "Fback": {"text": "45 %"}, "Thru/Mute": {"item": "Thru"}}
```

옥타브로 올라가는 메아리
되풀이할 때마다 한 옥타브 올린다. 음역이 빨리 높아지므로 `Fback`을 낮게 둔다.

```json
{"Delay Mode": {"item": "Sync"}, "Beat Division": {"item": "2"}, "Pitch": 12, "Delay": {"text": "70 %"}, "Fback": {"text": "25 %"}}
```

짧은 플램
드럼 노트 바로 뒤에 약한 노트를 하나 붙인다.

```json
{"Delay Mode": {"item": "Time"}, "Ms Delay": {"text": "30 ms"}, "Delay": {"text": "50 %"}, "Fback": {"text": "0 %"}}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="Note Echo"`의 `browser` 값을 보고 `browser_search`로 `Note Echo`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 메아리의 개수를 정하는 파라미터가 없다. `Fback`으로 어림한다.
- 만들어진 노트는 클립에 적히지 않는다. 클립에 남기려면 사용자가 이 트랙의 MIDI를 다른 트랙에 녹음한다.
- 메아리를 음계에 맞추는 기능이 없다. 필요하면 뒤에 `Scale`을 넣는다.
