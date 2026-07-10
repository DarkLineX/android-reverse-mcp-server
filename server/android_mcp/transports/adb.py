from __future__ import annotations

import subprocess
from dataclasses import dataclass

from android_mcp.config import ServerConfig
from android_mcp.errors import AdbError
from android_mcp.models.device import AndroidDevice


@dataclass(frozen=True)
class CommandResult:
    args: list[str]
    returncode: int
    stdout: str
    stderr: str

    def require_success(self) -> "CommandResult":
        if self.returncode != 0:
            raise AdbError(
                "ADB command failed",
                details={
                    "args": self.args,
                    "returncode": self.returncode,
                    "stdout": self.stdout,
                    "stderr": self.stderr,
                },
            )
        return self


class AdbBootstrapTransport:
    def __init__(self, config: ServerConfig) -> None:
        self.config = config

    def run(
        self,
        args: list[str],
        *,
        device_id: str | None = None,
        timeout: float | None = None,
        check: bool = True,
    ) -> CommandResult:
        command = [self.config.adb_path]
        if device_id:
            command.extend(["-s", device_id])
        command.extend(args)

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout or self.config.request_timeout_seconds,
                encoding="utf-8",
                errors="replace",
            )
        except FileNotFoundError as exc:
            raise AdbError(
                "ADB executable was not found",
                details={"adb_path": self.config.adb_path},
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise AdbError(
                "ADB command timed out",
                details={"args": command, "timeout": exc.timeout},
            ) from exc

        result = CommandResult(
            args=command,
            returncode=completed.returncode,
            stdout=completed.stdout.strip(),
            stderr=completed.stderr.strip(),
        )
        return result.require_success() if check else result

    def list_devices(self) -> list[AndroidDevice]:
        output = self.run(["devices", "-l"]).stdout.splitlines()
        devices: list[AndroidDevice] = []
        for line in output[1:]:
            if not line.strip():
                continue
            fields = line.split()
            device_id = fields[0]
            state = fields[1] if len(fields) > 1 else "unknown"
            transport_id = None
            for field in fields[2:]:
                if field.startswith("transport_id:"):
                    transport_id = field.split(":", 1)[1]
            devices.append(
                AndroidDevice(
                    device_id=device_id,
                    state=state,
                    transport_id=transport_id,
                ),
            )
        return devices

    def shell(
        self,
        command: str,
        *,
        device_id: str | None = None,
        check: bool = True,
    ) -> CommandResult:
        return self.run(["shell", command], device_id=device_id, check=check)

    def forward(
        self,
        local: str,
        remote: str,
        *,
        device_id: str | None = None,
    ) -> CommandResult:
        return self.run(["forward", local, remote], device_id=device_id)

    def remove_forward(
        self,
        local: str,
        *,
        device_id: str | None = None,
    ) -> CommandResult:
        return self.run(["forward", "--remove", local], device_id=device_id)
