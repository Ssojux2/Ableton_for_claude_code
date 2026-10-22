# 001. batch를 undo하면 새 트랙이 사라지는 대신 앞 트랙과 같은 이름의 MIDI 트랙이 남는다

작성: Opus 5.5, 2026-10-22. 에스컬레이션 기준: 실제 API 동작이 예상(Phase 0 결과)과 다르고, 근거 있는 실험 3번 이상으로도 원인을 못 찾음.

## 증상

빈 세트(트랙 4개: 1-MIDI, 2-MIDI, 3-Audio, 4-Audio)에서 아래 순서로 요청을 보낸다. 요청 사이에는 0.4초씩 쉰다.

1. `tracks.create {kind: midi, name: CC_SMOKE_X}` → 트랙 5개 `[..., CC_SMOKE_X]`
2. `batch [tracks.create {kind: audio, name: CC_SMOKE_A}]` → 트랙 6개 `[..., CC_SMOKE_X(midi), CC_SMOKE_A(audio)]`
3. `session.transport {action: undo}` → **기대:** 트랙 5개 `[..., CC_SMOKE_X]`. **실제:** 트랙 6개 `[..., CC_SMOKE_X(midi), CC_SMOKE_X(midi)]`

같은 실험의 다른 결과:

- batch 안의 트랙이 audio·무명, audio·이름 있음, midi·이름 있음 중 무엇이든 결과는 같다. 셋 다 `[X(midi), X(midi)]`가 된다.
- undo 뒤 두 X는 서로 다른 객체다.
  - `lom.children`이 둘을 `tracks 4`, `tracks 5`로 따로 돌려준다.
  - 4번 트랙 볼륨만 -10 dB로 바꾸면 5번은 0 dB 그대로다.
- undo 직후와 0.3초 뒤의 결과가 같다(지연 반영 아님).
- 이어서 `redo`를 해도 `[X, X]` 그대로다. A가 돌아오지 않는다.
- `scripts/smoke_live.py` 11b 단계는 "batch 트랙이 사라짐 + 앞 트랙 남음"만 봐서 통과로 나온다. 정리 단계가 `CC_SMOKE_*`를 모두 지우므로 여분의 X가 가려진다. 트랙 수도 끝에서 맞는다.

## 재현

Live 12.4.6을 열고, 빈 세트에 ClaudeBridge를 연결한 상태에서 실행한다.

```bash
cd /Users/ssojux2/Working/Ableton_CC/scripts && uv run --python 3.11 python - <<'EOF'
import time
from bridge_rpc import BridgeClient
c=BridgeClient(); c.connect(); c.auth()
tr=lambda: [(t["name"], t["kind"]) for t in c.call("session.overview",{"include_clips":False})["tracks"]][4:]
c.call("tracks.create", {"kind":"midi","name":"CC_SMOKE_X"}); time.sleep(0.4)
c.call("batch", {"ops":[{"method":"tracks.create","params":{"kind":"audio","name":"CC_SMOKE_A"}}]}); time.sleep(0.4)
print("before", tr()); c.call("session.transport", {"action":"undo"}); time.sleep(0.4); print("after", tr())
for i,t in reversed(list(enumerate(c.call("session.overview",{"include_clips":False})["tracks"]))):
    if i>=4: c.call("tracks.delete", {"track": i}); time.sleep(0.2)
c.close()
EOF
```

## 이미 확인한 것

- Phase 0 probe(`docs/api-findings.md`의 "Undo 실험" 표)에서는 결과가 기대대로였다. 새 트랙, 클립, 볼륨 변경을 한 tick에 만들고 undo를 한 번 하자 트랙이 깨끗하게 사라졌다.
  - 그때 probe의 변경은 모두 `update_display` 안의 job 하나에서 일어났다.
  - 그 직전에는 스크립트가 만든 다른 트랙이 없었다.
- 지금 결과가 Phase 0과 다른 점:
  - 바로 앞 요청이 스크립트로 트랙을 하나 만들고 이름을 바꿨다.
  - undo를 `session.transport` 요청이 따로 부른다. Phase 0에서도 undo는 별도 stage였다.
- 의심하는 것(확인 안 됨):
  1. 연속 요청이 같은 tick에서 실행될 수 있다. `Dispatcher.drain`은 tick마다 최대 32개 job을 40ms 안에서 처리하므로, 응답 직후 도착한 다음 요청이 같은 tick에 들어갈 수 있다. 다만 이번 실험은 요청 사이를 0.4초씩 띄웠다.
  2. Live의 undo 기록이 "트랙 생성 + 같은 tick의 이름 변경"을 기대와 다르게 나누거나 합친다. 예를 들어 1번 요청의 "트랙 생성"과 "이름 바꾸기"가 서로 다른 undo 단계에 들어갔을 수 있다.
  3. undo가 트랙 삭제가 아니라 다른 것을 되돌린다. 예를 들어 "선택된 트랙" 변경 같은 view 동작이 undo 단계에 끼었을 수 있다.
