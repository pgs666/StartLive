<!-- markdownlint-disable -->
<div align="center">

<img alt="StartLive for Linux" src="../startlive/resources/startlive.svg" width="128" height="128" />

# StartLive

绕过强制使用直播姬开播的要求

下载/更新/答疑QQ群：[1022778201](https://qm.qq.com/q/fPBktdfdrG)

</div>
<!-- markdownlint-restore -->

## Linux 安装包

在 [Linux packages](https://github.com/pgs666/StartLive/actions/workflows/linux.yml)
打开最近一次成功的构建，在 **Artifacts** 里下载与 `uname -m` 输出匹配的压缩包。
每个架构都提供四种格式，按发行版选择一种即可。

| 架构 | 最低 glibc 版本 | DEB 架构 |
| --- | --- | --- |
| x86_64 | 2.34 | amd64 |
| aarch64 | 2.39 | arm64 |

解压后在该目录运行 `sha256sum -c "SHA256SUMS-$(uname -m)"`，再选择对应的安装命令。

| 发行版 | 命令 |
| --- | --- |
| Fedora | `pkexec /usr/bin/dnf install "$PWD"/startlive-*.rpm` |
| openSUSE | `pkexec /usr/bin/zypper install "$PWD"/startlive-*.rpm` |
| Debian / Ubuntu | `pkexec /usr/bin/apt install "$PWD"/startlive_*.deb` |
| Arch Linux / Manjaro | `pkexec /usr/bin/pacman -U "$PWD"/startlive-*.pkg.tar.zst` |

安装后从应用菜单打开 **StartLive 开播器**，也可以在终端执行 `startlive`。
需要便携版时，执行 `chmod +x StartLive-*.AppImage` 后运行 `./StartLive-*.AppImage`。
在限制 FUSE 挂载的环境可执行 `./StartLive-*.AppImage --appimage-extract-and-run`。

包内带有 Python 3.12、Qt、PK 依赖和 OBS 插件。账号凭据由桌面的 Secret Service
密钥环保存。使用原生 OBS 且需要 PK 采集时，关闭 OBS 后选择 **文件 → 安装 OBS PK 插件**。
插件依赖 OBS 和 Qt 的本机库，版本不匹配时可按[插件说明](../plugins/obs-startlive-pk/README_zh.md)编译。

新安装的配置默认写入 `~/.config/StartLive`，日志写入 `~/.local/state/StartLive/logs`。
这两个路径分别遵循 `XDG_CONFIG_HOME` 和 `XDG_STATE_HOME`。
若只有旧配置目录 `~/.cache/StartLive/config`，程序会继续使用该目录。

要重新打包，在 **Actions → Linux packages → Run workflow** 填写上游版本号和打包修订号。
两个架构会在各自的原生运行器上构建、校验安装包并测试主窗口。
本地构建命令见 [Linux packages](../README.md#linux-packages)。

## 声明

-

本软件使用 [GNU General Public License 3.0](https://www.gnu.org/licenses/gpl-3.0.zh-cn.html)
协议开源

- 此 Linux 版使用单独绘制的 GPL 图标。上游原版 logo 并非使用 GPL-3.0
  协议开源，画师[花漫酱](https://space.bilibili.com/49468802)及软件开发者保留所有权利。不得以
  GPL-3.0 协议已授权为由在未经授权的情况下使用本软件 logo，不得在未经授权的情况下将本软件
  logo 用于任何商业用途。

### 下载上游 Windows 和 macOS 版本

下载链接：[点击这里下载](https://github.com/Radekyspec/StartLive/releases/latest)

### 通过 Windows Package Manager (winget) 下载

```shell
winget install Radekyspec.StartLive
```

### 通过 AUR (Arch Linux/Manjaro) 安装

> 需要使用一个 AUR helper，比如 `paru`、`yay`、`pikaur` 等

```shell
paru -S startlive-git
```

受支持的 Linux 安装由系统包管理器负责安装和更新。Linux 下会禁用应用内的
Velopack 更新器，因此无需单独安装 Velopack。

### 从 PyPI 安装

需要 Python 3.11–3.14、桌面环境以及可用的系统 keyring 后端。

使用 uv 安装、启动和更新：

```shell
uv tool install startlive
startlive
uv tool upgrade startlive
```

使用 pip：

```shell
python -m pip install startlive
python -m pip install startlive[pk]  # 如果需要使用pk功能
startlive
python -m pip install --upgrade startlive
```

安装后可在任意目录执行 `startlive`；使用 `startlive --help` 查看参数，
使用 `startlive --version` 查看版本。通过该命令启动时使用 uv/pip 更新。
Windows 的配置和日志保存在 `%LOCALAPPDATA%/StartLive` 下，
账号凭据继续使用系统 keyring。

维护者请参阅[PyPI 发布指南](publishing.md)

## 软件截图

![2bf8d9d51186e774903b6cd26831f355](https://github.com/user-attachments/assets/974b0dbb-fcd5-4b26-be76-42db728b8942)

## 使用方法

[点我查看教程（腾讯文档）](https://docs.qq.com/doc/DTHVMdkhtUWJjRFhv?scene=4edcd4a61e4d506148e0f879bN4Lu1)

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/Radekyspec/StartLive)

### 前置要求

* `3.11 <= Python <= 3.14`
* `Python 3.14.6` 经测试可用, 推荐使用`3.12.10`
* 桌面端环境
* `PySide6 (Qt for Python)` [支持的架构](https://wiki.qt.io/Qt_for_Python)
* 受 [keyring](https://pypi.org/project/keyring/) 支持的密钥后端存储服务
    - 在 `Windows`
      上通常为系统自带的 [Windows Credential Locker](https://learn.microsoft.com/en-us/windows/apps/develop/security/credential-locker)
    - 在 `macOS`
      上通常为系统自带的 [Keychain钥匙串](https://en.wikipedia.org/wiki/Keychain_%28software%29)

### 安装 & 运行

* 创建虚拟环境

```shell
python -m venv venv
```

- **Windows**:

```shell
.\venv\Scripts\pip.exe install -e .
.\venv\Scripts\pip.exe install -e ".[pk]"  # 如果需要使用pk功能
.\venv\Scripts\python.exe .\StartLive.py
```

- **macOS / Linux**:

```shell
./venv/bin/pip install -e .
./venv/bin/pip install -e ".[pk]"  # 如果需要使用pk功能
./venv/bin/python ./StartLive.py
```

源码版本保持 `0.0.0.dev0`，无需手动维护版本号即可使用可编辑安装。
发布 CI 在构建时从发布 PR 标题或
GitHub Release tag 写入正式版本。

> 请注意，Bilibili目前没有对所有用户支持HEVC编码推流，如果推流失败可以检查一下编码。
