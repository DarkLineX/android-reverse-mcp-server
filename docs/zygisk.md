# Zygisk Module Notes

AndroidMcp is Zygisk-first. ADB is only the bootstrap, deployment, logging and bridge channel.

## Current module shape

```text
android-zygisk/module/
  module.prop
  post-fs-data.sh
  service.sh
  bin/androidmcpctl
```

`androidmcpctl` is the temporary control plane until the native/Kotlin daemon is wired.

Supported commands:

```sh
/data/adb/modules/androidmcp/bin/androidmcpctl status
ANDROID_MCP_REQUEST='{"method":"zygisk.get_capabilities","params":{}}' /data/adb/modules/androidmcp/bin/androidmcpctl request
ANDROID_MCP_REQUEST='{"method":"app.get_package_info","params":{"package":"com.example"}}' /data/adb/modules/androidmcp/bin/androidmcpctl request
```

## Device-side package allowlist

Create this file to restrict direct device-side package access:

```sh
/data/adb/androidmcp/allowed_packages.txt
```

One package per line:

```text
com.example.target
com.example.second
```

If the file exists, App research methods reject packages not listed there.

## Deploy loop

1. Package `android-zygisk/module` as a Magisk module zip.
2. Install from Magisk.
3. Reboot the device.
4. Check `/data/local/tmp/androidmcp/service.log`.
5. Call `android.zygisk_status` from MCP.

## Current implemented service methods

- `zygisk.get_capabilities`
- `zygisk.get_selinux`
- `app.get_package_info`
- `app.get_signature_info`
- `app.get_manifest`
- `app.list_components`
- `app.list_permissions`
- `app.get_processes`
- `app.get_task_stack`
- `app.list_data_files`
- `app.read_file`
- `app.hash_file`
- `app.list_preferences`
- `app.describe_database`
- `app.list_loaded_libraries`
- `app.list_fds`
- `app.list_network_connections`

Several methods currently return raw command output. The next step is replacing raw dumpsys/ps output with stable structured parsers in the Kotlin service layer.
