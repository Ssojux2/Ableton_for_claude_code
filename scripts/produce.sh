#!/usr/bin/env bash
# Ableton을 조작하는 작업 세션을 Opus 5.6(effort high)로 연다.
set -euo pipefail
cd "$(dirname "$0")/.."
exec claude --model claude-opus-5-6 --effort high "$@"
