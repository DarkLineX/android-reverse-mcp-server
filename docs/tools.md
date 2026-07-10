# Implemented MCP Tools

## Device

- `android.list_devices`
- `android.get_device_info`
- `android.get_foreground_app`

## Zygisk

- `android.zygisk_status`
- `android.zygisk_get_capabilities`
- `android.zygisk_get_selinux`

## App research

- `android.app.get_package_info`
- `android.app.get_signature_info`
- `android.app.get_manifest`
- `android.app.list_components`
- `android.app.list_permissions`
- `android.app.get_processes`
- `android.app.get_task_stack`
- `android.app.list_data_files`
- `android.app.read_file`
- `android.app.hash_file`
- `android.app.describe_database`
- `android.app.list_preferences`
- `android.app.list_loaded_libraries`
- `android.app.list_fds`
- `android.app.list_network_connections`

Not every Android-side method is fully implemented yet. Calls that require the future daemon return a structured Zygisk service error.

## Screenshot and automation

- `android.take_screenshot`
- `android.tap`
- `android.swipe`
- `android.input_text`
- `android.press_key`
