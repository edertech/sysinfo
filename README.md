# sysinfo

A CLI tool that displays system information (neofetch-style) and suggests a random DJ set from the [DJ Edertech](https://www.youtube.com/@DJEDERETECH) YouTube channel.

![sysinfo in action](./screenshot.png)

## Features

- **System Info**: OS, kernel, uptime, active shell and version, CPU, RAM, Docker containers, installed packages
- **DJ Set Suggester**: Fetches the latest mixes from YouTube, filters out Shorts, and picks one at random
- **Flags**: Show system info only (`--system-only`) or DJ set only (`--set-only`)

## Installation

```bash
pip install .
```

For development:

```bash
pip install -e .
```

## Usage

```bash
# Full output
sysinfo

# System info only
sysinfo --no-dj
sysinfo --system-only

# DJ set only
sysinfo --set-only
```

## Requirements

- Python 3.10+
- Linux (for system info features)

## How it works

### System Info

- OS is read from `/etc/os-release`
- Kernel via `uname -r`
- Uptime from `/proc/uptime`
- Shell and version from the process that launched `sysinfo` (with `$SHELL` as a fallback)
- CPU model and core count from `/proc/cpuinfo`
- RAM from `psutil`
- Docker containers via `docker ps -q`
- Package count via `pacman -Q` (Arch), `dpkg -l` (Debian/Ubuntu), or `rpm -qa` (Fedora)

### DJ Set Suggester

- Consumes the YouTube RSS feed for the DJ Edertech channel
- Filters entries to keep only mix/set videos
- Selects one at random and displays title, link, views, and publish date

## License

MIT

---
