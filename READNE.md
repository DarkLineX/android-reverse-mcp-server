# AndroidMcp 规划文档

## 项目定位

AndroidMcp 是一个面向安全研究员的 Android MCP 服务。

它由电脑侧 MCP Server 和 Android 端 Zygisk 服务组成。电脑侧通过 MCP 协议把 Android 手机的状态查询能力和自动化操作能力暴露给 AI 工具；Android 端 Zygisk 服务运行在已 root 且启用 Magisk/Zygisk 的设备上，负责提供更底层、更稳定的状态采集与自动化执行能力。

AI 工具可以像调用普通工具一样，查询手机当前情况、阅读 App 运行信息、理解进程和界面状态，并在授权研究环境中执行精确自动化动作。

目标不是做一个普通的手机管理软件，也不是面向普通用户的远控工具，而是做一个面向安全研究、逆向分析、App 行为观察和 AI Agent 辅助分析的 Android 设备上下文与控制接口。

默认使用场景是假设用户拥有设备控制权，并且只在自有设备、实验设备、授权测试设备或明确授权的研究环境中使用。

典型接入对象：

- Claude Desktop
- Cursor
- Codex
- Cline
- Continue
- 自研安全研究 Agent 框架
- 任何支持 MCP 的桌面端或服务端 AI 工具

## 核心目标

1. 在电脑上运行一个 AndroidMcp Server。
2. MCP Client 可以发现并调用 AndroidMcp 暴露的工具。
3. AndroidMcp 可以连接一台或多台 Android 手机。
4. Android 端 Zygisk 服务是核心执行面，ADB 只作为安装、调试、兜底和桥接通道。
5. AI 工具可以查询手机当前状态、App 状态、进程状态、窗口状态、权限状态和文件状态。
6. AI 工具可以在授权范围内执行精确自动化操作。
7. 所有返回结果都尽量结构化，方便 AI 理解、推理和继续调用。
8. 对高风险能力做权限分级、确认机制和审计记录。

## 能力边界

AndroidMcp 应该包含三类能力：

### 1. 设备与系统查询能力

设备与系统查询能力用于让 AI 理解“现在手机是什么情况”。

例如：

- 当前连接了哪些 Android 设备。
- 手机是否亮屏、是否锁屏。
- 当前前台应用是什么。
- 当前页面的 Activity 是什么。
- 电量、充电、网络、系统版本等设备状态。
- 当前屏幕截图。
- 当前屏幕 UI 树。
- 当前通知列表。
- 指定应用是否安装、是否正在运行。

### 2. App 研究与阅读能力

App 研究与阅读能力用于让 AI 更精确地理解目标 App 的安装信息、运行状态、组件、权限、文件和行为。

例如：

- 查询目标 App 的包信息、签名、版本、安装路径。
- 查询 manifest 组件，包括 Activity、Service、Receiver、Provider。
- 查询目标 App 请求的权限和实际授予的权限。
- 查询目标 App 当前进程、线程、UID、SELinux context。
- 查询目标 App 当前窗口、Activity、任务栈。
- 读取目标 App 可访问或授权范围内的文件信息。
- 在 root 授权下读取 App 私有目录元数据或指定文件。
- 查询 shared preferences、databases、cache 目录结构。
- 查询网络连接、打开的文件、加载的 so 库。
- 记录 App 前后台切换、组件启动、进程创建等事件。

### 3. 自动化能力

自动化能力用于让 AI 在手机上执行动作。

例如：

- 点按坐标。
- 点按指定文本或控件。
- 滑动屏幕。
- 输入文本。
- 按返回键、主页键、最近任务键。
- 打开指定应用。
- 启动指定 Activity。
- 清除输入框。
- 长按、双击。
- 等待页面变化。
- 组合执行一组动作。

自动化能力是项目必须支持的核心能力，但需要清楚区分风险等级。

## 整体架构

```text
AI Tool / MCP Client
        |
        | MCP protocol
        v
AndroidMcp Server on PC
        |
        | Device adapter
        v
ADB / Zygisk Bridge / Local Socket / HTTP / WebSocket
        |
        v
Android Zygisk Service
        |
        | system state / UI state / automation executor
        |
        v
Android Phone
```

电脑侧 MCP Server 是 AI 工具入口；Android 端 Zygisk 服务是设备侧能力核心。ADB 仍然可以作为安装、调试、日志、文件传输和兜底自动化通道。

