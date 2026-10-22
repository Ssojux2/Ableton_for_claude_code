# 진행 상황

## Phase 0 — 확인 실험 (완료, 2026-10-22)

- 결과: `docs/api-findings.md`, `docs/probe-results.json`

## Phase 1 — Bridge·MCP 핵심 (완료, 2026-10-22)

- 설계: `docs/design/phase-1.md`, `docs/design/phase-1-undo.md`
- 에스컬레이션: `docs/escalations/001-batch-undo-duplicate-track.md`(undo 단계)
- 자동 검증:
  - Remote Script 오프라인 테스트 40개 통과
  - MCP 테스트 68개 통과
  - Live smoke 31/31 통과
  - undo 실험: `deferred_end`에서 s7(batch 안의 복제)만 단계가 나뉜다. 도구 설명에 적어 두었다.
- 사용자 확인:
  - Claude Code 세션에서 클립 생성 동작 확인
  - Cmd+Z 한 번에 되돌아감 확인
  - 확인 안 함: `delete_track` 허락 요청(`permissions.ask`). 사용자 판단으로 생략하고 진행한다.
- 조작 모델: Opus 5.5(effort high). 계획·에스컬레이션은 Fable 5.1.

## Phase 2 — 작곡·편곡 (구현·자동 검증 완료, 2026-10-22)

- 설계: `docs/design/phase-2.md`(fable-planner)
- 구현:
  - `mcp_server/src/ableton_cc/theory/`(표준 라이브러리만 사용)
  - 도구 6개: `compose_chords`, `compose_drums`, `compose_bass`, `compose_melody`, `transform_notes`, `arrange_sections`(합계 38개)
  - batch 안에서 compose를 펼치는 확장
  - `.claude/skills/ableton-compose/SKILL.md`
  - Remote Script는 바꾸지 않았다.
- 자동 검증:
  - MCP 테스트 170개 통과(theory 82개 포함)
  - `scripts/smoke_compose.py` 10/10 통과(+ info 1)
  - `scripts/smoke_live.py` 31/31 통과
- 설계와 다른 점: `compose_melody`의 마지막 음은 설계대로 가장 가까운 코드 루트로 가므로 `max_leap`을 넘을 수 있다(테스트에 주석).
- 남은 사용자 확인:
  - Claude Code 세션에서 "90BPM lo-fi 8마디: 드럼·베이스·Rhodes 코드"를 시켜 본다. batch 하나로 되고, Cmd+Z 한 번에 트랙 세 개까지 사라져야 한다.
  - 이어서 "코드를 반음 올려서 verse·chorus로 Arrangement에 깔아줘"를 시켜 본다.

