# Utility

## 식별
- 키: `StereoGain`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 12개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.40 Utility, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 음량, 좌우 폭, 모노, 위상처럼 기본적인 것을 맞춘다. 트랙 볼륨을 건드리지 않고 음량을 자동화할 때도 쓴다.
- 놓는 자리: 들어가는 크기를 맞추려면 다른 장치의 앞에, 나가는 크기나 폭을 맞추려면 뒤에 둔다.
- 레벨: `Output`이 음량을 바꾼다. `Mute`는 소리를 끊는다.
- Dry/Wet: 없음

## 신호 흐름
들어온 소리에 위상 뒤집기, 채널 고르기, 폭과 모노, 저역 모노, 좌우 균형, 음량, 뮤트, DC 필터가 걸려 나간다. 매뉴얼은 안에서 걸리는 순서를 밝히지 않는다 [미검증]. 처음 실으면 소리를 바꾸지 않는다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 음량 | `Output` | -1~1 (-inf dB~35 dB, 처음 0 dB, raw -0.5가 -17.5 dB, 0.5가 17.5 dB) | 소리의 크기. 장치 화면의 이름은 Gain이다 |
| 좌우 균형 | `Balance` | -1~1 (50L~50R, 처음 C) | 소리를 왼쪽이나 오른쪽으로 옮긴다 |
| 스테레오 폭 | `Stereo Width` | 0~2 (0~400 %, 처음 100 %, raw 0.5가 25 %, 1.5가 225 %) | 0 %는 모노다. 100 %보다 크면 넓어진다. `Channel Mode`가 Left나 Right면 듣지 않는다. 장치 화면의 이름은 Width다 |
| 모노로 합치기 | `Mono` | Off/On (처음 Off) | 켜면 좌우를 합쳐 모노로 만든다 |
| 저역만 모노로 | `Bass Mono` | Off/On (처음 Off) | 켜면 `Bass Freq` 아래만 모노가 된다. 그 위의 폭은 남는다 |
| 저역 모노의 경계 | `Bass Freq` | 0~1 (50~500 Hz, 처음 120 Hz, raw 0.25가 88.9 Hz, 0.5가 158 Hz) | `Bass Mono`를 켰을 때만 듣는다 |
| 쓸 채널 | `Channel Mode` | Left, Stereo, Right, Swap (처음 Stereo) | Left는 왼쪽 소리를 양쪽으로 내보내고 오른쪽은 버린다. Right는 그 반대다. Stereo는 그대로 둔다 |
| 좌우 바꾸기 | `Channel Mode` | Swap | 왼쪽과 오른쪽을 맞바꾼다. 이름으로 짐작했다 [미검증] |
| 위상 뒤집기 | `Left Inv`, `Right Inv` | Off/On (처음 Off) | 그 채널의 위상을 뒤집는다. 두 마이크의 소리가 서로 지워질 때 쓴다. 장치 화면에서는 Phase의 L과 R이다 |
| 소리 끊기 | `Mute` | Off/On (처음 Off) | 들어오는 소리를 끊는다. 딜레이나 리버브 앞에 두면 새 소리는 막히고 이미 난 울림은 남는다 |
| DC 제거 | `DC Filter` | Off/On (처음 Off) | 0 Hz로 치우친 성분과 아주 낮은 소리를 없앤다. 뒤에 컴프레서나 디스토션처럼 크기에 반응하는 장치가 있을 때만 차이가 난다. 장치 화면의 이름은 DC다 |
| 미드·사이드 비율 | 없음 | - | 화면의 Width를 오른쪽 클릭해 Mid/Side Mode로 바꾼다. 사이드만 남기는 일은 이 모드에서 한다. 사용자가 한다 |
| 저역만 듣기 | 없음 | - | Bass Mono의 헤드폰 버튼. `Bass Freq`를 고를 때 저역만 듣는다. 사용자가 누른다 |

## 헷갈리는 이름
- 게인의 이름은 `Output`이다. 화면과 매뉴얼은 Gain이라고 부르지만 `Gain`이라는 파라미터는 없다.
- `Output`의 raw 값은 dB가 아니다. 숫자 1은 35 dB다. 갑자기 아주 큰 소리가 난다. 늘 `{"db": -3}`처럼 쓴다.
- `Stereo Width`의 raw 값과 %는 비례하지 않는다. 120 %를 원하면 `{"text": "120 %"}`로 쓴다. `{"norm": 0.5}`가 100 %다.
- 모노로 만드는 길이 셋이다. 전부는 `Mono`, 저역만은 `Bass Mono`, 정도를 정하려면 `Stereo Width`를 줄인다.
- `Balance`는 트랙의 팬과 따로 움직인다. 둘 다 옮기면 효과가 겹친다.
- `Mute`는 이 장치에서만 소리를 끊는다. 트랙 뮤트와 달리 뒤에 있는 장치는 계속 돈다.

## 레시피
저역 모노
베이스나 드럼 묶음의 낮은 소리를 가운데로 모은다.

```json
{"Bass Mono": {"item": "On"}, "Bass Freq": {"text": "120 Hz"}}
```

음량만 낮추기
다음 장치에 들어가는 크기를 6 dB 줄인다.

```json
{"Output": {"db": -6}}
```

패드 넓히기
폭을 조금 넓히고 저역은 모노로 둔다. 모노로 들었을 때 소리가 얇아지지 않는지 사용자가 확인한다.

```json
{"Stereo Width": {"text": "130 %"}, "Bass Mono": {"item": "On"}, "Bass Freq": {"text": "150 Hz"}}
```

모노로 점검하기
Main의 끝에 두고 잠깐 켠다. 확인한 뒤 끈다.

```json
{"Mono": {"item": "On"}}
```

## 한계
- Mid/Side Mode와 저역 미리 듣기는 장치 화면에만 있다.
- 사용자가 Mid/Side Mode로 바꿔 두었을 때 `Stereo Width`가 무엇을 바꾸는지는 확인하지 못했다 [미검증].
- 좌우 음량을 따로 정하는 파라미터는 없다. `Balance`나 `Channel Mode`로 다룬다.
