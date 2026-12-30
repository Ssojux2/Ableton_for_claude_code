# Phase 2 상세 설계 — 작곡·편곡

작성: fable-planner, 2026-10-22. 구현: Opus 5.5(high). 기준: `docs/PLAN.md` Phase 2, `docs/design/phase-1.md`, `docs/design/phase-1-undo.md`, `docs/api-findings.md`, 현재 코드(bridge 0.2.1, MCP 도구 32개).
개정 2026-12-29(fable-planner): 로마 숫자의 b/# 해석을 바꿨다. 전 규칙(스케일 도수 + 변화표)은 마이너 키에서 `bVII`·`bVI`·`bIII`를 반음 낮게 냈다(A minor에서 F#·E·B). 호출자가 LLM이라 이 표기는 계속 들어온다. 새 규칙은 2.3.1절, 고칠 파일·확정 문구·테스트는 12절이다. 3.2절 `compose_chords` docstring, 7절 진행 예, 8.1절 테스트 목록도 여기에 맞췄다.
산출물: (1) MCP 서버 안의 순수 Python `theory/` 패키지, (2) compose·transform·arrange MCP 도구 6개(합계 38개), (3) `batch` 안에서 compose 도구를 펼치는 확장, (4) `.claude/skills/ableton-compose/SKILL.md`, (5) 단위 테스트·도구 테스트·`scripts/smoke_compose.py`.

용어는 Phase 1과 같다. note dict = `{"pitch","start","duration","velocity"}`(+선택 필드), 시간은 beats, MIDI 60 = C3.

## 0. 핵심 결정

1. **Remote Script는 바꾸지 않는다.** 생성·변형은 전부 MCP 서버에서 하고, Live에는 기존 `notes.add`/`notes.modify`/`clips.create_*`/`clips.duplicate_to_arrangement`/`batch`/`lom.get`만 보낸다. 그래서 undo 의미("쓰기 요청 하나 = undo 한 단계")와 batch 규칙이 그대로다. `BRIDGE_VERSION`은 올리지 않는다.
2. **`theory/`는 Live도 `mcp`도 모르는 순수 모듈**이다(`ableton_cc.theory`는 표준 라이브러리만 import). 입력·출력은 note dict 목록이라 `add_notes`의 `Note` 모델과 바로 맞는다. 모든 난수는 `random.Random(seed)`로 만들어 같은 seed면 같은 결과다.
3. **도구는 6개만 만든다.** `compose_chords`, `compose_drums`, `compose_bass`, `compose_melody`(생성: preview/commit), `transform_notes`(읽기-수정-쓰기), `arrange_sections`(Session 클립 → Arrangement 배치). 위 네 생성 도구는 `batch` 안에서 쓸 수 있고(5절), 뒤 둘은 요청을 여러 번 보내야 하므로 batch 불가다.
4. **commit은 요청 하나다.** 기존 클립에 쓰면 `notes.add` 한 번, 클립을 새로 만들면 bridge `batch([clips.create_*, notes.add "$0.path"])` 한 번. 어느 쪽이든 undo 한 단계다. `transform_notes`는 `notes.get`(읽기, bracket 없음) 뒤 `notes.modify` 한 번이라 역시 undo 한 단계다.
5. **세트의 키는 `lom.get live_set props=[root_note, scale_name, scale_intervals]` 한 번으로 읽는다.** `scale_intervals`로 Key를 만들기 때문에 Live의 스케일 이름 문자열을 몰라도 된다. 우리 스케일 표는 사용자가 `key`를 문자열로 줄 때만 쓴다.
6. **Phase 2에서 하지 않는 것:** 악기·장치 로드(Phase 3), locator/cue point(`set_or_delete_cue`는 `current_song_time` setter가 다음 tick에 적용되는 문제가 있어 별도 설계 필요. Phase 4 후보), `Clip.quantize`/`duplicate_loop`/`duplicate_region`(서버 쪽 양자화·반복 생성으로 대체. `lom_call` 허용 목록에는 남겨 둔다), take lane 전용 도구(`lom_call live_set tracks N create_take_lane`로 충분), 오디오 클립.

## 1. 파일 배치

```
mcp_server/src/ableton_cc/theory/
  __init__.py      공개 API 재수출(아래 2절 함수들)
  pitch.py         NOTE_NAMES, parse_pitch, pitch_name, pitch_class
  scales.py        SCALES, SCALE_ALIASES, Key, parse_key, key_from_intervals
  chords.py        QUALITIES, QUALITY_ALIASES, Chord, parse_chord, chord_from_roman, parse_chord_or_roman
  voicing.py       voice, voice_progression
  rhythm.py        parse_grid, grid_hits, GM_DRUMS, resolve_drum, apply_swing
  generators.py    chord_notes, drum_notes, bass_notes, melody_notes, BASS_PRESETS
  transform.py     transpose, quantize, parse_grid_value, swing, humanize, scale_velocity, fit_to_scale
mcp_server/src/ableton_cc/tools/
  _common.py       ToolSpec에 composite=False 추가; KeyStr, GridStr 타입
  compose.py       compose_chords / compose_drums / compose_bass / compose_melody / transform_notes,
                   generate(tool, params, key_reader) 와 expand_for_batch(ctx, tool, params)
  arrange.py       arrange_sections
  batch.py         build_ops(ctx, ops): composite 도구를 notes.add로 펼침
  __init__.py      TOOLS에 6개 추가, register_all에 compose·arrange 추가
mcp_server/tests/  test_theory_pitch_scales.py, test_theory_chords_voicing.py, test_theory_rhythm_generators.py,
                   test_theory_transform.py, test_compose_tools.py, test_arrange_tool.py (+ test_tools.py 수정)
scripts/smoke_compose.py   Live 확인(8절)
.claude/skills/ableton-compose/SKILL.md
CLAUDE.md          조작 규칙 7번 한 줄 추가(7절)
```

## 2. `theory/` 인터페이스와 규칙

### 2.1 pitch.py

- `parse_pitch("C3") -> 60`. 문법 `^([A-G])(#|b)?(-?\d+)$`, 값 = `(octave + 2) * 12 + pc`(`C-2`=0, `G8`=127). 범위 밖이면 `ValueError`. 정수 입력은 그대로 통과(0~127 검사).
- `pitch_name(60) -> "C3"`(샤프 표기만: `NOTE_NAMES = C C# D D# E F F# G G# A A# B`). `pitch_class("Bb") -> 10`.

### 2.2 scales.py

- `SCALES: dict[str, tuple[int, ...]]`. 키는 Live 12의 스케일 이름 문자열 그대로([미검증] 문자열 일치. smoke 2단계가 전수 확인): `Major (0,2,4,5,7,9,11)`, `Minor (0,2,3,5,7,8,10)`, `Dorian (0,2,3,5,7,9,10)`, `Mixolydian (0,2,4,5,7,9,10)`, `Lydian (0,2,4,6,7,9,11)`, `Phrygian (0,1,3,5,7,8,10)`, `Locrian (0,1,3,5,6,8,10)`, `Whole Tone (0,2,4,6,8,10)`, `Half-whole Dim. (0,1,3,4,6,7,9,10)`, `Whole-half Dim. (0,2,3,5,6,8,9,11)`, `Minor Blues (0,3,5,6,7,10)`, `Minor Pentatonic (0,3,5,7,10)`, `Major Pentatonic (0,2,4,7,9)`, `Harmonic Minor (0,2,3,5,7,8,11)`, `Harmonic Major (0,2,4,5,7,8,11)`, `Dorian #4 (0,2,3,6,7,9,10)`, `Phrygian Dominant (0,1,4,5,7,8,10)`, `Melodic Minor (0,2,3,5,7,9,11)`, `Lydian Augmented (0,2,4,6,8,9,11)`, `Lydian Dominant (0,2,4,6,7,9,10)`, `Super Locrian (0,1,3,4,6,8,10)`, `Hungarian Minor (0,2,3,6,7,8,11)`, `Hirajoshi (0,2,3,7,8)`, `In-Sen (0,1,5,7,10)`, `Iwato (0,1,5,6,10)`, `Kumoi (0,2,3,7,9)`.
- `SCALE_ALIASES`: `ionian→Major`, `aeolian/natural minor/min/m→Minor`, `maj→Major`, `blues→Minor Blues`, `pentatonic→Major Pentatonic`, `minor pentatonic`, `major pentatonic`. 비교는 소문자·공백 정규화(`-`,`_`→공백).
- `@dataclass(frozen=True) Key(root: int, intervals: tuple[int, ...], name: str)`. 메서드: `pitch_classes()`, `contains(pitch)`, `pitches(low, high) -> list[int]`(오름차순), `degree_pitch_class(degree 1..n)`, `snap(pitch, direction="nearest"|"up"|"down")`(nearest에서 거리가 같으면 아래), `is_heptatonic`.
- `parse_key(text)`: 문법 `<root>( ?<scale words>)?`. `"C"`→C Major, `"Am"`·`"A minor"`→A Minor, `"F# Dorian"`, `"Bb minor pentatonic"`. 모르는 스케일 이름은 `ValueError("unknown scale 'x'; known: ...")`.
- `key_from_intervals(root, intervals, name)`: Live에서 읽은 값으로 Key를 만든다(이름은 표시용).