## 推荐实现路线

### 第一阶段：Zygisk 服务最小闭环

目标是先跑通 MCP 到 Android 端 Zygisk 服务的完整链路，并验证安全研究核心能力。

这一阶段需要一台已 root、已启用 Magisk/Zygisk 的测试设备。ADB 只负责安装、推送、启动、日志和端口转发，不作为核心能力来源。

优先实现：

- Zygisk 模块加载和版本上报。
- Android 端本地服务启动。
- MCP Server 通过 ADB forward 或 local socket 连接 Zygisk 服务。
- 查询 root 状态、SELinux 状态、模块状态。
- 查询目标 App 包信息、UID、进程、Activity、安装路径。
- 查询目标 App manifest 组件和权限。
- 截图、前台窗口、当前 Activity。
- 基础自动化：点击、滑动、输入、按键。
- 审计日志：记录每次 MCP 调用、目标包名、参数和结果。

第一阶段的价值是证明“AI 工具可以通过 MCP 精确读取和操作 root Android 研究设备”。

### 第二阶段：App 信息阅读和行为观察

目标是让 AI 能围绕目标 App 做稳定、结构化的安全研究辅助分析。

优先实现：

- 查询 App 私有目录树。
- 读取指定文件元数据、哈希和小文件内容。
- 查询 SQLite 数据库表结构。
- 查询 SharedPreferences key 列表。
- 查询进程加载的 native library。
- 查询打开的文件描述符。
- 查询网络连接。
- 记录 Activity、Service、Receiver、Provider 使用痕迹。
- 记录进程创建、退出、前后台切换。
- 输出适合 AI 阅读的 App 状态摘要。

### 第三阶段：UI 语义理解和精确自动化

目标是让 AI 不只看到截图，还能拿到结构化 UI 信息，并能对目标控件执行精确动作。

优先实现：

- 获取当前页面 UI 树。
- 根据文本查找控件。
- 根据 resource-id 查找控件。
- 根据 content-desc 查找控件。
- 点击指定 UI 节点。
- 等待指定文本出现。
- 等待 Activity 切换。
- 返回页面摘要，降低 AI 处理成本。
- 将动作和页面变化关联成审计轨迹。

这一阶段可以组合使用：

- AccessibilityService。
- UIAutomator。
- Zygisk 侧窗口和进程观察。
- ADB 兜底命令。

### 第四阶段：Zygisk 深度能力

目标是把手机端能力做成 Zygisk 模块，在 root/Magisk 环境下提供更强的设备状态查询和自动化执行能力。

Zygisk 服务建议拆成两层：

- Native Zygisk 模块：负责注入时机、进程内桥接、底层能力入口。
- Android 端控制服务：负责权限策略、状态采集、自动化执行、日志和通信。

电脑侧 MCP Server 可以通过以下方式连接 Zygisk 服务：

- ADB port forward + local socket。
- ADB shell 调用本地命令。
- 仅本机可访问的 HTTP/WebSocket。
- 后续可选局域网连接，但默认不暴露公网。

可加入能力：

- NotificationListener，读取通知。
- UsageStats，获取应用使用状态。
- AccessibilityService，提供稳定 UI 节点和控件级动作。
- Root shell bridge，执行需要 root 的系统级查询或操作。
- 进程级状态感知，辅助判断前台应用、Activity、窗口变化。
- 屏幕状态实时推送。
- 自动化动作执行结果回传。

普通 Android Agent App 可以保留为非 root 设备的降级方案，但本项目主线按 Zygisk 服务设计。

### 第五阶段：Agent 工作流能力

目标是让 AI 能完成更长链路的手机任务。

例如：

- 打开 App，等待页面加载，读取 UI，点击目标，输入内容，确认结果。
- 在不同 App 之间切换并完成任务。
- 根据页面变化自动重试。
- 记录每一步截图、UI 树和动作结果。
- 支持任务级超时、取消和回滚策略。

## MCP 工具规划

### 设备工具

| 工具名 | 作用 |
| --- | --- |
| `android.list_devices` | 列出当前可用 Android 设备 |
| `android.get_device_info` | 获取设备型号、系统版本、SDK、分辨率 |
| `android.select_device` | 选择默认操作设备 |
| `android.get_device_state` | 获取设备综合状态 |

