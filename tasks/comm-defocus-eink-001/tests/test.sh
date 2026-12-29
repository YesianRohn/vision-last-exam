#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "$0")" && pwd)"
ws="${VLE_WORKSPACE_DIR:-/workspace}"
logs="${VLE_LOG_DIR:-/logs/verifier}"
answer="${VLE_PRED_FILE:-$ws/answer.json}"
if [[ -z "${VLE_PRED_FILE:-}" && ! -f "$answer" && -f /logs/artifacts/answer.json ]]; then
    answer=/logs/artifacts/answer.json
fi
mkdir -p "$logs"
"${VLE_PYTHON:-python3}" -I "$here/evaluate.py" "$answer" "$logs/reward.txt" "$logs/report.json"
