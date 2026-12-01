#!/bin/bash
# Double-click to preview the new Snaphunters site on this Mac, the way Cloudflare Pages serves it.
# It opens in your browser at http://localhost:8000. Close this window to stop it.
cd "$(dirname "$0")" || exit 1
PORT=8000
while lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; do PORT=$((PORT + 1)); done
echo ""
echo "  Snaphunters preview is running at http://localhost:$PORT"
echo "  Close this window (or press Control-C) to stop it."
echo ""
( sleep 1; open "http://localhost:$PORT/" ) &
exec python3 preview.py "$PORT"