### 状态查询工具

| 工具名 | 作用 |
| --- | --- |
| `android.get_battery_state` | 获取电量和充电状态 |
| `android.get_screen_state` | 获取亮屏、锁屏、方向等状态 |
| `android.get_foreground_app` | 获取当前前台应用和 Activity |
| `android.get_network_state` | 获取 Wi-Fi、移动网络、IP 等状态 |
| `android.list_packages` | 获取已安装应用列表 |
| `android.get_notifications` | 获取通知概要 |

### App 研究工具

| 工具名 | 作用 |
| --- | --- |
| `android.app.get_package_info` | 查询包名、版本、UID、安装路径、数据目录 |
| `android.app.get_signature_info` | 查询签名证书摘要、签名方案和证书主体信息 |
| `android.app.get_manifest` | 获取解析后的 manifest 摘要 |
| `android.app.list_components` | 列出 Activity、Service、Receiver、Provider |
| `android.app.list_permissions` | 查询请求权限、授予权限和保护级别 |
| `android.app.get_processes` | 查询目标 App 当前进程、PID、UID、SELinux context |
| `android.app.get_task_stack` | 查询目标 App 相关任务栈和 Activity 栈 |
| `android.app.list_data_files` | 列出目标 App 数据目录文件树 |
| `android.app.read_file` | 读取授权范围内的目标文件内容 |
| `android.app.hash_file` | 计算目标文件哈希 |
| `android.app.list_databases` | 列出 SQLite 数据库 |
| `android.app.describe_database` | 查询数据库表结构和索引 |
| `android.app.list_preferences` | 列出 SharedPreferences 文件和 key |
| `android.app.list_loaded_libraries` | 查询进程加载的 so 库 |
| `android.app.list_fds` | 查询进程打开的文件描述符 |
| `android.app.list_network_connections` | 查询进程网络连接 |
| `android.app.summarize` | 生成目标 App 当前研究摘要 |

### 视觉与 UI 工具

| 工具名 | 作用 |
| --- | --- |
| `android.take_screenshot` | 截取当前屏幕 |
| `android.get_ui_tree` | 获取当前页面 UI 树 |
| `android.find_ui_node` | 按文本、id、描述查找 UI 节点 |
| `android.describe_screen` | 返回适合 AI 阅读的页面摘要 |
| `android.wait_for_ui` | 等待指定文本、控件或 Activity 出现 |

### 自动化工具

| 工具名 | 作用 |
| --- | --- |
| `android.tap` | 点击坐标 |
| `android.tap_node` | 点击指定 UI 节点 |
| `android.long_press` | 长按坐标或节点 |
| `android.swipe` | 滑动屏幕 |
| `android.input_text` | 输入文本 |
| `android.clear_text` | 清空当前输入框 |
| `android.press_key` | 发送返回、主页、回车等按键 |
| `android.open_app` | 打开指定应用 |
| `android.start_activity` | 启动指定 Activity |
| `android.close_app` | 关闭指定应用 |
| `android.run_steps` | 批量执行一组自动化步骤 |

### Zygisk 服务工具

| 工具名 | 作用 |
| --- | --- |
| `android.zygisk_status` | 查询 Zygisk 服务是否在线、版本、权限状态 |
| `android.zygisk_restart_service` | 重启 Android 端服务 |
| `android.zygisk_get_capabilities` | 查询当前设备支持哪些 root/Zygisk 能力 |
| `android.zygisk_get_processes` | 查询应用进程状态 |
| `android.zygisk_get_windows` | 查询当前窗口和焦点信息 |
| `android.zygisk_get_selinux` | 查询 SELinux 状态和当前上下文 |
| `android.zygisk_exec_root` | 执行经过策略允许的 root 命令 |

### 行为观察工具

| 工具名 | 作用 |
| --- | --- |
| `android.observe.start` | 开始观察指定包名的行为 |
| `android.observe.stop` | 停止观察 |
| `android.observe.get_events` | 拉取 Activity、进程、文件、网络等事件 |
| `android.observe.clear_events` | 清空观察缓存 |
| `android.observe.export_trace` | 导出一次研究会话的结构化轨迹 |

## 第一版最小闭环

第一版建议先做成能被 AI 工具真实使用的闭环：

