# MPE Control

## 식별
- 키: `MPE Control`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 30개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.3.4 MPE Control, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 쓰임새
- 쓰는 곳: MPE 건반의 압력, 슬라이드, 음별 피치 벤드가 너무 세거나 약하게 들을 때 악기에 맞춰 고친다.
- 놓는 자리: 악기 앞에 넣는다. MPE 정보를 쓰는 다른 MIDI 이펙트가 있으면 그 앞에 둔다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
MPE의 세 정보인 압력(Press), 슬라이드(Slide), 음별 피치 벤드(NotePB)를 저마다의 곡선으로 고쳐서 내보낸다. 정보마다 켜고 끄는 스위치가 있고, 그다음에 곡선과 범위가 있다. 부드럽게 하기와 다른 메시지로 바꾸기는 장치 화면에서만 한다. 처음 실으면 셋 다 켜져 있다. 피치의 곡선은 S Shaped이고 나머지 둘은 Straight다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 정보마다 켜기 | `Press On`, `Slide On`, `Note PB On` | Off/On (처음 On) | 압력, 슬라이드, 음별 피치 벤드의 처리를 켜고 끈다. 끄면 그 정보가 막히는지 고치지 않고 지나가는지는 확인하지 못했다 [미검증] |
| MPE가 없는 노트의 값 | `Press Default`, `Slide Default` | 0~127 (처음 0) | MPE 정보가 없는 노트에 대신 쓰는 값. 쓸지 정하는 스위치는 장치 화면에 있고 파라미터에 없다 |
| 곡선의 종류 | `Press Curve`, `Slide Curve`, `Pitch Curve` | Straight, S Shaped (처음 압력과 슬라이드는 Straight, 피치는 S Shaped) | Straight는 점 두 개, S Shaped는 점 세 개로 곡선을 그린다. 장치 화면의 이름은 Linear와 S-shaped다 |
| 곡선의 휨 | `Press 1`, `Slide 1`, `Pitch 1` | -1~1 (표시 -1.00~1.00, 처음 0.00) | 곡선을 휘어서 들어오는 값을 누르거나 벌린다. Straight에서는 곡선 전체에 듣는 것으로 본다. 부호의 방향은 매뉴얼에 없다 [미검증] |
| 둘째 구간의 휨 | `Press 2`, `Slide 2`, `Pitch 2` | -1~1 (표시 -1.00~1.00, 처음 0.00) | S Shaped에서 묶음을 풀었을 때 다른 한 구간을 휜다. 1과 2 가운데 어느 쪽이 위 구간인지는 매뉴얼에 없다 [미검증] |
| 두 구간 묶기 | `Press Link`, `Slide Link`, `Pitch Link` | Off/On (처음 On) | S Shaped의 두 구간을 함께 휜다. 끄면 구간마다 따로 휜다 |
| 가운데 점의 자리 | `Press X`, `Press Y`, `Slide X`, `Slide Y`, `Pitch X`, `Pitch Y` | X는 1~126, Y는 0~127 (처음 64) | S Shaped에서 두 구간이 만나는 점. X는 들어오는 값, Y는 나가는 값이다. Straight에서는 듣지 않는다 |
| 나가는 범위 | `Press Min`, `Press Max`, `Slide Min`, `Slide Max`, `Pitch Min`, `Pitch Max` | 0~127 (처음 Min 0, Max 127) | 곡선의 아래쪽 끝과 위쪽 끝. 좁히면 나가는 값의 폭이 줄어든다 |
| 부드럽게 하기 | 없음 | - | 사용자가 오른쪽 아래의 세모를 눌러 펼친 칸에서 Smooth를 켜고 Rise와 Fall을 정한다 |
| 압력을 다른 정보로 바꾸기 | 없음 | - | 사용자가 펼친 칸에서 고른다. Swap to Slide는 압력을 슬라이드로 보낸다. Press to AT는 일반 애프터터치로 바꾼다 |
| 슬라이드의 기준과 바꾸기 | 없음 | - | 사용자가 펼친 칸에서 고른다. Centered는 패드 가운데를 0으로 본다. Abs, Rel, Ons는 값을 읽는 방식이다. Slide to Mod는 모듈레이션 휠(CC 1)로 바꾼다 |
| 피치 벤드의 폭과 바꾸기 | 없음 | - | 사용자가 펼친 칸에서 고른다. Pitch Range는 벤드 폭에 곱하는 값이다. NotePB to PB는 일반 피치 벤드로 바꾼다 |

## 헷갈리는 이름
- LOM 이름의 `Pitch`는 음정이 아니라 음별 피치 벤드다. 장치 화면의 이름은 NotePB다. 스위치만 `Note PB On`이라는 이름을 쓴다. 노트를 옮기려면 MIDI 이펙트 `Pitch`를 쓴다.
- `Press Curve`는 종류이고 휘는 양은 `Press 1`과 `Press 2`다. 슬라이드와 피치도 같다.
- `Press Default`는 처음 값이 아니라 MPE 정보가 없는 노트에 쓰는 값이다.
- `Pitch Min`과 `Pitch Max`는 0~127이고 반음이 아니다. 가운데 64가 벤드 없음인 것으로 본다 [미검증]. 둘을 서로 다르게 좁히면 음이 어긋날 수 있다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증]. MPE 정보를 보내는 건반이나 클립이 있어야 달라진다.

압력의 폭 줄이기
세게 눌러도 끝까지 가지 않게 한다.

```json
{"Press On": {"item": "On"}, "Press Curve": {"item": "Straight"}, "Press Max": 90}
```

슬라이드 끄기
슬라이드가 음색을 흔들 때 끈다.

```json
{"Slide On": {"item": "Off"}}
```

압력에 S자 곡선
가운데 점을 뒤로 옮겨 세게 누를 때 더 반응하게 한다.

```json
{"Press Curve": {"item": "S Shaped"}, "Press Link": {"item": "On"}, "Press X": 80, "Press Y": 50}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="MPE Control"`의 `browser` 값을 보고 `browser_search`로 `MPE Control`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 부드럽게 하기, 다른 메시지로 바꾸기, 벤드 폭은 파라미터가 아니다. MPE를 모르는 악기에 쓰려면 사용자가 장치 화면에서 바꾸기를 켠다.
- MPE를 만들지 않는다. 들어온 정보를 고칠 뿐이다.
- 매뉴얼의 절은 Press, Slide, NotePB의 세 작은 절로 나뉜다.
