#!/system/bin/sh

MODDIR=${0%/*}
LOG_DIR=/data/local/tmp/androidmcp
LOG_FILE=$LOG_DIR/service.log

mkdir -p "$LOG_DIR"
echo "$(date '+%Y-%m-%dT%H:%M:%S%z') AndroidMcp service.sh starting" >> "$LOG_FILE"

if [ -x "$MODDIR/bin/androidmcpctl" ]; then
  "$MODDIR/bin/androidmcpctl" daemon >> "$LOG_FILE" 2>&1 &
else
  echo "$(date '+%Y-%m-%dT%H:%M:%S%z') missing $MODDIR/bin/androidmcpctl" >> "$LOG_FILE"
fi