1. 电脑启动 AndroidMcp MCP Server。
2. MCP Client 能发现 AndroidMcp 工具。
3. 测试手机已 root，并启用 Magisk/Zygisk。
4. AndroidMcp Zygisk 模块能加载并启动本地服务。
5. MCP Server 能连接 Android 端 Zygisk 服务。
6. `android.zygisk_status` 能返回模块和 root 状态。
7. `android.app.get_package_info` 能读取目标 App 基础信息。
8. `android.app.list_components` 能读取目标 App 组件。
9. `android.app.list_permissions` 能读取目标 App 权限。
10. `android.take_screenshot` 能返回当前截图路径或图片内容。
11. `android.get_foreground_app` 能返回当前前台应用。
12. `android.tap`、`android.swipe`、`android.input_text`、`android.press_key` 能执行基础自动化。

完成这些后，AI 工具就可以开始辅助安全研究员阅读 App 状态并执行基础交互。

## Android 端 Zygisk 服务设计

Zygisk 服务是 AndroidMcp 的增强能力核心。它只面向用户自己控制的 root 设备，不做静默隐藏、不绕过用户授权、不默认开放远程控制。

### 模块组成

```text
android-zygisk/
  module/
    module.prop
    service.sh
    post-fs-data.sh
    zygisk/
      arm64-v8a.so
      armeabi-v7a.so
  native/
    zygisk_entry.cpp
    bridge.cpp
    ipc.cpp
    logging.cpp
  service/
    app/
      AndroidMcpService.kt
      AutomationExecutor.kt
      StateCollector.kt
      PermissionPolicy.kt
      LocalTransport.kt
```

### 职责划分

Native Zygisk 模块负责：

- 在 Zygisk 环境中加载模块。
- 初始化本地 IPC 通道。
- 提供必要的底层桥接能力。
- 暴露模块版本、运行状态和能力列表。

AndroidMcpService 负责：

- 接收电脑侧 MCP Server 的请求。
- 校验权限级别和工具调用策略。
- 查询系统状态、窗口状态、应用状态。
- 调用自动化执行器完成点击、滑动、输入等动作。
- 返回结构化结果。
- 写入审计日志。

电脑侧 MCP Server 负责：

- 对 AI 工具暴露 MCP 工具。
- 管理设备连接和超时。
- 把 MCP 调用转换成 Zygisk 服务请求。
- 在 Zygisk 服务不可用时降级到 ADB 能力。

### 通信方式

推荐优先级：

1. ADB port forward + Android 本地 socket。
2. ADB shell 调用本地 client 命令。
3. Android 本地 HTTP/WebSocket，仅绑定 `127.0.0.1`。
4. 局域网 HTTP/WebSocket，必须显式开启并配置访问令牌。

默认不支持公网访问。

### Zygisk 能力边界

Zygisk 路线可以做更多事情，但仍然需要明确边界：

- 可以增强状态采集和自动化稳定性。
- 可以辅助获取前台进程、窗口、系统状态。
- 可以执行 root-only 查询或操作。
- 不默认读取用户隐私数据原文。
- 不默认修改第三方 App 数据。
- 不做规避检测、隐藏自身、绕过支付或风控等能力。
- 不做后台静默执行高风险动作。

## 数据结构建议

### 设备信息

```json
{
  "device_id": "emulator-5554",
  "manufacturer": "Google",
  "model": "Pixel 8",
  "android_version": "15",
  "sdk": 35,
  "screen": {
    "width": 1080,
    "height": 2400,
    "density": 440
  }
}
```

### 截图结果

```json
{
  "device_id": "emulator-5554",
  "image_path": "artifacts/screenshots/emulator-5554/2026-07-11T10-00-00.png",
  "width": 1080,
  "height": 2400,
  "captured_at": "2026-07-11T10:00:00+08:00"
}
```

### UI 节点

```json
{
  "node_id": "node_12",
  "text": "登录",
  "resource_id": "com.example:id/login",
  "content_desc": null,
  "class_name": "android.widget.Button",
  "clickable": true,
  "enabled": true,
  "bounds": {
    "left": 120,
    "top": 840,
    "right": 960,
    "bottom": 920
  }
}
```

### 自动化动作结果

```json
{
  "device_id": "emulator-5554",
  "action": "tap",
  "success": true,
  "duration_ms": 138,
  "before": {
    "foreground_package": "com.example"
  },
  "after": {
    "foreground_package": "com.example"
  }
}
```

