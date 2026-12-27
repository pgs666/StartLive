"""Build native Linux packages and a portable AppImage from one staged tree."""

import argparse
import hashlib
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "build/linux"
CACHE = BUILD / "downloads"
APP_ID = "io.github.pgs666.StartLive"
ARCH = platform.machine()
# Debian architecture, nFPM release asset architecture, PySide6 glibc floor.
TARGETS = {
    "x86_64": ("amd64", "x86_64", "2.34"),
    "aarch64": ("arm64", "arm64", "2.39"),
}


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(work, repo, tag, filename):
    checksums = (HERE / "downloads.sha256").read_text().splitlines()
    expected = {name: digest for digest, name in (line.split() for line in checksums)}
    asset = CACHE / filename
    if asset.is_file() and sha256(asset) == expected[filename]:
        return asset
    url = f"https://github.com/{repo}/releases/download/{tag}/{quote(filename)}"
    download = work / filename
    subprocess.run(["curl", "-fLsS", "--retry", "3", "-o", download, url], check=True)
    if sha256(download) != expected[filename]:
        raise ValueError(f"SHA-256 mismatch for {filename}")
    return download.replace(asset)


def keep_only(directory, *patterns):
    for item in directory.iterdir():
        if any(item.match(pattern) for pattern in patterns):
            continue
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item)
        else:
            item.unlink()


def trim_qt(pyside):
    """Retain the Qt modules, desktop plugins and transitive libraries we use."""
    keep_only(pyside, "*.py", "support", "libpyside6.abi3.so.*", "Qt",
              "QtCore.*.so", "QtGui.*.so", "QtWidgets.*.so", "QtNetwork.*.so",
              "QtSvg.*.so", "QtMultimedia.*.so")
    qt = pyside / "Qt"
    keep_only(qt, "lib", "plugins", "translations")
    keep_only(qt / "translations", "qtbase_*.qm", "qtmultimedia_*.qm")
    plugins = qt / "plugins"
    keep_only(plugins, "platforms", "platformthemes", "platforminputcontexts",
              "iconengines", "imageformats", "multimedia", "networkinformation",
              "tls", "wayland-*-client", "wayland-shell-integration", "xcbglintegrations")
    keep_only(plugins / "platforms", "libqwayland.so", "libqxcb.so", "libqoffscreen.so")
    (plugins / "imageformats/libqpdf.so").unlink(missing_ok=True)
    (plugins / "platforminputcontexts/libqtvirtualkeyboardplugin.so").unlink(missing_ok=True)

    # Follow ELF dependencies from the wheels, never from the build host's Qt.
    libs = qt / "lib"
    needed = set()
    pending = [*pyside.glob("*.so*"), *plugins.rglob("*.so")]
    while pending:
        dynamic = subprocess.check_output(["readelf", "-d", pending.pop()], text=True)
        for name in re.findall(r"\(NEEDED\).*?\[(.*?)\]", dynamic):
            if name not in needed and (libs / name).is_file():
                needed.add(name)
                pending.append(libs / name)
    if "libQt6Core.so.6" not in needed:
        raise ValueError("Failed to resolve Qt dependencies")
    keep_only(libs, *needed)


def stage_python(work, prefix):
    archive = fetch(work, "astral-sh/python-build-standalone", "20261215",
                    f"cpython-3.12.16+20261215-{ARCH}-unknown-linux-gnu-install_only_stripped.tar.gz")
    runtime = prefix / "lib/startlive"
    runtime.mkdir(parents=True)
    subprocess.run(["tar", "-xzf", archive, "-C", runtime, "--strip-components=1",
                    "--exclude=__pycache__",
                    "python/bin/python3.12", "python/lib/python3.12",
                    "python/lib/libncursesw.so.6"], check=True)
    python = runtime / "bin/python3.12"
    stdlib = runtime / "lib/python3.12"
    site = stdlib / "site-packages"
    wheels = CACHE / "wheels"
    pip = [python, "-IB", "-m", "pip", "--isolated", "--disable-pip-version-check",
           "--no-cache-dir"]
    requirements = ["--only-binary=:all:", "--require-hashes", "-r", HERE / "requirements.lock"]
    subprocess.run([*pip, "download", "--dest", wheels, *requirements], check=True)
    subprocess.run([*pip, "install", "--no-compile", "--no-index", "--find-links", wheels,
                    "--no-warn-script-location", *requirements], check=True)
    subprocess.run([*pip, "check"], check=True)
    keep_only(runtime / "bin", "python3.12")
    for path in [site / "pip", *site.glob("pip-*.dist-info"), stdlib / "ensurepip",
                 stdlib / "idlelib", stdlib / "tkinter"]:
        shutil.rmtree(path)
    for path in (stdlib / "lib-dynload").glob("_tkinter.*"):
        path.unlink()
    trim_qt(site / "PySide6")
    return site


