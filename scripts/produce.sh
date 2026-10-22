#!/usr/bin/env bash
# Ableton을 조작하는 작업 세션을 Fable 5.1로 연다. (이 폴더의 기본 모델은 개발용 Opus 5.5)
set -euo pipefail
cd "$(dirname "$0")/.."
exec claude --model claude-fable-5-1 "$@"
