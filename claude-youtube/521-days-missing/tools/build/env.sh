# Sourced by the scripts in this folder. Every path can be overridden from the environment.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$ROOT"
WORK="${WORK:-$ROOT/out/work}"; mkdir -p "$WORK"          # logs and pass files
GFXPY="${GFXPY:-python3}"                                 # a Python with requirements/gfx.txt
export NODE_PATH="${NODE_PATH:-$(npm root -g 2>/dev/null)}"
export NUMBA_NUM_THREADS="${NUMBA_NUM_THREADS:-2}"