- `tick` 값(`ping`의 `tick`)을 보면 요청 하나에 약 10 tick이 지나간다. `update_display`가 약 100ms보다 훨씬 자주 불린다.

## 관련 파일

- `remote_script/ClaudeBridge/dispatcher.py` (`drain`, tick 예산)
- `remote_script/ClaudeBridge/handlers/batch.py`, `handlers/tracks.py` (`create`: `create_*_track` 후 같은 tick에서 `name`·`color_index` 설정), `handlers/session.py` (`transport` undo)
- `scripts/smoke_live.py` 11단계, `scripts/probe_live.py` undo 실험
- `docs/api-findings.md` (Phase 0 undo 해석), `docs/design/phase-1.md` 5절
- 로그: `~/Library/Logs/ableton-cc/bridge.log`, `~/Library/Preferences/Ableton/Live 12.4.6/Log.txt`

## 원하는 결과

- 원인을 찾는다.
- "batch 하나 = Cmd+Z 한 번"이 실제로 성립하도록 고친다. 성립하지 않으면 정확히 어떤 조건에서 성립하는지 밝힌다.
- 고친 동작은 `scripts/smoke_live.py` 11단계가 정확히 검증하게 한다. undo 뒤 트랙 수와 이름 목록 전체를 비교한다.

## 해결

작성: Fable 5.1 (fable-escalation), 2026-10-22. Live 12.4.6, bridge 0.2.0(로드된 코드 그대로, 코드 수정 없이)에서 실험했다.

### 원인

- Live는 Remote Script가 만든 변경을 tick 단위로 undo 단계로 나누지 않는다. 스크립트 변경으로 열린 undo 단계는 닫는 동작이 올 때까지 열려 있다. 그 사이에 요청·tick·연결이 몇 번 바뀌든 모든 변경이 한 단계에 쌓인다.
- 그래서 `session.transport undo`는 "직전 batch"가 아니라 "마지막으로 단계가 닫힌 뒤의 스크립트 변경 전부"를 되돌린다.
- 증상의 `[X, X]`는 새 트랙이 아니다. 그 전 실험의 정리 단계에서 지운 `CC_SMOKE_X` 두 개가 삭제 취소로 돌아온 것이다. 이번 실험의 트랙 생성 두 건은 그 삭제와 같은 단계에 있어서 함께 취소됐다. 두 X가 서로 다른 객체인 것, 어떤 변형이든 결과가 같은 것, redo로 A가 안 돌아오는 것이 모두 이것으로 설명된다.
- Phase 0 probe가 기대대로 나온 이유: undo 실험이 세트를 연 직후 가장 먼저 돌았다. grouped 실험의 정리 단계는 지울 트랙이 없어 변경을 만들지 않았다. 그래서 ungrouped prepare 앞에 열린 단계가 없었다. `docs/api-findings.md`의 "한 tick 안의 변경은 Live가 알아서 undo 한 단계로 묶는다"는 잘못된 해석이다.
- smoke 11b가 통과한 이유: 10단계 `tracks.duplicate`가 단계를 닫는다(아래 표). 그래서 11b의 undo는 {복제본 삭제, batch}를 되돌린다. 복제본 `CC_SMOKE_MIDI`가 돌아오고 batch 트랙은 사라진다. 옛 검사(batch 트랙 없음 + `CC_SMOKE_MIDI` 있음)는 이 상태를 통과로 봤다.

### 실험 근거

모든 실험은 `CC_ESC_*` 트랙으로 했고, 각 실험 뒤 트랙 4개·return 2개·scene 8개로 되돌렸다. "단계 닫기"는 undo 1회 + redo 1회(상태 변화 없이 열린 단계만 닫는다).

