#!/bin/bash
set -e
cd /home/user/leonxlnx/earshot
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -c "import torch" 2>/dev/null || nice -n 15 .venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
nice -n 15 .venv/bin/pip install -e ".[mcp]"
echo INSTALL_DONE
