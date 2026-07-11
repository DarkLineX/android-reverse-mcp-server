#!/system/bin/sh
set -eu

SRC=/data/local/tmp/androidmcp-module
DST=/data/adb/modules/androidmcp

if [ "$(id -u)" != "0" ]; then
  echo "device-install-module.sh must run as root" >&2
  exit 1
fi

if [ ! -d "$SRC" ]; then
  echo "source module directory missing: $SRC" >&2
  exit 2
fi

rm -rf "$DST"
mkdir -p /data/adb/modules
cp -R "$SRC" "$DST"

chmod -R 0755 "$DST"
chmod 0755 "$DST/bin/androidmcpctl"
chmod 0755 "$DST/action.sh"
chmod 0755 "$DST/service.sh"
chmod 0755 "$DST/post-fs-data.sh"
chmod 0755 "$DST/customize.sh"
chmod 0644 "$DST/module.prop"
chmod 0644 "$DST/zygisk/"*
chmod -R 0755 "$DST/webroot"

mkdir -p /data/adb/androidmcp
chmod 0700 /data/adb/androidmcp

echo "installed AndroidMcp module to $DST"
ls -la "$DST"
ls -la "$DST/zygisk"