### Zygisk 服务状态

```json
{
  "device_id": "emulator-5554",
  "zygisk": {
    "available": true,
    "module_version": "0.1.0",
    "service_running": true,
    "root_available": true,
    "transport": "adb_forward_local_socket"
  },
  "capabilities": [
    "state.device",
    "state.window",
    "automation.input",
    "automation.keyevent",
    "root.shell"
  ]
}
```

### App 包信息

```json
{
  "package": "com.example.app",
  "uid": 10234,
  "version_name": "1.2.3",
  "version_code": 123,
  "source_dir": "/data/app/~~hash/com.example.app/base.apk",
  "data_dir": "/data/user/0/com.example.app",
  "native_library_dir": "/data/app/~~hash/com.example.app/lib/arm64",
  "enabled": true,
  "debuggable": false
}
```

### App 组件摘要

```json
{
  "package": "com.example.app",
  "activities": [
    {
      "name": "com.example.app.MainActivity",
      "exported": true,
      "permission": null
    }
  ],
  "services": [],
  "receivers": [],
  "providers": []
}
```

### App 进程信息

```json
{
  "package": "com.example.app",
  "processes": [
    {
      "pid": 12345,
      "process_name": "com.example.app",
      "uid": 10234,
      "selinux_context": "u:r:untrusted_app:s0:c123,c456",
      "foreground": true
    }
  ]
}
```

## 权限模型

AndroidMcp 需要明确区分几种不同的权限来源，不能简单理解成“电脑端 shell 有 root 就能控制手机的一切”。

### 1. 电脑端 shell 权限

电脑端 shell 指运行 AndroidMcp Server 的终端权限。

在 Windows 上通常是普通 PowerShell 或 CMD；在 Linux/macOS 上可能是普通用户 shell 或 root shell。

电脑端 shell 权限主要影响：

- 是否能访问 ADB 可执行文件。
- 是否能读取和写入本地配置、日志、截图目录。
- 是否能绑定某些端口。
- 是否能安装驱动或修改系统级配置。

一般情况下，AndroidMcp 不应该强制要求电脑端 shell 使用管理员/root 权限运行。长期用管理员/root 跑 MCP Server 会放大风险，因为 AI 工具调用的每一个本地命令都可能继承高权限。

推荐策略：

- 默认使用普通用户权限运行 AndroidMcp Server。
- 只有安装驱动、配置 ADB、修改系统服务时才临时使用管理员/root 权限。
- 不把电脑端 root/admin 作为 Android 自动化能力的默认前提。

### 2. ADB 授权

ADB 授权是安装、调试、日志、文件传输和端口转发通道，不是 AndroidMcp 的核心能力来源。

只要手机开启 USB 调试，并在手机上确认允许当前电脑调试，电脑端就可以通过 ADB 完成 Zygisk 模块部署、服务调试、日志读取和通信桥接。

ADB 可以支持：

- 查询设备信息。
- 截图。
- 获取前台 Activity。
- 执行点击、滑动、输入。
- 发送按键事件。
- 启动应用或 Activity。
- 拉取部分可访问文件。
- 通过 port forward 连接 Android 端 Zygisk 服务。

但 ADB 不能自动绕过 Android 应用沙箱，也不能读取所有 App 私有数据。

### 3. Android shell 权限

`adb shell` 进入的是 Android 设备上的 shell 用户环境，通常是 `shell` 用户，不是 root。

它能做的事情比普通 App 多，但仍然受 Android 系统限制。

例如：

- 可以执行 `input tap`、`input swipe`。
- 可以执行 `screencap`。
- 可以读取部分系统状态。
- 可以通过 `dumpsys` 查询系统服务信息。
- 不能随意读取其他 App 的私有目录。
- 不能绕过受保护系统权限。

### 4. Android 设备 root 权限

Android 设备 root 指手机本身已经 root，并且 `adb root` 或 `su` 可用。

设备 root 可以扩展能力，例如：

- 读取更多系统文件。
- 修改系统设置。
- 操作 App 私有数据。
- 执行更底层的自动化和调试操作。
- 绕过部分普通 Android 权限限制。

对于本项目主线，root/Magisk/Zygisk 是第一版必需条件。非 root 能力只作为降级或辅助方案。

推荐策略：

