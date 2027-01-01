---
name: ableton-compose
description: Ableton Live에서 코드·드럼·베이스·멜로디를 compose_* 도구로 만들고 Arrangement에 배치하는 절차와 장르 템플릿. "비트 만들어줘", "코드 진행 넣어줘", "로파이 8마디", "곡 구조 깔아줘"처럼 Live에 음악 내용을 만드는 요청이면 쓴다.
---

# Ableton 작곡 (compose_* 도구)

## 1. 워크플로

1. `get_session_overview`로 템포, 키(scale), 트랙과 클립을 본다.
2. 템포와 키를 정한다. 키를 세트에 쓰면(`set_session_state tempo root_note scale_name`) `compose_*`가 `key` 없이 세트 키를 따른다. 키 변경과 `compose_*`를 같은 batch에 넣을 때는 `compose_*`에 `key`를 직접 준다(노트는 batch를 보내기 전에 만들어진다).
3. 트랙·클립 생성과 작곡은 **batch 하나**로 보낸다. 순서는 `create_track` → `create_session_clip track="$N.path"` → `compose_* clip="$M.path"`이다. batch 하나가 undo 한 단계라서 Cmd+Z 한 번에 모두 돌아간다. 템포 변경은 별도 요청이라 undo가 따로 된다.
4. `get_clip`(note_count) 또는 `get_notes`로 결과를 확인한다.
5. 사용자가 결과를 미리 보고 싶어 하면 `commit=false`(기본)로 preview를 먼저 보여 준다.
6. 곡 구조는 Session 클립을 만든 뒤 `arrange_sections`로 Arrangement에 깐다. Session 클립을 실행한 적이 있으면 그 트랙은 Arrangement를 재생하지 않는다(결과의 `arrangement_overridden`). 듣기 전에 `set_session_state back_to_arrangement=true`를 부른다(`arrange-song` 5단계).
7. 고칠 때는 `transform_notes`를 쓴다(조옮김, 퀀타이즈, 스윙, 휴먼라이즈, 벨로시티, 스케일 맞춤). 요청 하나가 undo 한 단계다.

**악기:** compose 도구는 MIDI 노트만 만든다. 소리가 나려면 악기를 싣는다. 절차와 레시피는 `ableton-sound-design` 스킬에 있다.

## 2. 도구 요약

| 도구 | 핵심 파라미터 |
|---|---|
| `compose_chords` | `chords`(기호 "Am7"·"G7/B" 또는 로마 숫자 "ii7"·"V7"), `beats_per_chord`, `voicing` close/open/drop2/shell/spread, `low`/`high`, `voice_leading`, `pattern`(컴핑 그리드) |
| `compose_drums` | `pattern` {파트: 그리드}, `steps_per_beat`, `length_beats`, `swing` |
| `compose_bass` | `chords`, `pattern` root/root_fifth/octave/pump 또는 `rhythm`(차수 그리드), `low` |
| `compose_melody` | `chords`(선택), `length_beats`, `rhythm`, `low`/`high`, `max_leap`, `seed` |
| `transform_notes` | `clip`, `transpose`, `quantize`("1/16"), `swing`, `humanize_timing`/`humanize_velocity`, `velocity_mul`, `fit_to_scale`("set") |
| `arrange_sections` | `sections` [{name, bars, clips}], `start_bar`, `fill` |

공통: `key`("A minor", 생략 = 세트 키), `commit`, `clip` 또는 `track`+`slot`(또는 `arrangement_start`), `replace` none/all/range, `humanize` 0~1, `seed`.
batch 안에서는 `compose_*`에 `clip`이 꼭 있어야 한다(`"$N.path"` 가능). `transform_notes`와 `arrange_sections`는 batch에 넣을 수 없다.

## 3. 그리드 문법

- 한 글자가 한 스텝이다. 공백과 `|`는 무시한다(마디 구분용). `steps_per_beat` 4 = 16분음표, 2 = 8분, 3 = 8분 셋잇단, 8 = 32분(하이햇 롤).
- 드럼·코드 글자: `x` 타격(velocity 100), `X` 악센트(120), `o` 고스트(60), `1`~`9` velocity 단계, `.`·`-` 쉼, `_` 앞 음 이음.
- 베이스 `rhythm` 글자: `1`/`x` 루트, `3` `5` `7` 코드톤, `8` 옥타브 위 루트, `2` `4` `6` 스케일 음(key 필요), `.` 쉼, `_` 이음.
- 스윙(0~1)은 짝수 `steps_per_beat`에서 홀수 스텝을 민다. 8분 스윙은 `steps_per_beat=2`로 쓴다.

## 4. 이론 치트시트

