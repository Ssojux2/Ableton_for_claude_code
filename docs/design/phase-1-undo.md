# Phase 1 설계 보완 — undo 단계

작성: fable-planner, 2026-10-22. 근거: `docs/escalations/001-batch-undo-duplicate-track.md`(원인), `docs/undo-experiments.json`(Live 12.4.6, bridge 0.2.0, `scripts/undo_experiments.py`). 이 문서는 `docs/design/phase-1.md` 0·5·6.1절의 undo 서술을 대체한다. 구현은 Opus 5.5가 한다. `CLAUDE.md`, MCP 도구 docstring, `api-findings.md`, `handlers/batch.py` 첫머리는 7절의 문장으로 맞춘다.

## 1. 사실 (측정됨)

- Live는 Remote Script의 변경으로 연 undo 단계를 tick 경계에서 닫지 않는다. 닫는 동작(`end_undo_step`, `undo`/`redo`, `start_playing`, `duplicate_track`)이 올 때까지 요청·tick·연결을 넘어 한 단계에 쌓인다. Phase 0의 "한 tick = undo 한 단계"는 틀렸다.
- 세 방식을 같은 시나리오 5개로 비교했다(각각 닫힌 단계에서 시작, undo 1회 뒤 트랙 목록 비교).

| 모드 | 동작 | 결과 |
|---|---|---|
| `none` | 감싸지 않음 | s3만 맞음. 나머지는 마지막 경계 이후 전부 되돌아감 |
| `per_job` | job 앞 `begin_undo_step`, handler 직후 같은 tick에 `end_undo_step` | s1·s3·s4·s5 맞음. **s2 틀림**: batch[create A, set A volume/pan] 뒤 undo 1회가 볼륨·팬만 되돌리고 2회째에 A가 사라짐 |
| `deferred_end` | job 앞 `begin_undo_step`, `end_undo_step`은 **다음 tick의 `drain` 첫머리** | **5개 모두 맞음** |

- 해석(측정값과 일치하지만 Live 내부는 모름): 파라미터(`DeviceParameter.value`) 변경은 호출이 돌아온 뒤 tick 끝에서 undo 기록에 들어간다. 같은 tick 안의 `end_undo_step`은 그 전에 단계를 닫으므로 파라미터 변경이 다음 단계로 밀린다. end를 한 tick 늦추면 들어온다.
- s4: 감싸지 않은 변경으로 단계가 이미 열려 있어도 `begin_undo_step`이 그것을 닫고 새 단계를 연다. s3: `undo_step=False`인 읽기 요청은 빈 단계를 만들지 않는다. s5: 쉬지 않고 연달아 보낸 두 요청도 따로 나뉜다.

## 2. 결정

