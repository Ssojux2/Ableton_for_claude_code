# CC Control

## 식별
- 키: `MidiCcControl`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 17개)
- 출처: Ableton Live 12 Reference Manual, "Live MIDI Effect Reference" 31.2 CC Control, https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/. 프로젝트의 확인 결과는 `docs/api-findings.md` A6
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. MIDI가 나가는 것은 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 모듈레이션 휠, 피치 벤드, 채널 프레셔, CC를 내보낸다. 외장 악기를 움직이거나 CC를 받는 악기를 자동화할 때 쓴다.
- 놓는 자리: MIDI 트랙에서 악기 앞에 둔다. 외장 악기면 트랙의 MIDI 출력을 그 포트로 보낸다. `External Instrument` 앞에 두어도 나갈 것으로 본다 [미검증].
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 노트에 이 장치의 MIDI 메시지를 더해 다음 장치나 트랙의 MIDI 출력으로 보낸다. 클립에 같은 CC의 자동화가 있으면 두 값이 합쳐진다. 처음 실으면 값이 모두 0이고 `Custom A`는 Off다. 어느 Custom이 몇 번 CC를 보낼지는 장치 화면에서 고른다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 모듈레이션 휠 | `Mod Wheel` | 0~127 (처음 0) | 받는 악기에 걸리는 모듈레이션의 양 |
| 피치 벤드 | `Pitch Bend` | -64~64 (처음 0) | 0이 가운데다. 음수는 아래로, 양수는 위로 휜다. 몇 반음이 휘는지는 받는 악기가 정한다 |
| 채널 프레셔 | `Pressure` | 0~127 (처음 0) | 애프터터치의 양 |
| 켜고 끄는 CC | `Custom A` | Off/On (처음 Off) | 두 값 사이를 오가는 버튼. 서스테인 페달(CC 64)에 쓰라고 만든 것이다. 다른 CC로 바꿀 수 있다 |
| 값을 보내는 CC | `Custom B`, `Custom C`, `Custom D`, `Custom E`, `Custom F`, `Custom G`, `Custom H`, `Custom I`, `Custom J`, `Custom K`, `Custom L`, `Custom M` | 0~127 (처음 0) | 노브마다 고른 CC의 값. 이름은 사용자가 장치 화면에서 바꿀 수 있다 |
| CC 번호 고르기 | 없음 | - | Custom마다 몇 번 CC를 보낼지. 사용자가 장치 화면의 CC 목록에서 고른다. 장치의 속성에도 있다. `## 한계`를 본다 |
| 모두 다시 보내기 | 없음 | - | 화면의 Send 버튼. 지금 값을 한꺼번에 보낸다. 사용자가 누른다 |
| 들어온 CC로 고르기 | 없음 | - | 화면의 Learn. 컨트롤러를 움직이면 그 CC가 Custom에 들어간다 |
| 보이는 노브 바꾸기 | 없음 | - | 화면의 1–8과 9–16 버튼. 보이는 묶음만 바뀐다 |

## 헷갈리는 이름
- `Custom B`의 B는 CC 번호가 아니라 자리 이름이다. 몇 번 CC인지는 파라미터로 알 수 없다. 쓰기 전에 사용자에게 묻거나 `## 한계`의 속성을 읽는다.
- `Pitch Bend`는 -64~64다. 이 프로젝트의 `Claude MIDI` 장치는 같은 이름이 -1~1이다.
- `Claude MIDI`와 하는 일이 겹친다. `CC Control`은 `insert_device`로 바로 실리지만 CC 번호를 사용자가 고른다. Program Change와 Bank도 없다. `Claude MIDI`는 CC 번호(`CC 1 Num` 등), Program, Bank를 `set_device`로 정한다. 번호까지 도구로 정해야 하면 `Claude MIDI`를 쓴다.
- `Mod Wheel`은 Live의 모듈레이터가 아니라 MIDI 메시지다. 받는 악기가 반응하도록 되어 있지 않으면 소리가 그대로다.

## 레시피
`Mod Wheel`, `Pitch Bend`, `Pressure`는 CC 번호를 고르지 않아도 된다. 값을 쓰면 바로 악기로 나갈 수 있으므로 외장 악기면 먼저 사용자에게 알린다.

비브라토 올리기
모듈레이션 휠을 절반쯤 올린다. 많은 신스가 여기에 비브라토를 건다.

```json
{"Mod Wheel": 64}
```

서스테인 밟기
`Custom A`가 CC 64로 되어 있을 때 쓴다. 끝나면 Off로 되돌린다.

```json
{"Custom A": {"item": "On"}}
```

외장 신스의 값 둘
사용자가 `Custom B`와 `Custom C`에 CC를 골라 둔 뒤에 쓴다.

```json
{"Custom B": 90, "Custom C": 30}
```

## 한계
- CC 번호를 고르는 파라미터가 없다(A6). 장치의 속성에는 있다. `custom_bool_target`과 `custom_float_target_0`~`custom_float_target_11`이고, 이름 뒤에 `_list`를 붙인 것이 고를 수 있는 목록이다. `lom_get`으로 읽는다. 차례로 `Custom A`와 `Custom B`~`Custom M`의 번호라고 본다. 이 짝과 `lom_set`으로 쓰는 것은 확인하지 못했다 [미검증].
- Program Change, Bank Select, SysEx를 보내는 파라미터가 없다.
- 시간에 따라 움직이려면 `set_automation`으로 Session 클립 엔벨로프를 쓴다.
- 외장 악기로 나가려면 사용자가 MIDI 포트를 켜고 연결해 두어야 한다. 나갔는지 도구로 확인할 수 없다.