### 2.3 chords.py

- `QUALITIES`(코드 기호 접미 → 루트 기준 반음 간격): `"" (0,4,7)`, `m (0,3,7)`, `dim (0,3,6)`, `aug (0,4,8)`, `sus2 (0,2,7)`, `sus4 (0,5,7)`, `5 (0,7)`, `6 (0,4,7,9)`, `m6 (0,3,7,9)`, `7 (0,4,7,10)`, `maj7 (0,4,7,11)`, `m7 (0,3,7,10)`, `mmaj7 (0,3,7,11)`, `dim7 (0,3,6,9)`, `m7b5 (0,3,6,10)`, `7sus4 (0,5,7,10)`, `aug7 (0,4,8,10)`, `9 (0,4,7,10,14)`, `maj9 (0,4,7,11,14)`, `m9 (0,3,7,10,14)`, `add9 (0,4,7,14)`, `madd9 (0,3,7,14)`, `6/9 (0,4,7,9,14)`, `11 (0,4,7,10,14,17)`, `m11 (0,3,7,10,14,17)`, `13 (0,4,7,10,14,21)`, `7b9 (0,4,7,10,13)`, `7#9 (0,4,7,10,15)`, `7#11 (0,4,7,10,18)`, `maj7#11 (0,4,7,11,18)`.
- `QUALITY_ALIASES`: `M7/Δ/Δ7→maj7`, `-→m`, `min→m`, `°→dim`, `°7→dim7`, `ø/ø7→m7b5`, `+→aug`, `dom7→7`, `M9→maj9`, `-7→m7`.
- `@dataclass(frozen=True) Chord(root: int, intervals: tuple[int, ...], symbol: str, bass: int | None = None)`. `pitch_classes()`, `third()`/`fifth()`/`seventh()`(없으면 None. `seventh`는 간격 10·11 중 있는 것, 간격에 6과 9가 함께 있는 dim7이면 9).
- `parse_chord("G7/B")`: 정규식 `^([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?$`, 접미는 alias 정규화 뒤 `QUALITIES` 조회. 모르면 `ValueError("unknown chord quality 'foo' in 'Cfoo'")`.
- `chord_from_roman("V7", key)`: 정규식 `^(b|#)?(vii|vi|iv|v|iii|ii|i)(.*)$`(대소문자 무시로 매칭하되 원문의 대소문자로 3도 결정). 7음 스케일이 아니면 `ValueError("roman numerals need a 7-note scale")`. 루트 pc = `(key.root + iv) % 12`이고 `iv`는 2.3.1절 규칙으로 구한다(2026-12-29 개정. 전에는 `key.intervals[degree-1] + accidental`). 품질 = (대소문자, 접미) 표: 대문자+`""`→`""`, 소문자+`""`→`m`, 대문자+`7`→`7`, 소문자+`7`→`m7`, 대문자+`maj7`→`maj7`, 소문자+`maj7`→`mmaj7`, `°|dim`→`dim`, `°7|dim7`→`dim7`, `ø|ø7|m7b5`→`m7b5`, `+|aug`→`aug`, 대문자+`6`→`6`, 소문자+`6`→`m6`, 대문자+`9`→`9`, 소문자+`9`→`m9`, 대문자+`add9`→`add9`, 소문자+`add9`→`madd9`, `sus2|sus4`→그대로, 대문자+`maj9`→`maj9`. 그 밖의 접미는 `ValueError`. 주의: `vii`만 쓰면 단3화음이고 감3화음은 `vii°`로 써야 한다(스킬에 적는다). 소문자 v+`7`은 m7, 대문자 `V7`은 속7이다. 자연단조의 `V`는 대문자이므로 장3화음(A minor의 `V7` = E7)이다.
- `parse_chord_or_roman(text, key | None)`: 첫 글자가 `b/#/i/I/v/V`로 시작하고 로마 숫자 정규식에 맞으면 로마 숫자, 아니면 기호. 로마 숫자인데 key가 None이면 `ValueError("roman numeral 'ii7' needs a key")`.

#### 2.3.1 로마 숫자 루트 규칙 (2026-12-29 개정)

한 줄 요약: 숫자만 쓰면 키 스케일의 도수다. b/#은 그 도수를 반음 옮기되, **스케일이 그 도수를 이미 내렸으면 b를, 이미 올렸으면 #을 다시 적용하지 않는다.** "내렸다"는 메이저 스케일과 비교하고(팝·재즈 표기 `bVII`), "올렸다"는 단3도 키면 자연단조, 아니면 메이저와 비교한다(클래식 표기 `#vi°`, `#vii°`).

```
d   = degree - 1
s   = key.intervals[d]
MAJ = SCALES["Major"]   # (0,2,4,5,7,9,11)
MIN = SCALES["Minor"]   # (0,2,3,5,7,8,10)

변화표 없음:  iv = s
"b":          iv = s - 1  if s >= MAJ[d]  else s
"#":          ref = (MIN if key.intervals[2] == 3 else MAJ)[d]
              iv = s + 1  if s <= ref     else s
root = (key.root + iv) % 12
```

