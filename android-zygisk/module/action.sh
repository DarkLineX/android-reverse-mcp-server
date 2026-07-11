#!/system/bin/sh

MODDIR=${0%/*}
CTL="$MODDIR/bin/androidmcpctl"

echo "AndroidMcp"
echo
echo "Module path: $MODDIR"
echo "Module version:"
grep -E '^(version|versionCode)=' "$MODDIR/module.prop" 2>/dev/null || true
echo
echo "Service status:"
if [ -x "$CTL" ]; then
  "$CTL" status
else
  echo "androidmcpctl is missing or not executable"
fi
echo
echo "Desktop WebUI:"
echo "  http://127.0.0.1:8765"
echo
echo "If opening from the phone, run this from the PC first:"
echo "  adb reverse tcp:8765 tcp:8765"
