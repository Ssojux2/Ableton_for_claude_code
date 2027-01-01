---
name: ableton-sound-design
description: Ableton Live에 악기·이펙트를 싣고(browser_search/load_browser_item/insert_device) 파라미터를 set_device로 만지는 절차와 장치 레시피. "소리 나게 해줘", "Rhodes 올려줘", "로파이 체인", "드럼킷 로드", "리버브 걸어줘"면 쓴다.
---

# Ableton 사운드 디자인

## 1. 워크플로

1. `get_session_overview`로 어떤 트랙에 무엇을 실을지 정한다(MIDI 트랙 = 악기, 오디오·리턴 트랙 = 이펙트).
2. 이름을 확인한다.
   - **내장 장치:** `device_catalog`(이름·파라미터·범위·항목)로 보고 `insert_device name="Operator"`로 싣는다. `device_catalog`에 `via: "load_browser_item"`이 붙은 장치(Max for Live 장치 등)는 그 항목의 `browser` 값으로 `load_browser_item`을 쓴다.
   - **프리셋·드럼킷·샘플:** `browser_search query="Kit" roots=["drums"]`로 찾고, 결과의 `uri`, `root`, `path`를 그대로 `load_browser_item`에 넘긴다.
3. **batch 하나**로 싣고 설정한다.
   - 예: `insert_device` → `set_device device="$0.path" params={...}`, `load_browser_item` → `set_device device="$2.loaded.path"`.
   - 리턴은 `create_track kind=return` → `insert_device track="$N.path"`, 센드는 `set_track sends_db`.
4. `get_device`로 확인한다. `fire_clip`/`fire_scene`으로 재생하고 `get_meters`로 소리가 나는지 본다. 끝나면 `transport stop`. `fire_*`로 실행한 트랙은 그 뒤 Arrangement를 재생하지 않는다. Arrangement를 들을 때는 `set_session_state back_to_arrangement=true`를 먼저 부른다.

주의:
- 로드는 대상 트랙을 잠깐 선택했다가 되돌린다.
- 악기는 트랙당 하나다. 악기가 있는 트랙에 악기를 `load_browser_item`으로 싣으면 기존 악기가 교체된다(`replaced: true`). `insert_device`로 두 번째 악기를 넣으면 Live가 거부한다.
- `load_browser_item`은 batch 안에서도 undo 단계를 따로 만든다. 킷을 실은 batch를 되돌리려면 Cmd+Z가 한 번 더 필요하다.
- 리턴 트랙 이름에는 Live가 글자를 붙인다(`Reverb` → `C-Reverb`). `sends_db` 키는 이름의 일부(`"Reverb"`)나 글자(`"C"`)로 써도 된다.
- 서드파티 플러그인은 Configure 목록의 파라미터만 보인다. 문서가 있는 플러그인은 `ableton-instruments`의 Configure 목록을 사용자에게 올려 달라고 한다.

## 2. 도구

| 도구 | 용도 |
|---|---|
| `device_catalog` | 내장 장치 이름·파라미터 미리 보기(Live 호출 없음) |
| `browser_search` / `load_browser_item` | 프리셋(.adv)·랙/드럼킷(.adg)·샘플·플러그인 찾고 싣기 |
| `insert_device` | 내장 장치를 이름으로 삽입(`track` 또는 `chain`, `index`) |
| `get_device` / `set_device` | 파라미터 읽기·쓰기(이름 퍼지 매칭), `on` 토글 |
| `move_device` / `delete_device` | 순서 바꾸기 / 삭제(허락 필요) |
| `insert_chain` / `set_chain` | 랙 체인 추가, 체인 볼륨·뮤트·이름 |
| `simpler_set_sample` | Simpler에 오디오 파일 넣기 |
| `set_automation` / `get_automation` / `clear_automation` | 클립 엔벨로프 |

`set_device` 값 형식: `{"Frequency": {"text": "1 kHz"}, "Dry/Wet": {"norm": 0.3}, "Filter Type": {"item": "High-pass"}, "Threshold": {"db": -18}, "Attack": 0.2}`.
- 그냥 숫자는 raw 값(min~max)이다. 가능하면 `text`/`db`/`norm`/`item`으로 쓴다.
- 이름이나 값이 하나라도 틀리면 아무것도 바뀌지 않는다. 오류 메시지에 후보 이름이 나온다.

## 3. 레시피

