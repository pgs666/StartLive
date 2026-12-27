from os import environ, remove
from pathlib import Path
from platform import system

from .. import runtime
from ..constant import CacheType

_cache_dir: dict[CacheType, Path] = {}


def _xdg_home(variable: str, default: str) -> Path:
    path = Path(environ.get(variable, ""))
    return path if path.is_absolute() else Path.home() / default


def cache_base_dir(kind: CacheType) -> Path:
    if kind in _cache_dir:
        return Path(_cache_dir[kind])
    if (_arch := system()) == "Windows":
        if runtime.package_managed:
            _base_dir = Path(environ.get(
                "LOCALAPPDATA", Path.home() / "AppData" / "Local"
            )) / "StartLive"
        else:
            try:
                # %LocalAppData%/StartLive in velopack and squirrel.windows
                _base_dir = Path(__compiled__.containing_dir).resolve()
            except NameError:
                # run form source
                _base_dir = Path.cwd().resolve()
        _base_dir = _base_dir / kind
    elif _arch == "Linux":
        if kind == CacheType.CONFIG:
            _base_dir = _xdg_home("XDG_CONFIG_HOME", ".config") / "StartLive"
            # Keep existing users' preferences in place until they move them.
            legacy = Path.home() / ".cache" / "StartLive" / kind
            if not _base_dir.exists() and legacy.is_dir():
                _base_dir = legacy
        else:
            _base_dir = (_xdg_home("XDG_STATE_HOME", ".local/state")
                         / "StartLive" / kind)
    elif _arch == "Darwin":
        if kind == CacheType.CONFIG:
            _base_dir = Path.home() / "Library" / "Application Support" / "StartLive"
        elif kind == CacheType.LOGS:
            _base_dir = Path.home() / "Library" / "Logs" / "StartLive"
        else:
            raise ValueError("Unsupported cache type")
    else:
        raise ValueError("Unsupported system")
    _cache_dir[kind] = _base_dir
    return _base_dir


def get_cache_path(kind: CacheType, f_name: str, /, *,
                   is_makedir: bool = True) -> tuple[Path, Path]:
    _base_dir = cache_base_dir(kind)
    _const_path = _base_dir / f_name
    if is_makedir:
        _base_dir.mkdir(parents=True, exist_ok=True)
    return _base_dir, _const_path


def del_cache_user(uid: str):
    _, _title_f = get_cache_path(CacheType.CONFIG, f"title{uid}")
    if _title_f.exists():
        remove(_title_f)