| 번호 | 순서 | 결과 | 결론 |
|---|---|---|---|
| 1 | create `CC_ESC_X` → batch create `CC_ESC_A` → undo ×3 → redo ×3 | undo 1: `[CC_SMOKE_X, CC_SMOKE_X]`(Opus 트랙 이름). undo 2: `[CC_SMOKE_X]`. undo 3: `[CC_SMOKE_MIDI, CC_SMOKE_MIDI]`. redo 3회째에 `[CC_ESC_X, CC_ESC_A]`가 한 번에 복귀 | 10분 전 다른 연결에서 한 Opus의 정리 삭제와 이번 생성 두 건이 같은 undo 단계 |
| 2 | 단계 닫기 → 요청 3개로 트랙 3개 생성(3번째 앞 2초 대기) → undo → redo → 트랙 1개 생성 → undo | undo 1회에 3개 모두 사라짐. redo로 3개 복귀. 마지막 undo는 새로 만든 1개만 지움 | 요청·tick·시간 간격은 단계를 나누지 않는다. undo/redo는 단계를 닫는다 |
| 3 | 단계 닫기 → `tracks.set volume_db=-6` → 바로 undo → redo | 0.0 dB → -6.0 dB | 파라미터 변경도 열린 단계에 들어가고 바로 다음 요청의 undo로 되돌아간다 |
| 4 | X 생성 → 동작 → Y 생성 → undo (동작별 반복) | 아래 목록 | 어떤 동작이 단계를 닫는지 |

실험 4의 결과:

- 닫는다: `start_playing`+`stop_playing`(Y만 사라짐). `duplicate_track`(앞뒤를 닫고 자기 단계를 따로 만든다: undo 1은 Y만, undo 2는 복제본만 지움). `undo`·`redo`(실제로 되돌리는 호출). `end_undo_step`(Phase 0 grouped 데이터).
- 닫지 않는다(X와 Y가 함께 사라짐): `tracks.create`, `tracks.set`(이름·볼륨), `tracks.delete`, tempo 변경, `current_song_time` 변경, `view.selected_track` 변경, 정지 상태에서 부른 `stop_playing`, 되돌릴 것이 없는 `redo()`, 시간 경과(10분 이상), 연결 종료와 재접속.
- 확인 못 함: 사용자의 GUI 편집. `begin_undo_step`이 이미 열린 단계를 닫는지. play 단독(stop과 묶어서만 확인).

### "batch 하나 = Cmd+Z 한 번"이 성립하는 조건

- 성립: batch 직전에 단계가 닫혀 있고(직전 동작이 undo/redo, transport play, `tracks.duplicate`이거나 세트를 연 직후), batch 뒤 undo 전까지 다른 스크립트 변경이 없을 때.
- 그 밖에는 성립하지 않는다. 현재 코드에서는 "요청 하나 = undo 단계 하나"도 성립하지 않는다. `CLAUDE.md` 규칙 2와 MCP 도구 설명의 "One request = one undo step", "one batch = one undo step"은 지금 사실이 아니다.

### 수정

- Remote Script 코드는 고치지 않았다. 고치려면 bridge가 요청마다 undo 단계를 직접 닫아야 한다(`begin_undo_step`/`end_undo_step`). 이것은 `docs/design/phase-1.md` 0절·5절·6.1절이 금지한 방식이고, 금지의 전제(Phase 0 해석)가 틀렸다. 설계를 바꾸는 일이므로 planner가 정한다. 설계안과 먼저 확인할 실험은 아래 절에 적었다.
- `scripts/smoke_live.py` 11단계: batch 전 트랙 이름 목록 전체를 저장한다. batch 뒤에는 `before + [CC_SMOKE_AUDIO2]`, undo 뒤에는 `before`와 같은지 비교한다. batch 안 `tracks.set`에 `volume_db=-6`을 넣어 파라미터 변경이 같은 단계에 들어가는지도 함께 본다. 남은 트랙이 있으면 그 볼륨을 근거에 찍는다. 현재 코드에서는 11b가 fail로 나오는 것이 맞다(10단계 복제본이 돌아온다).
- `docs/api-findings.md` manual notes에 Undo 해석 정정을 추가했다.

### 검증

- Live에서 확인: 위 실험 1~4. 실험 뒤 세트는 트랙 4개·return 2개·scene 8개·tempo 120·정지·record_mode off로 돌아왔다. 선택 트랙은 `live_set tracks 3`이다.
- 오프라인: `unittest` 32개, `pytest` 68개 통과(코드 변경 없음). `scripts/smoke_live.py`는 py_compile만 했다.
- 못 한 것: 새 smoke 11단계를 Live에서 돌리는 일. 사용자가 빈 세트에서 `uv run --python 3.11 scripts/smoke_live.py`를 돌리면 된다. 현재 코드에서 기대 결과는 11b fail, 나머지 pass다.

### planner에게: 설계 변경안과 먼저 확인할 실험