**장치 파라미터를 바꾸기 전에 그 장치의 문서를 읽는다.** Live의 내장 악기, 오디오 이펙트, MIDI 이펙트에는 문서가 있다. `device_catalog guide="<이름>"`으로 읽는다(세션에서 장치마다 한 번). 싣고 바로 설정하는 batch도 문서를 먼저 읽고 보낸다. 장치 결과의 `guide`가 문서 이름이다. 문서가 없는 장치(플러그인, 사용자의 M4L 장치)는 `device_catalog device="..."`나 `get_device`로 이름을 확인한다. 아래 레시피의 이름이 문서와 다르면 문서의 이름을 쓴다.

- **Rhodes 계열 키:** `insert_device "Electric"` → `set_device {"Volume": {"db": -6}}`. 더 가까운 소리는 `browser_search "Electric" roots=["sounds"]`나 "Piano"·"Keys" 프리셋을 쓴다.
- **서브 베이스:** `insert_device "Operator"`(기본 사인) → `{"Transpose": -12, "Volume": {"db": -8}}`를 쓴다. 또는 `Drift`(Osc 1 Shape를 사인 쪽으로, 필터 낮게)를 쓴다.
- **로파이 체인**(코드·드럼 트랙 끝에 순서대로):
  - `Auto Filter`: `{"Filter Type": {"item": "Low-pass"}, "Frequency": {"text": "4 kHz"}}`
  - `Redux`: 다운샘플·비트 감소를 약하게
  - `Vinyl Distortion`: 크래클. 싣기만 하면 `Crackle Volume`이 0이라 잡음이 나지 않는다. 값은 문서(`vinyl-distortion`)의 레시피를 쓴다
  - `Utility`: `{"Output": {"db": -3}}`(Live 12.4에서 게인 파라미터 이름은 `Output`이다)
- **드럼킷:** `browser_search "Kit" roots=["drums"]`에서 장르 단어("808", "Core", "Lofi", "Boom", "Vinyl")가 든 `.adg`를 고른다 → `load_browser_item`. 마땅한 킷이 없으면 `insert_device "Drum Rack"`을 넣고 사용자에게 패드 채우기를 부탁한다(패드에 샘플 넣기는 도구가 없다).
- **리버브 리턴:** `create_track kind=return name="Reverb"` → `insert_device track="$N.path" name="Reverb"` → `{"Decay Time": {"text": "2.5 s"}, "Dry/Wet": {"norm": 1.0}}` → 트랙마다 `set_track sends_db={"Reverb": -12}`.
- **딜레이 리턴:** `Echo`(`Dry Wet`) 또는 `Delay`(`Dry/Wet`)를 100 %로, 센드는 −15 dB부터.
- **원샷 샘플:** `insert_device "Simpler"` → `simpler_set_sample path="/절대/경로.wav"`.

## 4. 자동화

- 필터 스윕: `set_automation clip=... device=<Auto Filter path> param="Frequency" mode="linear" points=[{"time":0,"text":"400 Hz"},{"time":31.75,"text":"4 kHz"}]`
- 볼륨 페이드: `param="live_set tracks N mixer_device volume"`, `points=[{"time":0,"db":-30},{"time":8,"db":0}]`
- 시간은 클립 기준 beats다. 파라미터는 그 클립 트랙의 것이어야 한다. Session 클립만 된다(Arrangement 클립은 Live가 거부한다).
- 새 엔벨로프의 t=0은 Live가 "만들 때의 파라미터 값"으로 읽는다. `set_automation`은 기본으로 파라미터를 첫 포인트 값에 맞춘 뒤 엔벨로프를 만든다(`align_start=true`, 결과의 `aligned_start`).
- 끝(`end`, 기본 클립 길이)은 포함되지 않는다. 마지막 포인트를 클립 길이와 같게 주면 0.25박 앞으로 옮겨지고 `warnings`에 적힌다. 처음부터 길이보다 앞(예: 32박 클립이면 31.75)에 둔다.
- Arrangement 자동화 녹음은 하지 않는다. 세션 클립을 Arrangement로 복제하면 엔벨로프가 따라간다.

## 5. 규칙

- 싣기 전에 무엇을 어느 트랙에 실을지 한 줄로 말한다. 기존 장치를 지우거나 바꿀 때는 먼저 묻는다.
- 볼륨은 −6 dB 근처에서 시작하고 `get_meters`로 확인한 뒤 올린다.
- 같은 이펙트를 트랙마다 넣기보다 리턴 트랙 하나와 센드로 공유한다.