- 项目主线 Android 端按 root/Magisk/Zygisk 设备设计。
- 电脑侧 MCP Server 仍保留 ADB 引导、调试和降级能力。
- 检测设备是否 root，并把 root-only 能力单独标记。
- 所有 root-only 高风险工具默认关闭。
- root-only 高风险工具调用前需要明确授权。

### 5. Zygisk 权限

Zygisk 服务运行在 root/Magisk 环境下，权限更高，风险也更高。

它主要影响：

- 能否启动 Android 端常驻服务。
- 能否访问更底层的系统状态。
- 能否执行 root shell 命令。
- 能否做普通 ADB 做不到的系统级操作。

设计要求：

- Zygisk 服务必须能上报自身状态和版本。
- 所有 root 能力必须在 capability 列表中显式声明。
- 高风险 root 能力必须默认关闭。
- 每次 root 操作都必须写审计日志。
- MCP Server 应该能配置允许的 capability 白名单。

### 6. 手机端普通权限

即使使用 Zygisk，部分能力仍建议通过 Android 正常权限体系完成，而不是全部走 root。

关键权限包括：

- AccessibilityService：读取 UI 结构、执行控件级点击、观察页面变化。
- NotificationListener：读取通知。
- UsageStats：获取应用使用状态。
- 前台服务权限：让 Agent 更稳定地运行。
- 悬浮窗权限：可选，用于辅助交互提示。

这些权限有明确的系统授权界面，更适合做用户可理解、可关闭的能力开关。

## 能力与权限关系

| 能力 | 普通电脑 shell | ADB 授权 | Zygisk 服务 | Android 普通权限 | Android root |
| --- | --- | --- | --- | --- | --- |
| 设备列表 | 需要 | 需要 | 不需要 | 不需要 | 不需要 |
| 设备基础信息 | 需要 | 需要 | 可选 | 不需要 | 不需要 |
| 截图 | 需要 | 需要 | 可选 | 可选 | 不需要 |
| 坐标点击、滑动、输入 | 需要 | 需要 | 推荐 | 可选 | 不需要 |
| UI 树 | 需要 | 可用但不稳定 | 推荐 | 推荐无障碍 | 不需要 |
| 窗口和进程状态 | 需要 | 部分可用 | 推荐 | 部分可用 | 推荐 |
| 通知读取 | 需要 | 不稳定 | 可选 | 需要通知权限 | 可选 |
| App 私有数据读取 | 需要 | 不够 | 可做但默认关闭 | 不够 | 通常需要 |
| 系统级修改 | 需要 | 部分可用 | 可做但默认关闭 | 部分可用 | 通常需要 |

## 安全设计

自动化能力必须支持安全分级。

### Level 0：只读查询

允许：

- 查询设备状态。
- 截图。
- 获取 UI 树。
- 查询前台应用。

适合作为默认模式。

### Level 1：普通自动化

允许：

- 点击。
- 滑动。
- 输入文本。
- 按返回键。
- 打开应用。

适合用户明确允许 AI 操作手机时开启。

### Level 2：敏感自动化

需要额外确认：

- 发送消息。
- 提交表单。
- 支付相关页面操作。
- 删除内容。
- 安装或卸载应用。
- 修改系统设置。
- 读取目标 App 私有目录内容。
- 导出数据库、配置文件、缓存文件。
- 执行 root shell 命令。

### Level 3：禁止或默认关闭

默认不实现或不开放：

- 读取短信、联系人、相册原始内容。
- 绕过用户授权或系统安全边界。
- 后台静默执行高风险操作。
- 远程公网暴露控制接口。
- 隐藏模块、规避检测、绕过风控。

### 安全研究使用边界

项目面向安全研究员，但仍然需要明确使用边界：

- 只用于自有设备、实验设备、授权测试设备或明确授权的研究环境。
- 默认要求用户显式指定目标包名。
- 文件读取、数据库读取、root 命令执行必须绑定目标包名或明确路径。
- 高风险能力必须支持 allowlist。
- 导出的研究数据必须记录来源、时间、设备和目标包名。
- 不提供用于隐藏模块、逃避检测、绕过支付、绕过风控或未经授权读取第三方数据的默认能力。

## 审计与可观测性

为了方便调试和避免 AI 误操作，建议记录：