1. **기본 모드는 `deferred_end`.** `Dispatcher.undo_mode`의 초깃값을 `"deferred_end"`로 바꾼다. `none`·`per_job`은 실험 재현용으로 남긴다(`UNDO_MODES` 유지).
2. **`bridge.undo_mode`는 디버그 스위치로 남긴다.** bridge 메서드로만 두고(`batchable=False, undo_step=False`) MCP 도구로는 노출하지 않는다. `scripts/undo_experiments.py`가 쓴다.
3. **감싼 쓰기 job 뒤에는 그 tick의 `drain`을 끝낸다.** `deferred_end`에서 bracket한 job이 끝나면 `_pending_end`를 켜고 루프를 `break`한다. 남은 job은 다음 tick에서, `_pending_end` 처리(`end_undo_step`) 다음에 돈다. 이유: 같은 tick에 뒤따르는 job이 쓰기면 열린 단계에 섞이고, `session.transport undo`면 열린 단계 안에서 undo를 부르게 된다(동작 미정의). `per_job`처럼 다음 job 앞에서 end를 부르는 것은 s2에서 실패한 방식이라 쓰지 않는다. 비용은 쓰기 요청당 tick 하나(수 ms~수십 ms)이고, 한 연결은 응답을 받은 뒤에야 다음 요청을 보내므로 보통 같은 tick에 job이 둘 있는 경우는 연결이 여럿일 때뿐이다. `JOBS_PER_TICK`·`TICK_BUDGET`은 그대로 둔다(읽기 job끼리는 여전히 한 tick에 여러 개 돈다).
4. **같은 tick의 "쓰기 뒤 읽기"는 없어진다**(3번 때문에). 읽기가 지연 setter(`loop`, `position`)의 값을 보는지는 보장하지 않는다. `session.set`의 `pending`/`note`와 smoke 12단계의 0.2초 대기는 그대로 둔다.
5. **`undo_step=False`의 뜻:** "문서를 바꾸지 않거나, undo 단계를 스스로 관리하는 메서드". 지금 목록: `ping`, `bridge.undo_mode`, `session.overview`, `session.get`, `session.transport`, `tracks.get`, `clips.get`, `notes.get`, `lom.get`, `lom.children`, `lom.describe`, `probe.*`. `session.transport`는 어떤 action도 bridge가 감싸지 않는다. `undo`/`redo`는 마지막으로 닫힌 단계를 되돌리고, `play`/`stop`은 Live가 스스로 단계를 닫는다. `session.set`, `tracks.*`(get 제외), `scenes.*`, `clips.*`(get 제외), `notes.*`(get 제외), `lom.set`, `lom.call`, `batch`는 모두 감싼다.
6. **`lom.call`의 `Song.undo`/`Song.redo`는 허용 목록에서 뺀다.** bracket 안에서 undo를 부르는 동작은 정의하지 않는다. 모델은 `session.transport`를 쓴다. `begin_undo_step`/`end_undo_step`은 지금처럼 허용 목록에 넣지 않는다. 그 밖의 `Song` 메서드(`start_playing` 등)는 그대로 감싼다(단계를 닫는 메서드를 감싸도 해는 없고, transport 도구가 우선이다).
7. **`disconnect()`에서 end가 걸려 있으면 닫는다.** `Dispatcher.close()`가 메인 스레드에서 불리므로 그 첫머리에서 `_pending_end`면 `_end_undo_step()`을 부른다(예외는 지금처럼 로그만). 핫 리로드로 옛 스크립트가 내려갈 때 단계가 열린 채 남지 않게 하기 위해서다.
8. **handler가 예외를 던져도 단계는 닫는다**(지금 `finally`대로). 실패한 요청이 일부만 바꿨어도 그 변경은 자기 단계 하나로 남고 `transport undo` 한 번에 돌아간다.
9. **Phase 0 미해결 4번(사용자 GUI 편집과 단계 분리):** 스크립트 단계가 열려 있는 시간은 이제 tick 하나다. 그 안에 들어온 GUI 편집이 스크립트 단계에 합쳐질 가능성은 남지만 허용 가능한 위험으로 두고 완료 기준에 넣지 않는다. 확인은 수동으로 한 번 한다(6절). 반대 방향—사용자가 Live에서 편집한 뒤 모델이 `transport undo`를 부르면 사용자의 편집이 먼저 되돌아가는 것—은 Live의 정상 동작이고, 7절 문장으로 모델에게 알린다.

## 3. 코드 변경 (Opus)

- `dispatcher.py`: `undo_mode = "deferred_end"`; `drain`의 `finally` 뒤에 `if bracket and self.undo_mode == "deferred_end": break`; `close()` 첫머리에 pending end 처리. `register`의 `undo_step` 인자와 `UNDO_MODES`는 그대로.
- `handlers/lom.py`: `CALL_ALLOWLIST["Song"]`에서 `"undo"`, `"redo"` 제거.
- `handlers/batch.py` 첫머리 docstring, `handlers/session.py`의 transport 주석: 7절 문장.
- `BRIDGE_VERSION`을 `0.2.1`로 올린다(세트를 새로 열어 리로드했는지 `ping`으로 확인하기 위해).

## 4. 미검증 항목

| 항목 | 검증 | 실패 시 |
|---|---|---|
| bracket 안의 `tracks.duplicate`(`duplicate_track`은 자기 단계를 만든다)가 undo 1회로 돌아가는지 | undo_experiments s6 | `tracks.duplicate`를 `undo_step=False`로 등록하고 도구 설명에 "duplicate는 자기 단계 하나"라고 적는다 |
| batch 안의 `tracks.duplicate` + 이어지는 `tracks.set`이 한 단계인지 | undo_experiments s7 | batch 도구 설명에 "duplicate_track/duplicate_scene은 단계를 나눈다"를 추가 |
| 연결 둘이 같은 tick에 쓰기를 보내도 따로 나뉘는지(결정 3) | undo_experiments s8 | drain 종료 조건을 점검한다(설계 오류) |
| 사용자 GUI 편집이 열린 tick에 섞이는지 | 6절 수동 확인 | 결과만 `api-findings.md`에 적는다. 설계는 바꾸지 않는다 |

## 5. 테스트