def stage_app(work, prefix, version):
    site = stage_python(work, prefix)
    shutil.copy2(ROOT / "StartLive.py", site)
    app = site / "startlive"
    shutil.copytree(ROOT / "startlive", app,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.ico", "*.so"))
    (app / "core/constant/_version.py").write_text(f"__version__ = {version!r}\n")

    # OBS loads this module with its own Qt, independently of the Python runtime.
    obs = work / "obs"
    subprocess.run(["cmake", "-S", ROOT / "plugins/obs-startlive-pk", "-B", obs,
                    "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_SKIP_RPATH=ON"],
                   check=True)
    subprocess.run(["cmake", "--build", obs, "--parallel"], check=True)
    shutil.copy2(obs / "obs-startlive-pk.so", app / "resources")

    desktop = HERE / f"{APP_ID}.desktop"
    files = {
        HERE / "startlive": "bin/startlive",
        desktop: f"share/applications/{APP_ID}.desktop",
        app / "resources/startlive.svg": f"share/icons/hicolor/scalable/apps/{APP_ID}.svg",
        ROOT / "LICENSE": "share/licenses/startlive/LICENSE",
    }
    for source, relative in files.items():
        target = prefix / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    subprocess.run(["desktop-file-validate", prefix / files[desktop]], check=True)


def appimage(work, appdir, output):
    runtime = fetch(work, "AppImage/type2-runtime", "20251108", f"runtime-{ARCH}")
    (appdir / "AppRun").symlink_to("usr/bin/startlive")
    (appdir / f"{APP_ID}.desktop").symlink_to(f"usr/share/applications/{APP_ID}.desktop")
    (appdir / f"{APP_ID}.svg").symlink_to(f"usr/share/icons/hicolor/scalable/apps/{APP_ID}.svg")
    (appdir / ".DirIcon").symlink_to(f"{APP_ID}.svg")
    subprocess.run(["mksquashfs", appdir, output, "-noappend", "-all-root", "-no-xattrs",
                    "-no-progress", "-comp", "zstd", "-offset", str(runtime.stat().st_size)],
                   check=True)
    with output.open("r+b") as image:
        image.write(runtime.read_bytes())
    output.chmod(0o755)


def build(work, version, release):
    arch, tool_arch, glibc = TARGETS[ARCH]
    nfpm = fetch(work, "goreleaser/nfpm", "v2.49.2", f"nfpm_2.49.2_Linux_{tool_arch}.tar.gz")
    subprocess.run(["tar", "-xzf", nfpm, "-C", work, "nfpm"], check=True)
    appdir = work / "AppDir"
    output = work / "packages"
    output.mkdir()
    stage_app(work, appdir / "usr", f"{version}+linux.{release}")
    env = dict(os.environ, PACKAGE_ARCH=arch, GLIBC_MIN=glibc,
               APP_VERSION=version, PACKAGE_RELEASE=release)
    for package in ("deb", "rpm", "archlinux"):
        subprocess.run([work / "nfpm", "package", "--config", HERE / "nfpm.yaml",
                        "--packager", package, "--target", output],
                       cwd=appdir, env=env, check=True)
    appimage(work, appdir, output / f"StartLive-{version}-{release}-{ARCH}.AppImage")
    sums = "".join(f"{sha256(path)}  {path.name}\n" for path in sorted(output.iterdir()))
    (output / f"SHA256SUMS-{ARCH}").write_text(sums)
    dest = ROOT / "dist/linux" / ARCH
    dest.mkdir(parents=True, exist_ok=True)
    for path in output.iterdir():
        path.replace(dest / path.name)
    print(f"Packages written to {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="Upstream version, e.g. 1.4.0")
    parser.add_argument("--release", default="1", help="Linux package revision")
    args = parser.parse_args()
    if platform.system() != "Linux" or ARCH not in TARGETS:
        parser.error("Use a native x86_64 or aarch64 Linux builder")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("Expected a major.minor.patch version")
    if not re.fullmatch(r"[1-9][0-9]*", args.release):
        parser.error("Expected a positive integer release")
    CACHE.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=BUILD) as directory:
        os.environ.update(TMPDIR=directory, LC_ALL="C.UTF-8")
        build(Path(directory), args.version, args.release)


if __name__ == "__main__":
    main()