- 每次 MCP 工具调用。
- 调用参数。
- 目标设备。
- 目标包名。
- 调用来源 MCP Client。
- 动作前截图。
- 动作后截图。
- 动作耗时。
- 成功或失败原因。
- 是否命中敏感操作。
- root 命令和文件读取摘要。

日志建议默认保存在本地，并支持配置开关。

## 建议项目结构

```text
AndroidMcp/
  READNE.md
  server/
    android_mcp/
      __init__.py
      server.py
      config.py
      adb.py
      devices.py
      security.py
      artifacts.py
      tools/
        device_tools.py
        state_tools.py
        screenshot_tools.py
        ui_tools.py
        automation_tools.py
      models/
        device.py
        ui.py
        action.py
        errors.py
    tests/
  android-zygisk/
    module/
      module.prop
      service.sh
      post-fs-data.sh
      zygisk/
    native/
      zygisk_entry.cpp
      bridge.cpp
      ipc.cpp
      logging.cpp
    service/
      app/
        AndroidMcpService.kt
        AutomationExecutor.kt
        StateCollector.kt
        PermissionPolicy.kt
        LocalTransport.kt
  android-agent/
    app/              # 非 root 降级方案，可选
  docs/
    mcp-tools.md
    permissions.md
    safety.md
    zygisk.md
    examples.md
  artifacts/
    screenshots/
    logs/
```

## 技术选型建议

### 电脑侧 MCP Server

建议优先使用 Python：

- MCP Server 开发快。
- 调用 ADB 简单。
- 适合快速封装工具。
- 方便写测试和本地调试。

### 手机侧 Android Agent

主线建议使用 Zygisk + Kotlin/NDK：

- Native 层使用 C++ 实现 Zygisk 模块入口和 IPC 桥接。
- Android 服务层使用 Kotlin 实现状态采集、自动化执行和权限策略。
- 构建产物按 Magisk 模块格式打包。
- 通过 ADB 安装、推送、重启服务和读取日志。
- 普通 Android Agent App 仅作为非 root 设备的降级方案。

Kotlin 服务层适合处理：

- 适合开发原生 Android Service。
- 方便接入 AccessibilityService、NotificationListener、UsageStats。
- 后续可以扩展实时推送和更稳定的 UI 自动化。

C++ Native 层适合处理：

- Zygisk 模块加载。
- 本地 socket 或 Binder bridge。
- 低层状态采集入口。
- 与 root shell bridge 交互。

## 初版验收标准

第一版可以用以下标准验收：

- MCP Client 能发现 AndroidMcp 工具。
- 能列出当前连接的 Android 设备。
- Magisk/Zygisk 设备能加载 AndroidMcp 模块。
- 能查询 Zygisk 服务状态、root 状态和 SELinux 状态。
- 能查询设备基础状态。
- 能查询目标 App 包信息、签名、组件、权限。
- 能查询目标 App 进程、前台 Activity 和任务栈。
- 能截图。
- 能获取当前前台应用。
- 能点击、滑动、输入、按返回键。
- 手机未连接、ADB 未安装、设备未授权时有明确错误。
- 每次自动化动作都有结果返回。
- 每次敏感读取和 root 操作都有审计日志。
- 文档说明如何配置 MCP Client。

Zygisk 增强版验收标准：

- Magisk/Zygisk 设备能加载 AndroidMcp 模块。
- `android.zygisk_status` 能返回模块版本、服务状态、root 状态。
- MCP Server 能通过 ADB forward 或本地 socket 调用 Android 端服务。
- Zygisk 服务不可用时，MCP Server 能给出明确错误或降级到 ADB。
- root-only capability 能被列出，并且默认关闭高风险能力。
- 自动化动作能记录审计日志。

## 下一步

建议下一步直接按 Zygisk-first 实现最小版本：

1. 初始化 `server/` Python MCP Server。
2. 设计 `DeviceTransport` 抽象，先实现 `AdbBootstrapTransport` 和 `ZygiskTransport`。
3. 初始化 `android-zygisk/` Magisk 模块目录。
4. 实现 Zygisk 模块状态上报。
5. 实现 Android 端本地服务和本地 socket 通信。
6. 实现 `android.zygisk_status`。
7. 实现 `android.app.get_package_info`。
8. 实现 `android.app.list_components`。
9. 实现 `android.app.list_permissions`。
10. 实现截图和基础自动化。
11. 写 MCP Client 配置示例。
12. 用一台 root 真机验证完整调用链路。