- 로마 숫자는 대소문자로 3도가 정해진다. 대문자는 장, 소문자는 단이다. `V7`은 속7, `v7`은 m7이다. 감화음은 `vii°`(`vii`만 쓰면 단3화음), 반감7은 `viiø`/`vii m7b5`다. 숫자만 쓰면 그 키 스케일의 도수다(A minor의 `VII` = G, `VI` = F, `III` = C). b/#은 그 도수를 반음 옮기지만, 스케일이 이미 내린 도수의 b와 이미 올린 도수의 #은 다시 적용하지 않는다. 그래서 A minor에서 `bVII` = `VII` = G, `bVI` = F, `bIII` = C이고, `bII` = Bb, `#vii°` = G#dim이다. b/#이 붙은 숫자는 하모닉·멜로딕 마이너 키에서도 같은 코드이고, 숫자만 쓴 `VII`·`VI`는 그 스케일을 따른다(A harmonic minor의 `VII` = G#). C major에서는 `bVII` = Bb, `bIII` = Eb다. 로마 숫자는 7음 스케일 키에서만 된다.
- 보이싱: 패드·Rhodes는 `close` + `voice_leading`, 재즈 컴핑은 `drop2` 또는 `shell`, 신스 패드는 `spread`.
- 레지스터(Live 60 = C3): 베이스 36~48, 코드 55~79, 멜로디 60~84, 킥 36(C1)·스네어 38·클로즈드햇 42·오픈햇 46. Impulse는 슬롯의 노트가 이 번호와 다르다. C3(60)부터 흰 건반 여덟 개로 본다 [미검증]. `impulse` 문서를 먼저 읽는다.
- 진행 예: 팝 `I V vi IV`, 재즈 `ii7 V7 Imaj7`, 안달루시안 `i VII VI V7`, 시티팝 `Imaj7 vi7 ii7 V7`, 마이너 `i iv v`, 로열로드 `IVmaj7 V7 iii7 vi7`.

## 5. 장르 템플릿

### 로파이 힙합 (90 BPM, 8마디)

키가 Major면 세트 키를 그대로 쓰고, 기본 예시는 F major다. 아래 batch 하나로 만든다.

```
0 create_track kind=midi name="Drums"   1 create_session_clip track="$0.path" slot=0 length_beats=32 name="Drums"
2 create_track kind=midi name="Bass"    3 create_session_clip track="$2.path" slot=0 length_beats=32 name="Bass"
4 create_track kind=midi name="Rhodes"  5 create_session_clip track="$4.path" slot=0 length_beats=32 name="Rhodes"
6 compose_drums clip="$1.path" steps_per_beat=4 length_beats=32 swing=0.3 humanize=0.4 seed=1
    pattern={"kick":"x..x..x.x...x...","snare":"....X.......X..o","hh":"x.x.x.x.x.x.x.x.","oh":"..............x."}
7 compose_bass clip="$3.path" chords=["Imaj7","vi7","ii7","V7"] beats_per_chord=8 rhythm="1......_..8...5." low=36 humanize=0.3 seed=2
8 compose_chords clip="$5.path" chords=["Imaj7","vi7","ii7","V7"] beats_per_chord=8 voicing="close" low=55 high=79
    pattern="x__.x__.x__.x__." gate=0.95 velocity=80 humanize=0.4 seed=3
```

끝나면 `get_clip` 세 번으로 note_count를 확인한다. 소리가 필요하면 `ableton-sound-design`의 레시피로 악기를 싣는다.

### 하우스 (124 BPM)

- 드럼(spb 4): kick `x...x...x...x...`, clap `....x.......x...`, hh `..x...x...x...x.`, oh `..x...x...x...x.`(오픈햇은 뒷박), swing 0.1.
- 베이스: `rhythm="..1...1...1...1."`(뒷박 펌핑) 또는 `pattern="octave"`, low 36.
- 코드: `vi7 IVmaj7 Imaj7 V`, `voicing="spread"`, `pattern="..x...x...x...x."`(뒷박 스탭), gate 0.4.

### 붐뱁 (92 BPM)

- 드럼: kick `x......x..x.....`, snare `....X.......X...`, hh `x.x.x.x.x.x.x.x.`, swing 0.5, humanize 0.5.
- 베이스: `rhythm="1.......5..1...."`. 코드: `i7 iv7`, `voicing="shell"`.

### 트랩 (140 BPM)

- 드럼(`steps_per_beat=8`, 마디당 32스텝): kick `x...............x.......x.......`, snare `................X...............`, hh는 `x.x.x.x.x.x.x.x.xxxxx.x.x.x.x.x.`(롤 포함).
- 808 베이스: `pattern="root"`, low 36, gate 1.0. 코드: `i VI III VII`, `voicing="spread"`, low 60.

### 보사노바 (130 BPM)

- 드럼: rim `x..x..x...x..x..`, kick `x..x....x..x....`, hh `x.x.x.x.x.x.x.x.`.
- 베이스: `rhythm="1..5....1..5...."`. 코드: `Imaj7 ii7 V7 Imaj7`, `voicing="drop2"`, `pattern="x..x..x...x..x.."`.

### 팝 발라드 (72 BPM)

- 드럼: kick `x.......x.x.....`, snare `....x.......x...`, hh `x.x.x.x.x.x.x.x.`.
- 베이스: `pattern="root_fifth"`. 코드: `I V vi IV`, `voicing="close"`, `pattern` 없이 코드당 한 번(패드).

## 6. 규칙

- humanize는 한 번만 한다. 생성할 때 `humanize`를 줬으면 `transform_notes`로 또 하지 않는다.
- 노트는 요청 하나에 4096개까지다.
- 기존 클립에 쓸 때는 `replace`를 분명히 정한다. `all`은 클립의 노트를 모두 지우고, `range`는 새 노트 범위만 지운다.
- `arrange_sections`는 겹치는 Arrangement 클립을 덮어쓴다. 기존 Arrangement가 있으면 먼저 사용자에게 묻는다.
- 결과가 마음에 들지 않으면 같은 도구를 `seed`만 바꿔 다시 부르거나, 사용자가 원할 때 `transport undo`로 되돌린다.