- 설계안 A: `Dispatcher.drain`에서 job마다 `song.begin_undo_step()` 뒤 handler를 부르고 `finally`에서 `song.end_undo_step()`을 부른다. dispatcher에 song accessor를 넘기거나 `surface.update_display`에서 감싼다. `session.transport`의 undo/redo와 `lom.call`의 undo/redo는 감싸지 않는다.
- 설계안 A에서 Live 실험으로만 답할 수 있는 질문 4가지:
  1. 파라미터 변경이 단계 밖으로 밀리는 문제. Phase 0 grouped 데이터: begin → 트랙·이름·클립·볼륨 → end 뒤 undo 1회는 볼륨만 되돌렸고 2회째에 트랙·클립이 사라졌다. end가 닫은 단계에 볼륨이 들어가지 않았다. batch에 volume/pan/send가 있으면 Cmd+Z가 두 번 필요할 수 있다. 대안 B: `end_undo_step`을 다음 tick의 drain 시작에서 부른다(한 tick 늦게 닫기). 어느 쪽이 맞는지는 실험으로만 안다.
  2. 읽기 전용 요청(`ping`, `session.overview`, `lom.get`)을 감쌀 때 빈 undo 단계가 기록되는지. 기록되면 `register(..., undo_step=False)` 메타를 두고 쓰기 메서드만 감싼다.
  3. 감싸지 않은 변경으로 이미 단계가 열려 있을 때 `begin_undo_step`이 그것을 닫는지, 합치는지.
  4. 사용자가 GUI에서 편집하는 도중 스크립트가 begin/end를 부르면 사용자의 단계가 쪼개지는지.
- 실험 방법: `handlers/lom.py`의 `CALL_ALLOWLIST["Song"]`에 `"begin_undo_step": ()`, `"end_undo_step": ()`을 넣고 세트를 한 번 새로 열면, 나머지 실험은 코드 수정 없이 `lom.call`로 할 수 있다. 골격은 이 실험과 같다: 단계 닫기(undo+redo) → 변경 → undo → 트랙 이름 목록 전체 비교.
- 설계가 정해지면 같이 고칠 곳: `docs/design/phase-1.md` 0·5·6.1절, `CLAUDE.md` 규칙 2, `mcp_server/src/ableton_cc/` 도구 docstring의 "One request = one undo step"·"one batch = one undo step"·"The whole batch runs in one Live tick, so one Cmd+Z…", `docs/api-findings.md`의 "Undo: 한 tick 안의 변경은…" 절, `remote_script/ClaudeBridge/handlers/batch.py` 첫머리 설명.

### Opus가 주의할 것

- 지금 코드에서 `transport undo`는 마지막으로 단계가 닫힌 뒤의 스크립트 변경 전부를 되돌린다. 실험이나 smoke에서 undo를 쓰기 전에는 undo+redo로 단계를 먼저 닫거나, 이전 삭제가 되돌아올 수 있음을 염두에 둔다.
- `tracks.duplicate`와 transport play는 단계를 닫는다. 이 둘이 중간에 있으면 undo 결과가 다르게 보인다.
- 세션 중 실험 스크립트: `/private/tmp/claude-501/-Users-ssojux2--claude-spares-spare-MoueRi/1cd12519-c10b-49f0-880b-2553a45ca3f4/scratchpad/esc.py`(세션이 끝나면 사라질 수 있다. 필요하면 `scripts/`로 옮긴다).

## 구현과 검증 (Opus 5.5, 2026-10-22)

- 설계: `docs/design/phase-1-undo.md`(fable-planner)를 따랐다. 기본 undo 방식을 `deferred_end`로 바꿨다. 쓰기 job마다 실행 전에 `begin_undo_step`을 부르고, `end_undo_step`은 다음 tick 첫머리에서 부른다. 쓰기 job 뒤에는 그 tick의 drain을 끝낸다. `lom.call`의 `Song.undo/redo`는 뺐다.
- Live 검증(`scripts/undo_experiments.py`, `docs/undo-experiments.json`): `deferred_end`에서 s1~s6, s8이 통과했고 s7은 실패했다.
  - s7: batch[`tracks.duplicate`, `tracks.set` 이름 변경]을 undo 한 번 하면 이름만 되돌아가고 복제본은 남는다. `duplicate_track`이 Live에서 자기 단계를 따로 만들기 때문이다.
  - 설계 4절의 대안대로 batch 도구 설명에 "duplicate_track/duplicate_scene split the undo step"을 적었다.
- `scripts/smoke_live.py`: 31개 모두 통과했다. 11b는 undo 뒤 트랙 이름 목록 전체가 batch 전과 같은지 비교한다.
- 오프라인 테스트: Remote Script 40개, MCP 68개가 통과했다.
