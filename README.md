<!-- markdownlint-disable -->
<div align="center">

<img alt="StartLive for Linux" src="startlive/resources/startlive.svg" width="128" height="128" />

# StartLive

Bypass the requirement to use Bilibili’s official "LiveHime" client to start
streaming.

Download / Update / Q&A QQ Group: <a href="https://qm.qq.com/q/fPBktdfdrG">
1022778201</a>

<a href="docs/README_zh.md">
🇨🇳 简体中文版</a>

</div>
<!-- markdownlint-restore -->

## Linux packages

Open the latest successful [Linux packages run](https://github.com/pgs666/StartLive/actions/workflows/linux.yml)
and download the artifact matching `uname -m`. Each archive contains a DEB, RPM,
Arch Linux package, AppImage and SHA-256 checksums. See the
[installation instructions in Chinese](docs/README_zh.md#linux-安装包).

| Architecture | Minimum glibc | Debian architecture |
| --- | --- | --- |
| x86_64 | 2.34 | amd64 |
| aarch64 | 2.39 | arm64 |

StartLive bundles Python 3.12, Qt, the PK dependencies and the native OBS plugin.
Use a desktop session with a Secret Service keyring. Start the application from
the desktop menu or run `startlive`. The Linux icon is part of the GPL codebase.

To build locally, use a native Linux machine with Python 3.11+, curl, tar,
binutils, CMake 3.28+, Ninja, a C++17 compiler, OBS and Qt 6 development files,
desktop-file-utils and squashfs-tools. The [workflow](.github/workflows/linux.yml)
lists Ubuntu build dependencies and tests. Downloads are verified against
the checksums and wheel hashes in [packaging/linux](packaging/linux).

```sh
python3 packaging/linux/build.py 1.4.0 --release 1
cd "dist/linux/$(uname -m)"
sha256sum -c "SHA256SUMS-$(uname -m)"
```

## Disclaimer

- This software is open-sourced under
  the [GNU General Public License 3.0](https://www.gnu.org/licenses/gpl-3.0.en.html).
- The original upstream **logo is not licensed under GPL-3.0**. All rights are reserved
  by the artist [花漫酱](https://space.bilibili.com/49468802) and the software
  developer. You may not claim GPL-3.0 authorization to use the logo without
  permission, nor use it for any commercial purpose without authorization.

### Upstream Windows and macOS releases

[Download from upstream](https://github.com/Radekyspec/StartLive/releases/latest)

### Install via Windows Package Manager (winget)

```shell
winget install Radekyspec.StartLive
```

### Install via AUR (Arch Linux/Manjaro)

> Install `startlive-git` using an AUR helper (e.g. `paru`, `yay`, `pikaur`).

```shell
paru -S startlive-git
```

### Install from PyPI

Requires Python 3.11–3.14, a desktop environment and a supported system keyring.

With uv:

```shell
uv tool install startlive
startlive
uv tool upgrade startlive
```

With pip:

```shell
python -m pip install startlive
python -m pip install startlive[pk]  # if you want to use the bilibili pk feature
startlive
python -m pip install --upgrade startlive
```

The `startlive` command works from any directory. Use `startlive --help` for
options and `startlive --version` to check the installed version. Python package
installations use uv/pip for updates. On Windows, configuration and logs are
stored under `%LOCALAPPDATA%/StartLive`; account credentials remain in the
system keyring.

Maintainers: see
the [PyPI publishing guide](https://github.com/Radekyspec/StartLive/blob/master/docs/publishing.md).

Supported Linux installations are managed and updated through the system
package manager. The in-app Velopack updater is disabled on Linux, so Velopack
does not need to be installed separately.

## Screenshots

![2bf8d9d51186e774903b6cd26831f355](https://github.com/user-attachments/assets/974b0dbb-fcd5-4b26-be76-42db728b8942)

## How to Use

*

*[Open the step-by-step guide (Tencent Docs)](https://docs.qq.com/doc/DTHVMdkhtUWJjRFhv?scene=4edcd4a61e4d506148e0f879bN4Lu1)
**

## Run from Source / Development

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/Radekyspec/StartLive)

### Prerequisites

- `3.11 <= Python <= 3.14`
- Tested on **Python 3.14.6**; **Python 3.12.10** recommended
- Desktop environment
-

`PySide6 (Qt for Python)` [supported platforms/architectures](https://wiki.qt.io/Qt_for_Python)

- A keyring backend supported by the [
  `keyring`](https://pypi.org/project/keyring/) package
  - On **Windows**: typically the
    built-in [Windows Credential Locker](https://learn.microsoft.com/en-us/windows/apps/develop/security/credential-locker)
  - On **macOS**: typically the system `Keychain`

### Install & Run

Create a virtual environment:

```shell
python -m venv venv
```

- **Windows**:

```shell
.\venv\Scripts\pip.exe install -e .
.\venv\Scripts\pip.exe install -e ".[pk]"  # if you want to use the bilibili pk feature
.\venv\Scripts\python.exe .\StartLive.py
```

- **macOS / Linux**:

```shell
./venv/bin/pip install -e .
./venv/bin/pip install -e ".[pk]"  # if you want to use the bilibili pk feature
./venv/bin/python ./StartLive.py
```

The source version stays at `0.0.0.dev0`, so editable installs work without
maintaining a version number. Release CI writes
the version from the release PR title or GitHub Release tag during the build.

> Note: Bilibili does **not** enable **HEVC (High Efficiency Video Coding)**
> streaming for all users. If pushing the stream fails, please check your
> encoder/codec settings.
