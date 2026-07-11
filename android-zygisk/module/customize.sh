SKIPUNZIP=0

ui_print "Installing AndroidMcp"

set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/service.sh" 0 0 0755
set_perm "$MODPATH/post-fs-data.sh" 0 0 0755
set_perm "$MODPATH/action.sh" 0 0 0755
set_perm "$MODPATH/bin/androidmcpctl" 0 0 0755

mkdir -p /data/adb/androidmcp
set_perm /data/adb/androidmcp 0 0 0700