- 오프라인(`remote_script/tests/test_handlers_offline.py` 또는 새 `test_dispatcher_undo.py`): `FakeSong`에 `begin_undo_step`/`end_undo_step` 호출 기록을 둔다. (a) 쓰기 job: `drain` 한 번에 `begin` 1회, `end` 0회; 다음 `drain` 첫머리에 `end` 1회. (b) 읽기 job(`undo_step=False`): 둘 다 0회. (c) 쓰기 job 둘을 넣고 `drain` 한 번 → 첫 job만 처리되고 둘째는 큐에 남음; 다음 `drain`에서 `end` → `begin` → 둘째 job 순서. (d) 쓰기 뒤 `session.transport undo`를 넣으면 undo handler가 `end` 뒤에 불린다. (e) handler가 예외를 던져도 다음 `drain`에서 `end`. (f) pending 상태에서 `close()` → `end` 1회. (g) `undo_mode="none"`이면 호출 0회. (h) `lom.call live_set undo`가 `INVALID_PARAMS`.
- Live(`scripts/undo_experiments.py`): 기본 모드가 `deferred_end`임을 `bridge.undo_mode`로 확인하고, s1~s5 전부 `ok_bracketed: true`. 추가 시나리오: s6 `tracks.duplicate` → undo 1회 뒤 원본만 남음; s7 batch[`tracks.duplicate`, `tracks.set "$0.path" name=CC_UNDO_D`] → undo 1회 뒤 원본만 남음; s8 스레드 둘에서 `BridgeClient` 둘로 `tracks.create X`·`tracks.create Y`를 동시에 보냄 → undo 1회 뒤 X·Y 중 정확히 하나, 2회 뒤 없음. 결과는 `docs/undo-experiments.json`에 덮어쓴다.
- Live(`scripts/smoke_live.py`): 1단계에 `bridge.undo_mode == "deferred_end"` 확인을 넣는다. 11a·11b가 지금 코드(batch 전 이름 목록 전체 저장, batch 뒤 `before + [CC_SMOKE_AUDIO2]`, undo 뒤 `before`와 같음, 남은 트랙이 있으면 볼륨을 근거에 찍음)로 pass. 15단계 수 일치. 10단계의 `tracks.duplicate`→`tracks.delete`가 바로 앞에 있어도 11b가 통과해야 한다(이제 각 요청이 자기 단계를 닫으므로).
- 통과 기준: 오프라인 전부 통과, `undo_experiments.py` 8개 시나리오 `ok` 전부 true(s6·s7은 실패 시 4절의 대안을 적용하고 다시 돈다), smoke fail 0. 그다음 Phase 1 완료 기준 4(Claude Code에서 batch 뒤 사용자가 Cmd+Z 한 번)를 사용자가 확인한다.

## 6. 수동 확인 (사용자, 선택)

Live에서 트랙 볼륨 페이더를 5초간 계속 드래그하는 동안, 다른 터미널에서 `tracks.set name`을 50ms 간격으로 20번 보낸다. 끝난 뒤 Edit 메뉴의 Undo 항목을 세며 Cmd+Z를 누른다. 기대: 이름 변경 20개와 페이더 변경이 섞이지 않고 따로 되돌아간다. 섞이면 `api-findings.md` manual notes에 적는다.

## 7. 문서·도구 설명에 쓸 문장

- 쓰기 도구 docstring 셋째 줄(변경 없음): `One request = one undo step; use \`batch\` to group.`
- `batch` 도구: `The whole batch is one undo step: one Cmd+Z (or transport undo) reverts everything the batch changed. Ops that succeeded are not rolled back when a later op fails.`
- `transport` 도구: `undo reverts the most recent undo step: the last write request or batch, unless the user edited in Live since. undo/redo cannot run inside \`batch\`.`
- 서버 instructions 2행(변경 없음): `Send related changes as one \`batch\`: one batch = one undo step; separate calls = separate undo steps.`
- `CLAUDE.md` 규칙 2: `연관된 변경 여러 개는 \`batch\` 하나로 보낸다. 쓰기 요청 하나(batch 포함)가 undo 한 단계다. \`transport undo\`는 직전 쓰기 요청 하나를 되돌린다. 사용자가 그 사이에 Live에서 편집했으면 그 편집이 먼저 되돌아가므로, undo는 사용자가 원할 때만 쓴다.`
- `handlers/batch.py` 첫머리: `batch: run several methods in order inside ONE job. The dispatcher brackets every write job with begin_undo_step / end_undo_step (end on the next tick), so the whole batch is one undo step. Ops that succeeded before a failure are not rolled back.`
- `api-findings.md` 정정 절 끝에 한 줄: `결정과 측정: docs/design/phase-1-undo.md, docs/undo-experiments.json.`
