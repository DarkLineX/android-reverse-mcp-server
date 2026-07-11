from __future__ import annotations

import json
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from android_mcp import __version__
from android_mcp.config import ServerConfig
from android_mcp.errors import AndroidMcpError
from android_mcp.server import AndroidMcpServer


class WebState:
    def __init__(self) -> None:
        self.reload()

    def reload(self) -> None:
        self.config = ServerConfig.from_env()
        self.server = AndroidMcpServer(self.config)


class AndroidMcpWebHandler(BaseHTTPRequestHandler):
    state: WebState

    def do_GET(self) -> None:  # noqa: N802
        route = urlparse(self.path)
        if route.path == "/":
            self._send_html(INDEX_HTML)
            return
        if route.path == "/api/config":
            self._send_json({"ok": True, "config": self.state.config.public_dict()})
            return
        if route.path == "/api/tools":
            self._send_json({"ok": True, "tools": self.state.server.registry.list_tools()})
            return
        if route.path == "/api/status":
            self._send_json(self._status())
            return
        if route.path == "/api/audit":
            query = parse_qs(route.query)
            limit = int(query.get("limit", ["100"])[0])
            self._send_json({"ok": True, "events": self._audit_events(limit)})
            return
        self._send_json({"ok": False, "error": "not_found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:  # noqa: N802
        route = urlparse(self.path)
        if route.path == "/api/config":
            body = self._read_json()
            current = self.state.config.public_dict()
            current.update(body)
            if isinstance(current.get("allowed_packages"), str):
                current["allowed_packages"] = [
                    item.strip()
                    for item in current["allowed_packages"].split(",")
                    if item.strip()
                ]
            ServerConfig.write_config_file(self.state.config.config_path, current)
            self.state.reload()
            self._send_json({"ok": True, "config": self.state.config.public_dict()})
            return
        if route.path == "/api/tool":
            body = self._read_json()
            name = str(body.get("name") or "")
            arguments = body.get("arguments") or {}
            try:
                result = self.state.server.registry.call(name, arguments)
                self.state.server.audit.record(
                    tool=name,
                    arguments=arguments,
                    result=result,
                )
                self._send_json({"ok": True, "result": result})
            except AndroidMcpError as exc:
                self.state.server.audit.record(
                    tool=name,
                    arguments=arguments,
                    error=exc.to_result().get("error"),
                )
                self._send_json(exc.to_result(), HTTPStatus.BAD_REQUEST)
            return
        self._send_json({"ok": False, "error": "not_found"}, HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write("webui " + format % args + "\n")

    def _status(self) -> dict:
        config = self.state.config
        devices: list[dict] = []
        devices_error = None
        try:
            devices = [device.to_dict() for device in self.state.server.adb.list_devices()]
        except AndroidMcpError as exc:
            devices_error = exc.to_result().get("error")

        selected = config.default_device_id or (devices[0]["device_id"] if devices else None)
        zygisk = None
        zygisk_error = None
        if selected:
            try:
                zygisk = self.state.server.zygisk.status(device_id=selected)
            except AndroidMcpError as exc:
                zygisk_error = exc.to_result().get("error")

        return {
            "ok": True,
            "server": {
                "name": "AndroidMcp",
                "version": __version__,
            },
            "config": config.public_dict(),
            "devices": devices,
            "selected_device": selected,
            "devices_error": devices_error,
            "zygisk": zygisk,
            "zygisk_error": zygisk_error,
            "artifacts": {
                "audit_log": os.path.abspath(
                    os.path.join(config.artifacts_dir, "logs", "audit.jsonl"),
                ),
                "magisk_zip": os.path.abspath(
                    os.path.join(os.getcwd(), "..", "dist"),
                ),
            },
        }

    def _audit_events(self, limit: int) -> list[dict]:
        path = os.path.join(self.state.config.artifacts_dir, "logs", "audit.jsonl")
        if not os.path.exists(path):
            return []
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.readlines()[-limit:]
        events = []
        for line in lines:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                events.append({"raw": line.rstrip("\n")})
        return events

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}

    def _send_json(
        self,
        payload: dict,
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def _send_html(self, html: str) -> None:
        encoded = html.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def run_web(config: ServerConfig | None = None) -> None:
    state = WebState()
    if config is not None:
        state.config = config
        state.server = AndroidMcpServer(config)
    handler = AndroidMcpWebHandler
    handler.state = state
    address = (state.config.web_host, state.config.web_port)
    httpd = ThreadingHTTPServer(address, handler)
    print(f"AndroidMcp WebUI listening on http://{address[0]}:{address[1]}")
    httpd.serve_forever()


def main() -> None:
    if any(arg in {"-h", "--help", "help"} for arg in sys.argv[1:]):
        print("usage: android-mcp-web")
        print("")
        print("Starts the AndroidMcp local WebUI.")
        print("Configure host/port with ANDROID_MCP_WEB_HOST and ANDROID_MCP_WEB_PORT.")
        return
    run_web()


INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AndroidMcp</title>
  <style>
    :root {
      --bg: #f6f7f8;
      --panel: #ffffff;
      --line: #d9dee5;
      --text: #151a21;
      --muted: #5f6b7a;
      --green: #147a3c;
      --red: #b42318;
      --blue: #1d5fd0;
      --amber: #8a5a00;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font: 14px/1.45 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--text);
      background: var(--bg);
    }
    header {
      height: 56px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
      border-bottom: 1px solid var(--line);
      background: var(--panel);
    }
    h1 { font-size: 18px; margin: 0; font-weight: 650; letter-spacing: 0; }
    button, input, textarea {
      font: inherit;
    }
    button {
      border: 1px solid #b8c1ce;
      background: #fff;
      color: var(--text);
      border-radius: 6px;
      padding: 7px 10px;
      cursor: pointer;
    }
    button.primary {
      color: #fff;
      border-color: var(--blue);
      background: var(--blue);
    }
    main {
      display: grid;
      grid-template-columns: 320px minmax(0, 1fr);
      min-height: calc(100vh - 56px);
    }
    aside {
      border-right: 1px solid var(--line);
      background: #fbfbfc;
      padding: 16px;
      overflow: auto;
    }
    section {
      padding: 16px 20px;
      overflow: auto;
    }
    .panel {
      border: 1px solid var(--line);
      background: var(--panel);
      border-radius: 8px;
      margin-bottom: 14px;
    }
    .panel h2 {
      margin: 0;
      padding: 11px 12px;
      border-bottom: 1px solid var(--line);
      font-size: 14px;
      font-weight: 650;
    }
    .body { padding: 12px; }
    .grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    label {
      display: block;
      color: var(--muted);
      font-size: 12px;
      margin-bottom: 4px;
    }
    input, textarea, select {
      width: 100%;
      border: 1px solid #c7ced8;
      border-radius: 6px;
      padding: 8px;
      background: #fff;
      color: var(--text);
    }
    textarea {
      min-height: 128px;
      resize: vertical;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 12px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th, td {
      text-align: left;
      border-bottom: 1px solid var(--line);
      padding: 8px;
      vertical-align: top;
    }
    th {
      color: var(--muted);
      font-size: 12px;
      font-weight: 600;
      background: #fafbfc;
    }
    .statusbar {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      min-height: 24px;
      padding: 3px 8px;
      border-radius: 999px;
      border: 1px solid var(--line);
      color: var(--muted);
      background: #fff;
      font-size: 12px;
    }
    .chip.ok { color: var(--green); border-color: #9bd3b1; background: #f1fbf4; }
    .chip.err { color: var(--red); border-color: #f0aaa5; background: #fff5f3; }
    .chip.warn { color: var(--amber); border-color: #e9cf8b; background: #fff9e8; }
    pre {
      margin: 0;
      max-height: 360px;
      overflow: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 12px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
    }
    .row {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    .row > * { flex: 1; }
    .toolbar {
      display: flex;
      gap: 8px;
      justify-content: flex-end;
      margin-top: 10px;
    }
    @media (max-width: 900px) {
      main { grid-template-columns: 1fr; }
      aside { border-right: 0; border-bottom: 1px solid var(--line); }
      .grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <h1>AndroidMcp</h1>
    <div class="statusbar" id="topStatus"></div>
  </header>
  <main>
    <aside>
      <div class="panel">
        <h2>Configuration</h2>
        <div class="body">
          <label>ADB path</label>
          <input id="adb_path">
          <label>Default device</label>
          <input id="default_device_id">
          <label>Allowed packages</label>
          <textarea id="allowed_packages"></textarea>
          <label>Artifacts directory</label>
          <input id="artifacts_dir">
          <div class="row">
            <div>
              <label>Timeout seconds</label>
              <input id="request_timeout_seconds" type="number" min="1">
            </div>
            <div>
              <label>Web port</label>
              <input id="web_port" type="number" min="1">
            </div>
          </div>
          <div class="toolbar">
            <button id="refresh">Refresh</button>
            <button class="primary" id="saveConfig">Save</button>
          </div>
        </div>
      </div>
      <div class="panel">
        <h2>Tool Runner</h2>
        <div class="body">
          <label>Tool</label>
          <select id="toolSelect"></select>
          <label>Arguments JSON</label>
          <textarea id="toolArgs">{}</textarea>
          <div class="toolbar">
            <button class="primary" id="runTool">Run</button>
          </div>
        </div>
      </div>
    </aside>
    <section>
      <div class="grid">
        <div class="panel">
          <h2>Devices</h2>
          <div class="body"><div id="devices"></div></div>
        </div>
        <div class="panel">
          <h2>Zygisk</h2>
          <div class="body"><pre id="zygisk"></pre></div>
        </div>
      </div>
      <div class="panel">
        <h2>Tool Result</h2>
        <div class="body"><pre id="toolResult"></pre></div>
      </div>
      <div class="panel">
        <h2>Audit Log</h2>
        <div class="body"><pre id="audit"></pre></div>
      </div>
    </section>
  </main>
  <script>
    const $ = (id) => document.getElementById(id);
    let config = {};
    let tools = [];

    async function api(path, options) {
      const res = await fetch(path, options);
      const data = await res.json();
      if (!res.ok) throw new Error(JSON.stringify(data, null, 2));
      return data;
    }

    function chip(text, cls) {
      const span = document.createElement('span');
      span.className = `chip ${cls || ''}`;
      span.textContent = text;
      return span;
    }

    function fillConfig(c) {
      config = c;
      $('adb_path').value = c.adb_path || '';
      $('default_device_id').value = c.default_device_id || '';
      $('allowed_packages').value = (c.allowed_packages || []).join('\n');
      $('artifacts_dir').value = c.artifacts_dir || '';
      $('request_timeout_seconds').value = c.request_timeout_seconds || 10;
      $('web_port').value = c.web_port || 8765;
    }

    async function load() {
      const [status, toolData, audit] = await Promise.all([
        api('/api/status'),
        api('/api/tools'),
        api('/api/audit?limit=80')
      ]);
      fillConfig(status.config);
      renderStatus(status);
      renderTools(toolData.tools);
      $('audit').textContent = JSON.stringify(audit.events, null, 2);
    }

    function renderStatus(status) {
      const top = $('topStatus');
      top.replaceChildren();
      top.appendChild(chip(`server ${status.server.version}`, 'ok'));
      top.appendChild(chip(`devices ${status.devices.length}`, status.devices.length ? 'ok' : 'warn'));
      top.appendChild(chip(`selected ${status.selected_device || 'none'}`, status.selected_device ? 'ok' : 'warn'));
      const z = status.zygisk && status.zygisk.zygisk;
      top.appendChild(chip(`root ${z && z.root_available ? 'yes' : 'no'}`, z && z.root_available ? 'ok' : 'err'));
      top.appendChild(chip(`audit ${status.config.audit_log_enabled ? 'on' : 'off'}`, status.config.audit_log_enabled ? 'ok' : 'warn'));

      if (status.devices.length) {
        $('devices').innerHTML = `<table><thead><tr><th>Device</th><th>State</th><th>Transport</th></tr></thead><tbody>${
          status.devices.map(d => `<tr><td>${escapeHtml(d.device_id)}</td><td>${escapeHtml(d.state)}</td><td>${escapeHtml(d.transport_id || '')}</td></tr>`).join('')
        }</tbody></table>`;
      } else {
        $('devices').innerHTML = `<pre>${escapeHtml(JSON.stringify(status.devices_error || {message: 'No devices'}, null, 2))}</pre>`;
      }
      $('zygisk').textContent = JSON.stringify(status.zygisk || status.zygisk_error || {}, null, 2);
    }

    function renderTools(items) {
      tools = items;
      const select = $('toolSelect');
      select.replaceChildren();
      items.forEach(tool => {
        const option = document.createElement('option');
        option.value = tool.name;
        option.textContent = tool.name;
        select.appendChild(option);
      });
      select.onchange = () => {
        const name = select.value;
        if (name.includes('app.')) $('toolArgs').value = JSON.stringify({package: config.allowed_packages[0] || 'android'}, null, 2);
        else if (name.includes('zygisk') || name.includes('device') || name.includes('screenshot')) $('toolArgs').value = JSON.stringify({device_id: config.default_device_id || undefined}, null, 2);
        else $('toolArgs').value = '{}';
      };
    }

    async function saveConfig() {
      const body = {
        adb_path: $('adb_path').value.trim(),
        default_device_id: $('default_device_id').value.trim() || null,
        allowed_packages: $('allowed_packages').value.split(/\r?\n|,/).map(s => s.trim()).filter(Boolean),
        artifacts_dir: $('artifacts_dir').value.trim(),
        request_timeout_seconds: Number($('request_timeout_seconds').value || 10),
        web_port: Number($('web_port').value || 8765)
      };
      const saved = await api('/api/config', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(body)
      });
      fillConfig(saved.config);
      await load();
    }

    async function runTool() {
      const body = {
        name: $('toolSelect').value,
        arguments: JSON.parse($('toolArgs').value || '{}')
      };
      const result = await api('/api/tool', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(body)
      });
      $('toolResult').textContent = JSON.stringify(result.result, null, 2);
      const audit = await api('/api/audit?limit=80');
      $('audit').textContent = JSON.stringify(audit.events, null, 2);
    }

    function escapeHtml(value) {
      return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    }

    $('refresh').onclick = () => load().catch(err => $('toolResult').textContent = err.message);
    $('saveConfig').onclick = () => saveConfig().catch(err => $('toolResult').textContent = err.message);
    $('runTool').onclick = () => runTool().catch(err => $('toolResult').textContent = err.message);
    load().catch(err => $('toolResult').textContent = err.message);
  </script>
</body>
</html>
"""
