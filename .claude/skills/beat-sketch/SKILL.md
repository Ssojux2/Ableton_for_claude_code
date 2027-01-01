---
name: beat-sketch
description: 아이디어 한 줄("90 BPM 로파이 8마디", "하우스 루프")을 소리 나는 Session 루프까지 한 번에 만드는 절차. "비트 스케치", "루프 하나 뽑아줘", "빠르게 깔아줘"면 쓴다.
---

# 비트 스케치

이 문서는 절차만 담는다. 템플릿과 이론은 `ableton-compose`, 레시피는 `ableton-sound-design`에 있다.

## 단계

1. **세트 보기:** `get_session_overview`.
   - 빈 세트가 아니면 기존 트랙을 쓸지 새로 만들지 한 줄로 묻는다. 비어 있으면 묻지 않는다.
2. **템포·키:** 장르 템플릿(→ `ableton-compose` 5절)에서 tempo, 키, 마디 수, 진행을 정해 한 줄로 말한다.
   - `set_session_state tempo=.. root_note=.. scale_name=..`를 보낸다. 요청 1번, undo 1번.
3. **batch A (작곡):** `create_track`×3 → `create_session_clip track="$N.path"`×3 → `compose_drums`/`compose_bass`/`compose_chords clip="$M.path"`(템플릿 값 그대로).
   - 확인: 결과 `results[*].generated`가 셋 다 0보다 크다.
4. **킷 찾기:** `browser_search query="Kit" roots=["drums"]`(batch 밖)로 장르에 맞는 `.adg`를 고른다.
5. **batch B (악기·리턴):**
   - `load_browser_item`(킷 → Drums)
   - `insert_device "Operator"`(Bass) + `set_device {"Transpose": -12, "Volume": {"db": -8}}`
   - `insert_device "Electric"`(Chords)
   - `create_track kind=return name="Reverb"` + `insert_device track="$N.path" name="Reverb"` + `set_device {"Dry/Wet": {"norm": 1.0}}`
   - `set_track volume_db`: 드럼 −6, 베이스 −8, 코드 −12
   - `set_track sends_db={"Reverb": -12}`(코드)
   - 레시피 → `ableton-sound-design` 3절.
   - 확인: `loaded.path`가 있다. `replaced`는 보고에 적는다.
6. **들어 보기:** `fire_scene 0` → 1초 뒤 `get_meters samples=10 interval_ms=300`.
   - 통과: 세 트랙 `peak > 0`, master `peak < 0.95`.
   - 0인 트랙이 있으면 `get_track`으로 악기·클립·뮤트를 본다.
7. **정리:** `transport action=stop`.
   - 보고: 트랙 표(이름, 악기, 클립 길이, 볼륨)
   - undo 안내: "Cmd+Z 4번 = 킷 로드 1 + batch B 1 + batch A 1 + 템포 1". 킷 로드는 batch 안에서도 단계를 따로 만든다.
   - `fire_scene`으로 들은 트랙은 Arrangement 대신 Session을 따른다(`arrangement_overridden`). Session 루프를 만드는 동안에는 그대로 둔다. Arrangement로 보낼 때 `arrange-song` 5단계가 돌려놓는다.

## 규칙

- 질문은 1단계에서 한 번만 한다.
- 미리 보여 달라는 말이 없으면 compose는 batch 안에서 바로 쓴다.
- 템플릿에 없는 장르는 가장 가까운 템플릿을 고르고 그 사실을 말한다.
