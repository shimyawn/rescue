#!/usr/bin/env bash
set -e
if [ -f "$HOME/dream-env/bin/activate" ]; then
  source "$HOME/dream-env/bin/activate"
fi
pip install -q -r requirements.txt
echo "======================================================"
echo " LATTICE-C2 Tactical Rescue Commander -> http://127.0.0.1:8095"
echo "======================================================"
MOCK_MODE=${MOCK_MODE:-true} uvicorn rescue_server:app --host 127.0.0.1 --port 8095 --reload
