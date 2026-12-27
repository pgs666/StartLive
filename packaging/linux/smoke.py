"""Exercise the installed GUI offline with its own interpreter and isolated state."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def check_window():
    import aiortc
    import secretstorage
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication
    from StartLive import main
    from startlive.PySide.window import MainWindow
    from startlive.PySide.window.pk_window import PkWindow
    from startlive.core.cache import cache_base_dir
    from startlive.core.constant import CacheType
    from startlive.core.obs.plugin_install import install_pk_plugin

    config = Path(os.environ["XDG_CONFIG_HOME"])
    state = Path(os.environ["XDG_STATE_HOME"])
    assert cache_base_dir(CacheType.CONFIG) == config / "StartLive"
    assert cache_base_dir(CacheType.LOGS) == state / "StartLive/logs"
    show = MainWindow.show

    def show_and_close(window):
        show(window)
        assert window.isVisible()
        assert QApplication.desktopFileName() == "io.github.pgs666.StartLive"
        assert not window.windowIcon().pixmap(32, 32).isNull()
        assert not window.tray_icon.icon().pixmap(22, 22).isNull()
        plugin = install_pk_plugin(window._resources_path)
        assert plugin.is_relative_to(config)
        assert (plugin / "bin/64bit/obs-startlive-pk.so").is_file()
        QTimer.singleShot(50, window.close)

    # Do not schedule the background login and update workers in a package test.
    with patch.object(MainWindow, "add_thread"), patch.object(MainWindow, "show", show_and_close):
        sys.argv = ["startlive", "--noupdate"]
        assert main() == 0
    assert (state / "StartLive/logs/StartLive.log").is_file()
    assert (config / "StartLive/app_settings.json").is_file()
    print(f"Loaded {PkWindow.__name__}, aiortc {aiortc.__version__}, {secretstorage.__name__}")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "config/StartLive").mkdir(parents=True)
        os.environ.update(XDG_CONFIG_HOME=str(root / "config"),
                          XDG_STATE_HOME=str(root / "state"),
                          XDG_CACHE_HOME=str(root / "cache"),
                          XDG_RUNTIME_DIR=directory,
                          PYTHON_KEYRING_BACKEND="keyring.backends.null.Keyring")
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        check_window()
