#!/usr/bin/env bash
# Set up everything the follow-along exercises need (macOS and Linux).
#   ./setup.sh                 uses python3; set PYTHON=/path/to/python to choose another
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"

"$PY" - <<'CHECK'
import sys
if not ((3, 10) <= sys.version_info[:2] < (3, 14)):
    sys.exit(f"Python 3.10 to 3.13 is needed; found {sys.version.split()[0]}. Set PYTHON=/path/to/python3.12")
CHECK

echo "1/4  Creating the virtual environment in .venv"
[ -d .venv ] || "$PY" -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate
python -m pip install --quiet --upgrade pip

echo "2/4  Installing the packages (a few minutes the first time)"
python -m pip install --quiet -r requirements.txt

echo "3/4  Registering the notebook kernel \"Python (Kestrelmark)\""
python -m ipykernel install --user --name kestrelmark --display-name "Python (Kestrelmark)" >/dev/null

echo "4/4  Downloading the embedding model and checking the environment"
python -m kestrel_env.check

cat <<'DONE'

Ready. To start the notebooks:
    source .venv/bin/activate
    jupyter lab exercises/
Or open exercises/ in VS Code and pick the "Python (Kestrelmark)" kernel.
DONE