- 판단은 `key.intervals`만 본다(스케일 이름을 보지 않는다). Live에서 읽은 키는 `key_from_intervals`로 오므로 이름이 `SCALES`에 없을 수 있다.
- `SCALES`의 7음 스케일 16개는 모두 메이저와 도수별 차이가 ±1 이내다. 차이가 2 이상인 사용자 스케일도 위 비교식 그대로 처리한다(이미 내린 도수의 b, 이미 올린 도수의 #은 `iv = s`).
- Major 키는 모든 도수에서 `s == MAJ[d]`이므로 `b` = `s - 1`, `#` = `s + 1`로 전과 같다.
- 품질(3도·7도)은 그대로 대소문자와 접미가 정한다. 변화표는 루트만 바꾼다. `Chord.symbol`도 그대로 `NOTE_NAMES[root] + quality`다(Bb는 `"A#"`).

기대 루트(테스트로 고정. 칸은 `음이름 pc`. 식이 기준이고, 표와 다르게 나오면 구현을 고치지 말고 planner에게 알린다):

| key | bII | bIII | bV | bVI | bVII | #IV | #vi° | #vii° |
|---|---|---|---|---|---|---|---|---|
| C major | Db 1 | Eb 3 | Gb 6 | Ab 8 | Bb 10 | F# 6 | (A# 10) | (C 0) |
| A minor | Bb 10 | C 0 | Eb 3 | F 5 | G 7 | D# 3 | F# 6 | G# 8 |
| A harmonic minor | Bb 10 | C 0 | Eb 3 | F 5 | G 7 | D# 3 | F# 6 | G# 8 |
| A melodic minor | Bb 10 | C 0 | Eb 3 | F 5 | G 7 | D# 3 | F# 6 | G# 8 |
| D Dorian | Eb 3 | F 5 | Ab 8 | Bb 10 | C 0 | G# 8 | B 11 | C# 1 |
| E Phrygian | F 5 | G 7 | Bb 10 | C 0 | D 2 | A# 10 | C# 1 | D# 3 |
| F Lydian | Gb 6 | Ab 8 | B 11 | Db 1 | Eb 3 | B 11 | (D# 3) | (F 5) |
| G Mixolydian | Ab 8 | Bb 10 | Db 1 | Eb 3 | F 5 | C# 1 | (F 5) | F# 6 |

- 괄호 칸은 음악적으로 쓰지 않는 표기다(메이저 위치의 6·7도에 #). 전 규칙과 같은 값이며 "장3도 키는 안 바뀐다"는 확인용으로만 고정한다.
- 변화표 없는 숫자: A minor `III` = C 0, `VI` = F 5, `VII` = G 7. A harmonic minor `VII` = G# 8(`bVII` = G 7과 다르다), `vii°` = G# 8. A melodic minor `VI` = F# 6, `VII` = G# 8.
- 추가 고정 값: E Locrian `bV` = Bb 10, `bII` = F 5. C Lydian `#IV` = F# 6. E Phrygian `#II` = F# 6. F Lydian `bIV` = Bb 10. C Lydian Augmented `bV` = G 7, `#V` = G# 8.
- 품질 확인: A minor `bVII7` → 루트 7 `(0,4,7,10)`, `bvii` → 루트 7 `(0,3,7)`, `#vii°7` → 루트 8 `(0,3,6,9)`, `bIIImaj7` → 루트 0 `(0,4,7,11)`, `bVII`의 symbol = `"G"`.

선택한 해석(모호한 경우):

1. **`#`의 기준을 단3도 키에서 자연단조로 둔 것.** 메이저 기준으로만 하면 A harmonic minor의 `#vii°`가 으뜸음(A)이 되고 A melodic minor·D Dorian의 `#vi°`도 한 음 위로 간다. 자연단조 기준이면 세 마이너 스케일에서 변화표 붙은 숫자가 모두 같은 코드가 된다(표의 A 세 줄). D Dorian `#vi°` = B는 Dorian의 6도 그대로다.
2. **스케일이 올린 도수의 b**(Lydian 계열 `bIV`, Lydian Augmented `bV`): "키 도수에서 반음 아래" = 제자리 도수로 읽었다(F Lydian `bIV` = Bb, 메이저 기준 `maj - 1`이면 A). 쓰는 사람이 거의 없는 표기다.
3. **스케일이 내린 도수의 #**(Phrygian `#II`, 마이너 `#III`): 같은 원칙으로 제자리 도수다(E Phrygian `#II` = F#).
4. **범위 밖(바꾸지 않음):** 변화표 없는 `vii°`는 스케일 도수라서 A minor에서 G dim이다. 이끎음 감화음(G#dim)은 `#vii°`로 쓰거나 키를 harmonic minor로 준다. 스킬 문장에 `#vii°`를 적어 둔다.

### 2.4 voicing.py

- `voice(chord, style="close", inversion=0, low=55, high=79) -> list[int]`(오름차순). 단계: (1) `root_pitch = low + (chord.root - low) % 12`, close = `[root_pitch + i for i in intervals]`; (2) `inversion k`(k mod n): 가장 낮은 k개를 +12; (3) style 변형: `close` 그대로; `drop2` 위에서 둘째 음 −12; `open` 3음이면 가운데 음 +12, 4음 이상이면 위에서 둘째·넷째 음 −12; `shell` 루트·3도(sus면 2/4도)·7도만(7도가 없으면 루트·3도·5도); `spread` 루트는 `root_pitch`, 나머지는 `intervals[1:]`의 close 보이싱을 가장 낮은 음이 `root_pitch + 7` 이상이 되게 놓는다; (4) 레지스터 맞춤: `k ∈ {-24,-12,0,12,24}` 중 모든 음이 `[low, high]` 안에 드는 가장 작은 |k|를 고르고(동률이면 음수 우선), 없으면 `min ≥ low`인 것 중 `max`가 가장 작은 k. (5) `chord.bass`가 있고 style이 shell이 아니면 `bass_pitch = low + (bass - low) % 12`를 맨 아래에 두고 나머지는 `low = bass_pitch + 1`로 (1)~(4)를 다시 계산한다.
- `voice_progression(chords, style, inversion, low, high, voice_leading=True) -> list[list[int]]`. 첫 코드는 `voice(..., inversion)`. 다음 코드마다 후보 = 모든 inversion(0..n−1)의 `voice` 결과와 그것을 +12씩 올려도 `high` 안에 드는 것들. 비용 = 두 보이싱의 음 수가 같으면 정렬 후 자리별 `|a_i − b_i|` 합, 다르면 후보 각 음에서 이전 보이싱의 가장 가까운 음까지 거리 합. 최소 비용, 동률이면 inversion 작은 것, 그다음 낮은 보이싱. `voice_leading=False`면 모든 코드에 같은 inversion을 쓴다.
- 확정 테스트 값(low=60, high=79, close, voice_leading): `C F G C` → `[[60,64,67],[60,65,69],[62,67,71],[64,67,72]]`. `voice(Cmaj7, "drop2", low=48, high=72)` → `[55,60,64,71]`. `voice(Cmaj7, "open", 48, 72)` → `[48,55,64,71]`. `voice(Am7, "shell", low=48)` → `[57,60,67]`. `voice(C, "open", low=60)` → `[60,67,76]`. `voice(Cmaj7, "spread", 36, 72)` → `[36,52,55,59]`. `voice(C, "close", inversion=1, low=60)` → `[64,67,72]`.

### 2.5 rhythm.py — 그리드 문자열 문법(확정)

- 한 글자 = 한 스텝. 공백과 `|`는 무시한다(마디 구분용). `steps_per_beat`(1~12, 기본 4 = 16분음표; 3 = 8분 셋잇단; 2 = 8분; 1 = 4분). 스텝 길이 = `1 / steps_per_beat` beats.
- 드럼·코드 패턴 글자: `x` 타격 velocity 100, `X` 악센트 120, `o` 고스트 60, `1`~`9` velocity `round(n * 127 / 9)`, `.`·`-` 쉼, `_` 이음(앞 타격의 길이를 한 스텝 늘림. 앞에 타격이 없으면 쉼). 그 밖의 글자는 `ValueError("bad grid char '?' at step 3")`.
- 베이스 패턴 글자: `1`·`x` 루트, `3`·`5`·`7` 코드의 3·5·7도(7도가 없는 코드의 `7`은 단7도), `8` 루트+12, `2`·`4`·`6` 코드 루트 기준 키 스케일의 2·4·6도(키가 없으면 `ValueError`), `.`·`-`·`_` 위와 같음. 베이스는 velocity를 파라미터로 준다.
- `parse_grid(text, mode="hit"|"bass") -> list[tuple[int, str]]`(스텝 인덱스, 토큰), `grid_hits(tokens, steps_per_beat, gate, length_beats=None) -> list[(start, duration, token, velocity)]`: 길이 = `gate × step_len × (1 + 이음 수)`. `length_beats`를 주면 패턴을 반복하거나 잘라서 채운다(패턴 길이가 `length_beats`의 약수가 아니어도 잘라서 채운다).
- `apply_swing(hits, swing, steps_per_beat)`: `steps_per_beat`가 짝수일 때 홀수 스텝(인덱스 % 2 == 1)의 start를 `swing × step_len / 3`만큼 뒤로 민다(0 = 정박, 1 = 완전 셋잇단). 홀수 `steps_per_beat`면 무시. 8분 스윙을 원하면 `steps_per_beat=2`로 쓴다(스킬에 적는다).
- `GM_DRUMS`(이름 → 노트. Live 표기로 36 = C1 = Drum Rack 기본 첫 패드): `kick/bd 36`, `kick2 35`, `snare/sd 38`, `snare2 40`, `rim 37`, `clap/cp 39`, `hh/ch/hat 42`, `ph 44`, `oh 46`, `tom_lo 41`, `tom_mid 45`, `tom_hi 48`, `crash 49`, `crash2 57`, `ride 51`, `ride_bell 53`, `china 52`, `splash 55`, `cowbell 56`, `tamb 54`, `shaker 70`, `cabasa 69`, `clave 75`, `conga_hi 62`, `conga_lo 64`, `bongo_hi 60`, `bongo_lo 61`. `resolve_drum(key)`: 이름(소문자 비교), 정수, 또는 음이름(`"C1"`)을 받는다.

### 2.6 generators.py — 모두 note dict 목록을 돌려준다

- `chord_notes(chords: list[Chord], durations: list[float], voicings: list[list[int]], pattern: str | None, steps_per_beat, gate, velocity) -> notes`. pattern이 None이면 코드마다 `duration × gate` 길이의 노트 하나씩(모든 성부). 있으면 코드 구간마다 `grid_hits(pattern, length_beats=duration)`의 타격 자리에 보이싱 전체를 넣고 velocity는 그리드 글자값(`x`=100)에 `velocity/100`을 곱한다.
- `drum_notes(parts: dict[str, str], steps_per_beat, length_beats, swing, gate=0.5, velocity_scale=1.0) -> notes`. 파트마다 `resolve_drum`; 파트 길이가 다르면 가장 긴 파트 길이에 맞춰 반복(약수가 아니면 `ValueError`); `length_beats`가 있으면 그 길이로 반복·절단. 결과는 `(start, pitch)`로 정렬.
- `BASS_PRESETS(steps_per_beat, duration) -> str`: `root` = `"1" + "_"*(n-1)`; `root_fifth` = 박마다 `1`과 `5` 번갈아(`"1___5___1___5___"`); `octave` = 8분마다 `1`,`8` 번갈아(`"1.8.1.8."` 꼴); `pump` = 8분마다 `1`. n = 코드 길이의 스텝 수.
- `bass_notes(chords, durations, key | None, rhythm: str, steps_per_beat, low=36, gate=0.9, velocity=100, swing) -> notes`. 코드마다 `root_pitch = low + (root - low) % 12`; 토큰별 음 = 2.5절 규칙. 확정 값: `["Am7","Dm7"]`, rhythm `"1...5...8...5..."`, spb 4, low 36, gate 0.9 → 시작 `0,1,2,3` 음 `45,52,57,52`, 시작 `4,5,6,7` 음 `38,45,50,45`, 길이 0.225.
- `melody_notes(key, chords | None, durations | None, rhythm, steps_per_beat, length_beats, low=60, high=84, max_leap=7, seed=0, start_pitch=None, swing) -> notes`(결정적). 타격 순서대로: 후보 = 그 시점에 코드가 있고 정박(start가 정수)이면 코드 톤(스케일 밖이어도) 중 `[low, high]`의 음, 아니면 키 스케일 음. `|p − prev| ≤ max_leap`로 거르고, 비면 가장 가까운 후보 하나. prev의 초깃값은 `start_pitch`, 없으면 레지스터 중앙에 가장 가까운 코드 루트(코드가 없으면 키 루트). 가중치 `w = 1 / (1 + |p − prev|)`, `p == prev`면 ×0.5, 직전 도약이 4를 넘었으면 반대 방향으로 2반음 이내인 후보 ×3. `rng.choices(candidates, weights)[0]`. 마지막 타격은 가장 가까운 코드 루트(없으면 5도, 코드가 없으면 키 루트). velocity 정박 100, 비정박 85. `rng = random.Random(seed)`를 함수 첫머리에서 한 번 만든다.

### 2.7 transform.py — 입력 목록을 바꾸지 않고 새 목록을 돌려준다

- `transpose(notes, semitones)`: 결과 pitch가 0~127을 벗어나는 노트가 있으면 `ValueError("transpose +12 would push 3 notes above 127")`.
- `parse_grid_value("1/16") -> 0.25`, `"1/8T" -> 1/3`(T는 ×2/3), `"1/4." -> 1.5`(점은 ×1.5), float·int는 그대로. `quantize(notes, grid, strength=1.0, durations=False)`: `target = floor(start / grid + 0.5) × grid`, `start += (target − start) × strength`; `durations`면 길이도 `max(grid, floor(d / grid + 0.5) × grid)`. 확정 값: `[0.1, 0.9, 1.3]`, grid 0.5 → `[0.0, 1.0, 1.5]`; strength 0.5 → `[0.05, 0.95, 1.4]`.
- `swing(notes, amount, unit=0.25)`: `start / unit`가 홀수 정수(오차 1e-3)인 노트를 `amount × unit / 3` 뒤로.
- `humanize(notes, timing=0.0, velocity=0.0, seed=0)`: 노트 순서대로 `start += rng.uniform(-timing, timing)`(0 미만이면 0), 그다음 `velocity = clamp(round(v + rng.uniform(-velocity, velocity)), 1, 127)`. 노트당 두 번, 이 순서로 뽑는다.
- `scale_velocity(notes, mul=1.0, add=0.0, gamma=1.0, low=1, high=127)`: `v' = clamp(round(((v/127) ** gamma) × 127 × mul + add), low, high)`. 확정 값: 100·mul 0.5 → 50; 64·gamma 2 → 32.
- `fit_to_scale(notes, key, direction="nearest")`: `key.snap`. 확정 값(C Major): 61→60, 63→62, 66→65(동률은 아래).

## 3. compose 도구 (`tools/compose.py`)

공통 파라미터와 동작(네 생성 도구 모두):
- `key: str | None` — `"A minor"` 꼴(2.2). None이면 세트에서 읽는다(0절 5번): `lom.get {"path": "live_set", "props": ["root_note","scale_name","scale_intervals"]}` → `key_from_intervals`. 읽기 실패는 ToolError 그대로.
- `clip: ClipPath | None`, `track: TrackRef | None`, `slot: int | None`, `arrangement_start: Beats | None`, `name: str | None`, `replace: Literal["none","all","range"] = "none"`, `commit: bool = False`, `humanize: float = 0.0`(0~1. timing `0.03 × humanize` beats, velocity `15 × humanize`), `seed: int = 0`.
- **preview**(`commit=False`): bridge에 쓰지 않는다(키 읽기만 할 수 있다). result `{"key": {"root": "A", "scale": "Minor"}, "length_beats", "count", "notes": [...]}` + 도구별 요약(아래). 노트 start/duration은 소수 4자리로 반올림, pitch·velocity는 int.
- **commit**: `clip`이 있으면 `notes.add {clip, notes, replace}` 한 번. 없으면 `track`과 `slot`(Session) 또는 `arrangement_start`(Arrangement) 중 하나가 필수이고, bridge `batch` 한 번: `[{"method": "clips.create_session", "params": {"track", "slot", "length_beats": L, "name"}}, {"method": "notes.add", "params": {"clip": "$0.path", "notes", "replace": "none"}}]`(Arrangement는 `clips.create_arrangement {track, start_beats, length_beats, name}`). `L = ceil(length_beats)`(최소 1.0). 슬롯에 클립이 있으면 bridge가 거부하므로 ToolError 메시지에 "pass clip=<path> with replace='all' to overwrite"를 덧붙인다. result는 preview 요약에서 `notes`를 빼고 `{"clip": path, "written": {"added","removed","note_count"}}`를 더한다. batch 결과에서 `results[1].ok`가 false면 ToolError(클립은 만들어졌고 undo 한 번으로 돌아간다고 적는다).
- 노트 수가 4096을 넘으면 보내기 전에 ToolError. `key`도 `clip`도 없고 `commit=False`인 preview는 세트를 전혀 건드리지 않는다.

| 도구 | 고유 파라미터 | 요약 필드 |
|---|---|---|
| `compose_chords` | `chords: list[str]`(기호·로마 숫자 혼용, 1~64), `beats_per_chord: float = 4.0`, `durations: list[float] \| None`(길이가 chords와 같아야 함), `repeat: int = 1`, `voicing: Literal["close","open","drop2","shell","spread"] = "close"`, `inversion: int = 0`, `low: Pitch = 55`, `high: Pitch = 79`, `voice_leading: bool = True`, `pattern: str \| None`, `steps_per_beat: int = 4`, `gate: float = 0.9`, `velocity: int = 90` | `"chords": [{"symbol","pitches","names","start","duration"}]` |
| `compose_drums` | `pattern: dict[str, str]`(1~16 파트), `steps_per_beat = 4`, `length_beats: float \| None`, `swing: float = 0.0`, `gate: float = 0.5`, `velocity_scale: float = 1.0`, `drum_map: Literal["gm"] = "gm"` | `"parts": {"kick": 36, ...}`, `"steps"` |
| `compose_bass` | `chords`, `beats_per_chord`, `durations`, `repeat`, `pattern: Literal["root","root_fifth","octave","pump"] = "root"`, `rhythm: str \| None`(주면 pattern 무시), `steps_per_beat = 4`, `low: Pitch = 36`, `gate = 0.9`, `velocity: int = 100`, `swing = 0.0` | `"chords": [{"symbol","root_pitch","start","duration"}]` |
| `compose_melody` | `chords: list[str] \| None`, `beats_per_chord`, `durations`, `length_beats: float = 8.0`, `rhythm: str = "x.x.x.x.x.x.x.x."`(마디마다 반복), `steps_per_beat = 4`, `low = 60`, `high = 84`, `max_leap: int = 7`, `start_pitch: Pitch \| None`, `swing = 0.0` | `"range": [min, max]` |

`compose_chords`의 `pattern`은 코드 구간마다 반복되는 2.5절 그리드다(예: 로파이 컴핑 `"x__.x__.x__.x__."`). `humanize`는 생성 뒤 `transform.humanize`를 적용한다(순서: 생성 → swing → humanize).

`transform_notes(clip, pitch_from=0, pitch_to=127, start?, end?, fit_to_scale: str | None, transpose: int | None, quantize: float | str | None, quantize_strength=1.0, quantize_durations=False, swing: float | None, swing_unit: float = 0.25, humanize_timing: float | None, humanize_velocity: float | None, seed=0, velocity_mul: float | None, velocity_add: float | None, velocity_gamma: float | None, preview=False)`:
- 적용 순서 고정: fit_to_scale(`"set"`이면 세트 키) → transpose → quantize → swing → humanize → velocity(mul·add·gamma 한 번에). 아무 변형도 안 주면 ToolError.
- 흐름: `notes.get {clip, pitch_from, pitch_to, start?, end?, limit: 4096}`(`truncated`면 ToolError "more than 4096 notes in range") → theory 적용 → 바뀐 필드만 모아 `notes.modify {clip, notes: [{"id", 바뀐 필드…}]}`. 바뀐 노트가 없으면 보내지 않고 `{"modified": 0}`. `preview=True`면 modify를 보내지 않고 `{"count", "changed", "notes": 적용 후}`를 돌려준다. commit result = modify 결과 + `{"changed_fields": ["pitch","velocity"]}`. transpose 범위 오류는 modify 전에 ToolError(아무것도 안 바뀜).
- undo: 읽기 + 쓰기 한 번 = undo 한 단계. batch 불가(docstring 셋째 줄: `Reads then writes once: one undo step; cannot run inside batch`).

TOOLS 표: `compose_*`는 `ToolSpec("notes.add", composite=True)`(batchable 기본 True), `transform_notes`는 `ToolSpec("notes.modify", composite=True, batchable=False)`, `arrange_sections`는 `ToolSpec("batch", composite=True, batchable=False)`. `composite=True`인 도구는 `call()`을 쓰지 않고 자기 흐름을 돌린다. annotations: 모두 `read_only=False, destructive=False`(`replace="all"`은 `add_notes`와 같은 이유로 ask에 넣지 않는다).

### 3.1 내부 구조 (`compose.py`)

- `generate(tool: str, params: dict, key: Key | None) -> Generated`. `Generated = {"notes": list[dict], "length_beats": float, "summary": dict, "needs_key": bool}`. 순수 함수(bridge 없음). 네 도구의 pydantic 입력을 이미 검증된 dict로 받는다. `needs_key`는 로마 숫자가 있거나 `compose_melody`이거나 베이스 토큰 `2/4/6`이 있을 때 true이며, 그때 `key`가 None이면 호출자가 먼저 `read_key`를 한다(preview에서 쓸데없는 bridge 읽기를 막는다).
- `commit(ctx, tool, params, generated) -> dict`: 3절의 commit 흐름(`notes.add` 하나 또는 `batch` 하나).
- `expand_for_batch(ctx, tool, params, key_cache: dict) -> dict`: 5절. `key_cache`는 `build_ops` 한 번 동안 공유해 키 읽기를 한 번으로 줄인다.
- 네 도구 함수는 모두 `params = {k: v for k, v in locals().items() if k != "ctx"}` → pydantic 모델(`ChordsParams` 등, `extra="forbid"`)로 다시 검증 → `generate` → preview면 반환, commit이면 `commit`.

### 3.2 도구 docstring(확정. 3줄 규칙, 테스트가 줄 수를 센다)

```
compose_chords
  Generate chord notes from symbols ("Am7", "G7/B") or roman numerals ("ii7", "V7", "bVII"; need key) with voicing and voice leading. Romans: plain numerals are the key's scale degrees; b/# shift a degree one semitone unless the scale already has it lowered/raised (A minor: bVII = VII = G, bVI = VI = F, #vii° = G#).
  key "A minor" (omit = set's key); low/high MIDI (60=C3); pattern grid: x=hit X=accent o=ghost 1-9=velocity .=rest _=tie.
  commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip.
compose_drums
  Generate drum notes from step grids per part, e.g. {"kick":"x...x...x...x...","snare":"....x.......x...","hh":"x.x.x.x.x.x.x.x."}.
  Parts: GM names (kick snare hh oh clap rim ride crash tom_lo...) or MIDI numbers (36=C1); steps_per_beat 4=16ths; swing 0-1 on odd steps.
  commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip.
compose_bass
  Generate a bassline that follows chords: pattern root|root_fifth|octave|pump, or a rhythm grid of chord degrees.
  rhythm tokens: 1/x=root 3 5 7=chord tones 8=octave 2 4 6=scale steps .=rest _=tie; low=36 (C1) sets the register.
  commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip.
compose_melody
  Generate a deterministic scale melody (seed) that lands on chord tones on the beat; rhythm grid sets where notes fall.
  key "A minor" (omit = set's key); low/high MIDI (60=C3); max_leap in semitones; same seed = same melody.
  commit=false returns notes only; commit=true writes once (clip, or track+slot / track+arrangement_start): one undo step; batchable with clip.
transform_notes
  Transform a clip's notes in place: fit_to_scale, transpose, quantize, swing, humanize, velocity (applied in that order; give at least one).
  quantize 0.25 or "1/16" ("1/8T" triplet); humanize_timing in beats; fit_to_scale "A minor" or "set"; pitch/time filters narrow the selection.
  preview=true changes nothing. Otherwise reads then writes once: one undo step; cannot run inside batch.
arrange_sections
  Lay out song form in the Arrangement: for each section (name, bars, Session clip paths) copy the clips to fill its bars in order.
  start_bar from 0; beats_per_bar defaults to the set's signature; fill=false places each clip once.
  Overlapping Arrangement clips are overwritten by Live; the whole call is one undo step (undo_steps > 1 only past 64 copies).
```

## 4. `arrange_sections` (`tools/arrange.py`)

- params: `sections: list[Section]`(1~32), `Section = {"name": str, "bars": int ≥ 1, "clips": list[ClipPath]}`(빈 목록 허용 = 쉬는 구간), `start_bar: int = 0`, `fill: bool = True`, `beats_per_bar: float | None`.
- 흐름(요청 수: 읽기 1 + 클립 수 + 쓰기 1): (1) `beats_per_bar`가 None이면 `session.get`의 `signature` → `numerator × 4 / denominator`. (2) 등장하는 클립마다 `clips.get` 한 번: `is_arrangement`면 ToolError("session clips only"), `length`(looping 클립은 루프 길이)를 기억. (3) 구간을 순서대로 놓는다: `section_start = (start_bar + 누적 bars) × beats_per_bar`; 클립마다 `fill`이면 `t = section_start`부터 `t + length ≤ section_end`인 동안 `clips.duplicate_to_arrangement {clip, start_beats: t}` op를 만들고 `t += length`(클립이 구간보다 길면 한 번만 놓고 `warnings`에 적는다), `fill=False`면 한 번. (4) op들을 bridge `batch`(stop_on_error=False) 하나로 보낸다. 64개를 넘으면 64개씩 나눠 보내고 `undo_steps`에 batch 수를 적는다(256 초과는 ToolError). (5) 결과의 각 `clip_summary.start_time`·`length`가 기대와 1e-3 이상 다르면 `warnings`에 적는다.
- result: `{"beats_per_bar", "sections": [{"name","start_beats","length_beats","placed": n}], "ops": n, "failed": n, "undo_steps": 1, "warnings": [...]}`.
- 주의 사항(docstring 3행): `Overlapping Arrangement clips are overwritten by Live; whole call = one undo step (undo_steps>1 only past 64 copies)`.
- 생성한 자료를 Arrangement에 바로 넣고 싶으면 `compose_* arrangement_start=`를 쓰고, 곡 구조는 Session 클립을 만든 뒤 이 도구로 배치한다(스킬 워크플로).

## 5. `batch` 확장

- `build_ops(ctx, ops)`로 시그니처를 바꾼다. op의 도구가 `composite`이고 `batchable`이면 `compose.expand_for_batch(ctx, tool, params)`를 불러 **같은 자리**에 `{"method": "notes.add", "params": {"clip": params["clip"], "notes": 생성 결과, "replace": params.get("replace","none")}}`를 넣는다(op 수가 변하지 않으므로 `$N` 참조가 어긋나지 않는다). `clip`은 필수이며 `"$N.path"`여도 된다(생성에 클립이 필요 없다). `clip`이 없거나 `track/slot/arrangement_start`를 주면 ToolError `ops[i]: inside batch compose_* needs clip (use "$N.path" of a create_*_clip op); nothing was run`. `commit`은 무시(항상 쓴다). `key`가 None인 compose op가 하나라도 있으면 batch를 보내기 전에 키 읽기를 **한 번만** 한다.
- 결과 라벨은 지금처럼 `results[i].tool = "compose_drums"`. 서버가 `results[i]["generated"] = count`를 덧붙인다.
- `transform_notes`·`arrange_sections`는 `batchable=False`라 기존 검사에서 거부된다.

## 6. 공통 변경

- `_common.py`: `ToolSpec.composite: bool = False`. `KeyStr = Annotated[str, Field(description="e.g. 'A minor', 'F# Dorian', 'C'")]`, `GridStr = Annotated[str, Field(description="step grid, e.g. 'x...x...x...x...'")]`. `read_key(ctx, key: str | None) -> Key`(None이면 `lom.get`).
- `theory`의 `ValueError`는 도구 경계에서 `ToolError(str(e))`로 바꾼다(`compose.py`의 `_guard` 헬퍼). pydantic 범위 검사(1~64 코드, steps_per_beat 1~12, gate 0.05~1.0, swing 0~1, humanize 0~1, velocity 1~127, low < high)는 bridge에 가기 전에 한다.
- `bridge_client.TIMEOUTS`는 그대로(`batch` 35초면 복제 64개도 충분. smoke 5단계에서 확인).

## 7. 스킬·문서

`.claude/skills/ableton-compose/SKILL.md`(frontmatter `name: ableton-compose`, `description: Ableton Live에서 코드·드럼·베이스·멜로디를 compose_* 도구로 만들고 Arrangement에 배치하는 절차와 장르 템플릿`), 150줄 이내, 절 구성:
1. **워크플로**: `get_session_overview` → 템포·키 정하기(`set_session_state tempo root_note scale_name`; 키를 세트에 쓰면 compose가 `key` 없이 따라간다) → 트랙·클립 만들기와 compose를 **batch 하나**로(`create_track` → `create_session_clip "$N.path"` → `compose_* clip="$M.path"`) → `get_clip`/`get_notes`로 확인 → 사용자가 미심쩍어하면 commit 전에 preview를 보여 준다 → 곡 구조는 `arrange_sections`. undo는 요청 단위라는 점을 다시 적는다.
2. **도구 요약표**: 6개 도구의 핵심 파라미터 한 줄씩.
3. **그리드 문법**: 2.5절 글자 표, `steps_per_beat`와 스윙 관계, 베이스 토큰.
4. **이론 치트시트**: 코드 기호·로마 숫자 규칙(`vii°`, 대문자 `V7`, b/# 규칙은 2.3.1절이고 문장은 12.1절 3번), 보이싱 고르기(패드·Rhodes = close/voice_leading, 재즈 = drop2/shell, 신스 = spread), 레지스터 표(베이스 36~48, 코드 55~79, 멜로디 60~84, Live 60 = C3), 장르별 진행 6개(`I V vi IV`, `ii7 V7 Imaj7`, `i VII VI V7`, `Imaj7 vi7 ii7 V7`, `i iv v`, `IVmaj7 V7 iii7 vi7`). 마이너 진행은 변화표 없이 적는다(`i bVII bVI V7`도 2.3.1절 규칙에서 같은 코드다).
5. **장르 템플릿**(각각 BPM, 드럼 `pattern` dict, 베이스 `pattern`/`rhythm`, 코드 진행·보이싱, swing·humanize 값): 로파이 힙합(90, swing 0.3, humanize 0.4, 코드 `shell` 또는 close+`pattern="x__.x__.x__.x__."`), 하우스(124, 4온더플로어·오픈햇 뒷박), 붐뱁(92), 트랩(140, 하이햇 롤 `steps_per_beat=8`), 보사노바(130, `"x..x..x...x.x..."`류), 팝 발라드(72).
6. **규칙**: 악기 로드는 Phase 3까지 사용자가 한다(MIDI 트랙에 노트만 넣는다고 먼저 말한다); humanize는 한 번만; 노트 4096 한도; 기존 클립에 쓸 때 `replace`를 분명히 정한다; Arrangement 덮어쓰기 주의.

### 7.1 로파이 템플릿(확정 값. 스킬 5절의 첫 항목이자 11절 4번 시나리오의 기대 입력)

```
tempo 90, key: 세트 키가 Major면 그대로, 아니면 사용자에게 묻지 않고 세트 키를 쓴다(기본 예시는 "F major", 진행 "Imaj7 vi7 ii7 V7" 2마디씩 = 8마디)
batch ops:
  0 create_track kind=midi name="Drums"      1 create_session_clip track="$0.path" slot=0 length_beats=32 name="Drums"
  2 create_track kind=midi name="Bass"       3 create_session_clip track="$2.path" slot=0 length_beats=32 name="Bass"
  4 create_track kind=midi name="Rhodes"     5 create_session_clip track="$4.path" slot=0 length_beats=32 name="Rhodes"
  6 compose_drums clip="$1.path" steps_per_beat=4 length_beats=32 swing=0.3 humanize=0.4 seed=1
      pattern {"kick":"x..x..x.x...x...", "snare":"....X.......X..o", "hh":"x.x.x.x.x.x.x.x.", "oh":"..............x."}
  7 compose_bass  clip="$3.path" chords=["Imaj7","vi7","ii7","V7"] beats_per_chord=8 rhythm="1......_..8...5." low=36 humanize=0.3 seed=2
  8 compose_chords clip="$5.path" chords=["Imaj7","vi7","ii7","V7"] beats_per_chord=8 voicing="close" low=55 high=79
      pattern="x__.x__.x__.x__." gate=0.95 velocity=80 humanize=0.4 seed=3
→ 한 batch = undo 한 단계. 모델은 끝난 뒤 get_clip 3개로 note_count를 확인하고 "악기를 올려야 소리가 난다"고 말한다.
```

다른 장르 템플릿은 같은 형식으로 BPM·그리드·진행·swing·humanize만 다르게 적는다(값은 Opus가 정하되 그리드는 2.5절 문법 안에서).

`CLAUDE.md` "Ableton 조작 규칙"에 7번 추가: `작곡은 compose_*로 생성한다(preview → commit). 코드·드럼·베이스를 한 번에 만들 때는 batch 하나에 create_track/create_session_clip/compose_*를 넣는다. 절차와 장르 템플릿은 .claude/skills/ableton-compose/SKILL.md.` 도구 수 "32개"를 "38개"로 고친다. `docs/progress.md`에 Phase 2 절을 Opus가 추가한다.

## 8. 테스트

### 8.1 theory 단위 테스트(pytest, Live·bridge 없음)

- `test_theory_pitch_scales.py`: `parse_pitch` C3=60, A3=69, C#2=49, Db2=49, C-2=0, G8=127, `"H3"`·`"C9"` ValueError; `pitch_name(60)=="C3"`; `parse_key("A minor")` root 9·Minor 간격, `"F# Dorian"` 6, `"Bb"` 10 Major, `"Am"` Minor, `"c  MAJOR"` 정규화, 모르는 이름 ValueError; `Key.snap` 동률 아래; `pitches(60, 72)` C Major = `[60,62,64,65,67,69,71,72]`.
- `test_theory_chords_voicing.py`: `parse_chord` Am7→(9,(0,3,7,10)), G7/B→bass 11, F#m7b5, Cmaj9, Bbsus4, `Cfoo` ValueError; roman C Major: ii7→D m7, V7→G 7, vii°→B dim, bVII→Bb Major, Imaj7; A Minor: V7→E (0,4,7,10), iv→D m, VI→F; 2.3.1절의 기대 루트 표·추가 고정 값·품질 확인 값 전부와 불변식(12.2절); Minor Pentatonic 키의 roman ValueError; 2.4절의 확정 보이싱 값 7개 전부; voice_leading=False면 inversion 고정.
- `test_theory_rhythm_generators.py`: `parse_grid` 공백·`|` 무시, 잘못된 글자 ValueError, 이음 길이(`"x__."` spb 4 gate 1 → duration 0.75); `drum_notes` 2.6절 예(kick 36 at 0,1,2,3; snare 38 at 1,3; hh 42 8개; duration 0.125; velocity 100), `length_beats=8`이면 kick 8개, 파트 길이 불일치 ValueError, swing 0.5 spb 4 → 홀수 스텝 +0.041667(소수 5자리), spb 3이면 변화 없음; `resolve_drum("C1")==36`; `bass_notes` 2.6절 확정 값, 프리셋 `root`가 코드당 노트 1개 길이 3.6, `"2"` 토큰은 key 없으면 ValueError; `chord_notes` `["C","F"]` 4박 gate 1 → 6노트 start 0/4 duration 4, pattern `"x..x..x."` spb 2 → 코드당 3타격 start 0/1.5/3.0; `melody_notes` seed 1 두 번 같음, 모든 pitch가 범위 안, 정박은 코드 톤, 도약 ≤ 7, seed 1·`["Am7","Dm7","E7","Am7"]`·기본 rhythm의 결과를 골든 값으로 테스트에 고정(구현 뒤 첫 실행값을 적고 이후 변하면 실패).
- `test_theory_transform.py`: 2.7절 확정 값 전부, `transpose` 범위 ValueError 메시지에 개수 포함, `humanize` seed 결정성·범위·start ≥ 0, `parse_grid_value` 4종, 입력 목록 불변.

### 8.2 MCP 도구 테스트(fake bridge)

- `test_tools.py` 수정: `EXPECTED_TOOL_COUNT = 38`; `SAMPLES`에 6개 추가하되 `test_tool_forwards_method_and_params`는 `TOOLS[name].composite`면 skip; `DESTRUCTIVE` 불변; `UNBATCHABLE`에 `transform_notes`, `arrange_sections` 추가; docstring 3줄 검사 유지.
- `test_compose_tools.py`: (a) `compose_chords(chords=["C","F","G","C"], key="C", low=60, high=79)` preview → bridge 요청 0개, `chords[*].pitches`가 2.4절 값, `count == 12`; (b) `key` 생략 → 요청이 정확히 `lom.get {"path":"live_set","props":[...]}` 하나이고 fake가 `{"props": {"root_note": 9, "scale_name": "Minor", "scale_intervals": [0,2,3,5,7,8,10]}}`를 주면 `["i","iv","V7"]`가 A m·D m·E 7로 풀린다; (c) `commit=True, clip=CLIP, replace="all"` → 요청 `notes.add` 하나, params의 notes가 preview와 같고 result에 `written`; (d) `commit=True, track=0, slot=1, name="Chords"` → 요청 `batch` 하나, ops가 `[clips.create_session{track 0, slot 1, length_beats 16.0, name}, notes.add{clip "$0.path"}]`; (e) commit인데 clip·track 둘 다 없음 → ToolError, 요청 0개; (f) `compose_drums` 2.6절 패턴 preview 노트 값; `pattern` 글자 오류 → ToolError 요청 0개; (g) `compose_bass` 확정 값; (h) `compose_melody` seed 고정 결과가 theory 골든과 같음; (i) `humanize=0.5, seed=3`이 theory `humanize(notes, 0.015, 7.5, 3)`과 같음; (j) `batch` 안 `compose_drums clip="$0.path"` → 보낸 ops가 `[clips.create_session, notes.add{clip "$0.path", notes…}]`로 길이 2, 결과 `results[1].tool == "compose_drums"`; batch 안 compose op에 clip 없음 → ToolError 요청 0개; (k) `transform_notes(clip, transpose=12)`: fake가 `notes.get`에 노트 3개를 주면 요청이 `[notes.get(limit 4096), notes.modify(id별 pitch만)]`; `preview=True`면 `notes.get`만; pitch 120 포함 시 ToolError이고 modify 없음; 변형 없음 → ToolError; `quantize="1/16", strength 0.5` 수치.
- `test_arrange_tool.py`: fake handler가 `session.get`→`{"signature":[4,4]}`, `clips.get`→`{"length": 16.0, "is_arrangement": false}`, `batch`→각 op에 `{"ok": true, "result": {"start_time": <요청값>, "length": 16.0}}`를 돌려줄 때 `sections=[{"name":"intro","bars":4,"clips":[A]},{"name":"verse","bars":8,"clips":[A,B]}]` → `clips.get` 2회, batch ops가 `A@0, A@16, A@32, B@16, B@32`, `sections[1].placed == 4`, `undo_steps == 1`, warnings 없음; arrangement 클립을 주면 ToolError; 65개 이상이면 batch 2회·`undo_steps == 2`; 반환 길이가 다르면 warnings.

### 8.3 Live 확인 `scripts/smoke_compose.py`

PEP 723(의존성 없음). `sys.path`에 `mcp_server/src`를 넣어 `ableton_cc.theory`만 import한다(`theory`가 `mcp`를 import하지 않아야 한다는 조건을 겸해 확인). `scripts/bridge_rpc.py` 사용, 임시 이름 `CC_SMOKE_*`, `finally` 정리, 단계마다 `[pass|fail] 이름 — 근거`, 실패 있으면 종료 코드 1. 각 단계는 별도 요청.

1. baseline: `ping`, `session.overview` 수, `session.get` 원값, `bridge.undo_mode == "deferred_end"`. `lom.get live_set props=[root_note, scale_name, scale_intervals]` → `scale_intervals`가 int 목록([미검증] 직렬화).
2. 스케일 표 검증: `SCALES`의 이름마다 `session.set scale_name=<name>` → `lom.get scale_intervals` → 표와 같으면 pass, Live가 이름을 거부(-32003)하거나 간격이 다르면 그 이름만 fail. 끝나면 원래 `root_note`/`scale_name` 복원. (fail한 이름은 Opus가 `SCALES`에서 고치거나 빼고 `api-findings.md`에 적는다.)
3. `tracks.create midi CC_SMOKE_COMPOSE` → `batch([clips.create_session slot 0 len 8 "CC_SMOKE_DRUMS", notes.add "$0.path" drum_notes(2.6절 패턴, length 8), clips.create_session slot 1 len 8 "CC_SMOKE_BASS", notes.add "$2.path" bass_notes(...), clips.create_session slot 2 len 8 "CC_SMOKE_CHORDS", notes.add "$4.path" chord_notes(...)])` → 세 `note_count`가 생성 개수와 같다. 이어서 `session.transport undo` 한 번 → 세 슬롯이 비어 있다(batch 하나 = undo 한 단계 재확인) → `session.transport redo` 한 번 → 다시 찬다([미검증] redo가 batch 단계를 그대로 되살리는지. 실패하면 3단계를 다시 만들고 `api-findings`에 적는다).
4. transform 왕복: `notes.get` 베이스 클립 → `transpose(+12)` → `notes.modify` → `notes.get` pitch가 기대와 같다; `quantize`는 먼저 `notes.modify`로 start를 0.07 밀어 둔 뒤 적용·확인.
5. arrangement: 드럼 클립(8박, looping)을 `clips.duplicate_to_arrangement` start 0, 8, 16, 24로 4번 → 반환 `start_time` 일치, `length == 8.0`([미검증] 복제본 길이 = 세션 클립 `length`); 코드 클립을 `clips.set loop_end=4`로 줄인 뒤 복제 → 반환 `length`가 4.0인지 8.0인지 **기록**(`[info]`. 4.0이면 설계대로, 8.0이면 `arrange_sections`가 `clips.get`의 `length` 대신 `markers` 길이를 쓰도록 바꾸고 `api-findings`에 적는다). 복제 ops 40개짜리 `batch`가 30초 안에 끝나는지 시간을 찍는다.
6. 정리: `CC_SMOKE_` 트랙 삭제(Arrangement 클립도 함께 사라진다), tempo·scale·선택 복원, 트랙·씬 수 비교.

## 9. 미검증 API와 검증 방법

| 항목 | 쓰는 곳 | 검증 | 실패 시 |
|---|---|---|---|
| Live 12.4.6 스케일 이름 문자열·간격 | `SCALES`, `parse_key` | smoke 2 | 이름 수정·삭제. 세트 키 읽기는 `scale_intervals` 기반이라 영향 없음 |
| `scale_intervals`가 int 목록으로 직렬화 | `read_key` | smoke 1 | enum/객체로 오면 `to_json` 보완(Remote Script 수정, escalation 기준 아님) |
| `duplicate_clip_to_arrangement` 복제본 길이 = 세션 클립 `length`(루프 길이) | `arrange_sections` | smoke 5 | `markers` 길이 또는 반환 `length`로 다음 위치 계산 방식 변경 |
| `transport redo`가 batch 단계를 되살림 | 스모크 전용 | smoke 3 | 결과만 `api-findings`에 기록 |
| 복제 64 ops batch가 30초(bridge) 안에 끝남 | `arrange_sections` | smoke 5(40 ops 시간) | `TIMEOUTS["batch"]`·bridge `batch` timeout 상향 또는 chunk 32 |
| `notes.modify`로 start를 0 미만·클립 길이 밖으로 옮길 때 Live 동작 | `transform_notes` | smoke 4(0.07 밀기) | 서버에서 `[0, clip.length]`로 클램프 |

## 10. 구현 순서(권장)

1. `theory/pitch, scales, chords` + 테스트 → 2. `voicing` + 확정 값 테스트 → 3. `rhythm, generators, transform` + 테스트(멜로디 골든 값 고정) → 4. `_common.ToolSpec.composite`, `compose.py` preview → commit → `batch` 확장 → 5. `arrange.py` → 6. `test_tools.py` 갱신, 도구 38개 확인(`uv run mcp dev`) → 7. `smoke_compose.py`를 Live에서 돌리고 미검증 표 처리 → 8. SKILL.md, CLAUDE.md, progress.md.

## 11. Phase 2 완료 기준

1. `cd mcp_server && uv run pytest` 전부 통과(theory 단위 테스트는 Live 없이 돈다). `uv run --python 3.11 python -m unittest discover -s remote_script/tests`도 그대로 통과(Remote Script 미변경 확인).
2. `list_tools`가 38개이고 새 도구 6개의 docstring이 3줄 이내다. `permissions.ask`는 변경 없음.
3. `uv run --python 3.11 scripts/smoke_compose.py`가 빈 세트에서 fail 0(2단계의 이름 불일치는 표를 고친 뒤 다시 돌려 0). `scripts/smoke_live.py`도 여전히 31/31.
4. Claude Code 세션(`scripts/produce.sh`)에서 **"90BPM lo-fi 8마디: 드럼·베이스·Rhodes 코드"**가 end-to-end로 된다. Phase 2의 현실적 범위: 악기는 싣지 않고 MIDI 트랙 `Drums`/`Bass`/`Rhodes` 세 개에 8마디 Session 클립과 노트를 만든다. 기대 흐름: `get_session_overview` → `set_session_state tempo=90 root_note scale_name` → **batch 하나**(`create_track`×3, `create_session_clip "$N.path"`×3, `compose_drums`/`compose_bass`/`compose_chords clip="$M.path"`) → `get_clip`×3 확인. 모델은 "악기는 직접 올려야 소리가 난다"고 말한다. 사용자 확인: Live에서 세 클립에 노트가 보이고, Cmd+Z 한 번에 트랙 세 개까지 사라진다(템포 변경은 별도 요청이므로 한 번 더).
5. 같은 세션에서 "코드를 반음 올려서 verse 8마디, chorus 8마디로 Arrangement에 깔아줘"가 `transform_notes(transpose=1)` → `arrange_sections` 두 요청으로 된다(undo 두 단계).
6. `.claude/skills/ableton-compose/SKILL.md`가 있고 150줄 이내이며, 4번 시나리오에서 모델이 그 스킬의 로파이 템플릿을 실제로 썼다(대화 로그로 확인).

## 12. 개정 2026-12-29 — 로마 숫자 b/# 해석

범위는 `chord_from_roman`의 루트 계산과 그 규칙을 적은 문장뿐이다. 정규식, 품질 표, 오류 메시지, `parse_chord_or_roman`, 도구 수, bridge, Remote Script는 그대로다. Live 동작과 무관한 순수 이론 코드라 Live 확인 항목은 없다.

### 12.1 고칠 파일과 확정 문구

1. `mcp_server/src/ableton_cc/theory/chords.py`
   - `from .scales import SCALES, Key`. 모듈 상수 `_MAJOR = SCALES["Major"]`, `_MINOR = SCALES["Minor"]`.
   - `chord_from_roman`의 `accidental = ...`, `root = ...` 두 줄을 2.3.1절 식으로 바꾼다(헬퍼 `_roman_interval(key: Key, degree: int, acc: str) -> int`로 빼도 된다. `acc`는 `""`, `"b"`, `"#"`).
   - docstring에 한 줄 추가: `b/# shift the key's own degree, unless the scale already has it lowered (vs major) or raised (vs natural minor in minor-third keys, else major).`
2. `mcp_server/src/ableton_cc/tools/compose.py`
   - `compose_chords` docstring 첫 줄 전체(3.2절과 같은 문장. 줄 수는 3줄 그대로):
     `Generate chord notes from symbols ("Am7", "G7/B") or roman numerals ("ii7", "V7", "bVII"; need key) with voicing and voice leading. Romans: plain numerals are the key's scale degrees; b/# shift a degree one semitone unless the scale already has it lowered/raised (A minor: bVII = VII = G, bVI = VI = F, #vii° = G#).`
   - `ChordList` description: `symbols ("Am7", "G7/B") or roman numerals ("ii7", "V7", "bVII"; A minor: bVII = VII = G)`
3. `.claude/skills/ableton-compose/SKILL.md` 4절 첫 항목. `b/#은 **그 키 스케일의 도수**를 반음 옮긴다.`부터 `(C major의 `bVII` = Bb).`까지 세 문장을 아래로 바꾼다. 앞뒤 문장(`...반감7은 `viiø`/`vii m7b5`다.`, `로마 숫자는 7음 스케일 키에서만 된다.`)은 그대로 둔다.
   > 숫자만 쓰면 그 키 스케일의 도수다(A minor의 `VII` = G, `VI` = F, `III` = C). b/#은 그 도수를 반음 옮기지만, 스케일이 이미 내린 도수의 b와 이미 올린 도수의 #은 다시 적용하지 않는다. 그래서 A minor에서 `bVII` = `VII` = G, `bVI` = F, `bIII` = C이고, `bII` = Bb, `#vii°` = G#dim이다. b/#이 붙은 숫자는 하모닉·멜로딕 마이너 키에서도 같은 코드이고, 숫자만 쓴 `VII`·`VI`는 그 스케일을 따른다(A harmonic minor의 `VII` = G#). C major에서는 `bVII` = Bb, `bIII` = Eb다.
   - 진행 표기는 **그대로 둔다**: 안달루시안 `i VII VI V7`, 트랩 `i VI III VII`. 두 규칙에서 모두 맞는 표기라 서버나 패널 번들이 옛 버전이어도 코드가 틀리지 않는다.
4. `docs/progress.md`: 이번 변경을 한 항목으로 적고, "손대지 않고 남긴 것"의 `bVII` 해석 규칙 부분을 지운다(swing 부분은 남긴다).
5. 패널: 스킬 본문이 빌드할 때 `m4l/ClaudePanel/dist/agent.js`에 들어간다(`agent/src/skills.ts`의 `.md` import). `npm --prefix m4l/ClaudePanel/agent run build`와 `npm --prefix m4l/ClaudePanel/agent test`를 다시 돌린다. Live에 올린 장치에 반영하려면 `bash scripts/install.sh` 뒤 장치를 다시 올려야 하며 이것은 사용자 몫이다. 패널 에이전트 소스에는 이 규칙을 적은 곳이 없다.

### 12.2 테스트

`mcp_server/tests/test_theory_chords_voicing.py`
- 기존 `test_roman_c_major`, `test_roman_symbols`, `test_roman_a_minor`, `test_roman_errors`, `test_parse_chord_or_roman`은 **고치지 않고** 통과해야 한다(Major 불변 확인).
- 추가 `test_roman_accidental_roots`: `(key 문자열, 숫자, 루트 pc)` parametrize. 2.3.1절 표 8줄 × 8칸 전부와 "추가 고정 값". 키는 `parse_key("A harmonic minor")`처럼 만든다.
- 추가 `test_roman_plain_numerals_are_scale_degrees`: A minor `III`/`VI`/`VII` = 0/5/7, A harmonic minor `VII` = 8·`vii°` = 8, A melodic minor `VI` = 6·`VII` = 8.
- 추가 `test_roman_accidental_keeps_quality`: 2.3.1절 "품질 확인" 값 5개.
- 추가 `test_roman_accidentals_use_intervals_not_name`: `key_from_intervals(9, [0,2,3,5,7,8,10], "Custom")`에서 `bVII` 루트 7, `#vii°` 루트 8.
- 추가 `test_roman_accidental_invariants`: `SCALES`의 7음 스케일 전부 × 루트 0·9 × 7도수에 대해 (a) 변화표 없는 루트 = `key.degree_pitch_class(degree)`, (b) `b` 결과의 `iv`가 `s` 또는 `s - 1`, (c) `#` 결과의 `iv`가 `s` 또는 `s + 1`(pc로 비교). Major는 7도수 모두 `b` = `s - 1`, `#` = `s + 1`.

`mcp_server/tests/test_compose_tools.py`
- 318행 주석을 `# --- roman numerals: b/# are not applied twice (phase-2.md 2.3.1) ---`로 바꾼다.
- `test_skill_progressions`에 추가: `(["i","bVII","bVI","V7"], "A minor", ["Am","G","F","E7"])`, `(["i","bVI","bIII","bVII"], "A minor", ["Am","F","C","G"])`, `(["bIII","bVI","bII"], "C major", ["Eb","Ab","Db"])`. 기존 세 줄은 그대로.
- `test_roman_rule_is_documented`: 진행 두 개가 스킬에 있다는 assert는 유지. `"i bVII" not in skill and "i bVI" not in skill` assert는 지운다(이제 틀린 표기가 아니다). 대신 ``"`bVII` = `VII` = G" in skill``. 도구 설명 assert는 `"bVII = VII = G" in tools["compose_chords"].description`으로 바꾼다.
- `test_tools.py`는 고칠 것이 없다(docstring 3줄 검사만 있고 길이 제한은 없다).

### 12.3 완료 기준

1. `cd mcp_server && uv run pytest` 전부 통과. 기존 roman 테스트를 고치지 않았다.
2. `compose_chords(chords=["i","bVII","bVI","V7"], key="A minor")` preview의 코드가 Am, G, F, E7이다(`test_skill_progressions`가 pitch class로 확인).
3. 패널 에이전트 빌드와 테스트 통과. `grep -rn "key's own scale\|그 키 스케일의 도수\*\*" mcp_server/src .claude/skills`가 비어 있다.
4. 끝 보고에 적는다: Live에서 확인한 것은 없다(필요 없음). 패널 장치 재설치는 사용자가 한다.
