#!/system/bin/sh

MODDIR=${0%/*}
mkdir -p /data/local/tmp/androidmcp
chmod 0700 /data/local/tmp/androidmcp
mkdir -p /data/adb/androidmcp
chmod 0700 /data/adb/androidmcp
echo "$(date '+%Y-%m-%dT%H:%M:%S%z') AndroidMcp post-fs-data" >> /data/local/tmp/androidmcp/service.log
