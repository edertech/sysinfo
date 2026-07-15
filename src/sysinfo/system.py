import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import psutil


@dataclass
class SystemInfo:
    os: str = "Unknown"
    kernel: str = "Unknown"
    uptime: str = "Unknown"
    shell: str = "Unknown"
    cpu: str = "Unknown"
    cpu_cores: int = 0
    ram_used: int = 0
    ram_total: int = 0
    docker_running: Optional[int] = None
    packages: Optional[int] = None


def get_os() -> str:
    os_release = Path("/etc/os-release")
    if os_release.exists():
        for line in os_release.read_text().splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip('"')
    return "Linux"


def get_kernel() -> str:
    result = subprocess.run(["uname", "-r"], capture_output=True, text=True)
    return result.stdout.strip() or "Unknown"


def get_uptime() -> str:
    uptime_file = Path("/proc/uptime")
    if not uptime_file.exists():
        return "Unknown"
    try:
        uptime_seconds = float(uptime_file.read_text().split()[0])
    except (ValueError, IndexError, OSError):
        return "Unknown"
    days, remainder = divmod(int(uptime_seconds), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)
    parts = []
    if days:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    if hours:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if minutes:
        parts.append(f"{minutes} min{'s' if minutes != 1 else ''}")
    if not parts:
        return "less than a minute"
    return ", ".join(parts)


SHELL_NAMES = {"bash", "dash", "fish", "ksh", "sh", "tcsh", "zsh"}


def get_shell() -> str:
    """Return the shell that launched sysinfo, including its version when available."""
    shell_name = None
    try:
        for parent in psutil.Process().parents():
            name = parent.name()
            if name in SHELL_NAMES:
                shell_name = name
                break
    except (psutil.AccessDenied, psutil.NoSuchProcess):
        pass

    if shell_name is None:
        shell_path = os.environ.get("SHELL")
        if shell_path:
            shell_name = Path(shell_path).name

    if not shell_name:
        return "Unknown"

    executable = shutil.which(shell_name)
    if not executable:
        return shell_name

    try:
        result = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            timeout=2,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return shell_name

    version = re.search(r"\d+(?:\.\d+)+", result.stdout + result.stderr)
    return f"{shell_name} {version.group()}" if version else shell_name


def get_cpu() -> tuple[str, int]:
    cpuinfo = Path("/proc/cpuinfo")
    if not cpuinfo.exists():
        return "Unknown", 0
    model = "Unknown"
    cores = 0
    for line in cpuinfo.read_text().splitlines():
        if line.startswith("model name") and ":" in line:
            model = line.split(":", 1)[1].strip()
        if line.startswith("processor") and ":" in line:
            cores += 1
    return model, cores


def get_ram() -> tuple[int, int]:
    mem = psutil.virtual_memory()
    return mem.used, mem.total


def get_docker_containers() -> Optional[int]:
    if not shutil.which("docker"):
        return None
    try:
        result = subprocess.run(
            ["docker", "ps", "-q"], capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            return None
        output = result.stdout.strip()
        return len(output.splitlines()) if output else 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


def get_packages() -> Optional[int]:
    if shutil.which("pacman"):
        try:
            result = subprocess.run(["pacman", "-Q"], capture_output=True, text=True)
            if result.returncode == 0:
                return len(result.stdout.splitlines())
        except FileNotFoundError:
            pass
    if shutil.which("dpkg"):
        try:
            result = subprocess.run(["dpkg", "-l"], capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.splitlines()
                count = sum(1 for line in lines if line.startswith("ii"))
                return count
        except FileNotFoundError:
            pass
    if shutil.which("rpm"):
        try:
            result = subprocess.run(["rpm", "-qa"], capture_output=True, text=True)
            if result.returncode == 0:
                return len(result.stdout.splitlines())
        except FileNotFoundError:
            pass
    return None


def collect_info() -> SystemInfo:
    model, cores = get_cpu()
    ram_used, ram_total = get_ram()

    return SystemInfo(
        os=get_os(),
        kernel=get_kernel(),
        uptime=get_uptime(),
        shell=get_shell(),
        cpu=model,
        cpu_cores=cores,
        ram_used=ram_used,
        ram_total=ram_total,
        docker_running=get_docker_containers(),
        packages=get_packages(),
    )
