#!/system/bin/sh
set -eu

PACKAGE="${1:-android}"
CTL=/data/adb/modules/androidmcp/bin/androidmcpctl

if [ "$(id -u)" != "0" ]; then
  echo "device-smoke.sh must run as root" >&2
  exit 1
fi

if [ ! -x "$CTL" ]; then
  echo "androidmcpctl missing or not executable: $CTL" >&2
  exit 2
fi

echo "== status =="
"$CTL" status

echo "== capabilities =="
ANDROID_MCP_REQUEST='{"method":"zygisk.get_capabilities","params":{}}' "$CTL" request

echo "== selinux =="
ANDROID_MCP_REQUEST='{"method":"zygisk.get_selinux","params":{}}' "$CTL" request

echo "== package info: $PACKAGE =="
ANDROID_MCP_REQUEST="{\"method\":\"app.get_package_info\",\"params\":{\"package\":\"$PACKAGE\"}}" "$CTL" request

echo "== permissions: $PACKAGE =="
ANDROID_MCP_REQUEST="{\"method\":\"app.list_permissions\",\"params\":{\"package\":\"$PACKAGE\"}}" "$CTL" request

echo "== processes: $PACKAGE =="
ANDROID_MCP_REQUEST="{\"method\":\"app.get_processes\",\"params\":{\"package\":\"$PACKAGE\"}}" "$CTL" request
