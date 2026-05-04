#!/bin/bash
# Force-stop hung ShopSight / RTSP preview (when Ctrl+C does nothing).

set +e
pkill -9 -f "detect_rtsp.py"       2>/dev/null
pkill -9 -f "scripts/detect_rtsp"  2>/dev/null
pkill -9 -f "shopsight.main"      2>/dev/null
pkill -9 -f "shopsight.ingestion"    2>/dev/null

echo "Done. Any matching Python RTSP scripts were signaled to quit."
echo "Still stuck? Activity Monitor → search Python → Force Quit,"
echo "or: killall -9 Python"
