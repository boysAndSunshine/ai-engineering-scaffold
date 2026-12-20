#!/usr/bin/env bash
# 本地等效 CI（C-F05）：按 workflow 的任务顺序在本地执行，退出码即结论。
# 用法：bash scripts/ci-local.sh
set -euo pipefail

C_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REPOS="$(cd "$C_ROOT/.." && pwd)"
VENV="$REPOS/../.venv/bin/python"
A="$REPOS/ai-assistant"
B="$REPOS/rag-knowledge-base"

step() { printf '\n\033[1;34m==> %s\033[0m\n' "$1"; }

step "[1/8] C: template-test (pytest)"
(cd "$C_ROOT/templates/backend-fastapi" && "$VENV" -m pytest -q)

step "[2/8] C: compose-config (docker compose config -q)"
docker compose -f "$C_ROOT/docker/docker-compose.yml" config -q

step "[3/8] C: standards-check"
for f in architecture.md code-style.md git-workflow.md openapi.md environment-config.md ci.md; do
  test -f "$C_ROOT/docs/standards/$f" || { echo "missing docs/standards/$f"; exit 1; }
done
echo "standards ok"

step "[4/8] A: backend-test (pytest)"
(cd "$A/backend" && "$VENV" -m pytest -q)

step "[5/8] A: frontend lint + type-check + format:check + build:h5"
(cd "$A/frontend" && npm run lint && npm run type-check && npm run format:check && npm run build:h5)

step "[6/8] A: admin build"
(cd "$A/admin" && npm run build)

step "[7/8] A: desktop-check (node --check)"
node --check "$A/desktop/main.js"
node --check "$A/desktop/preload.js"
echo "desktop syntax ok"

step "[8/8] B: backend-test (pytest)"
(cd "$B" && "$VENV" -m pytest -q)

printf '\n\033[1;32mCI LOCAL: ALL GREEN\033[0m\n'
