import hashlib
import io
import os
import tempfile
import threading
import urllib.request
import zipfile

from . import paths

luauurl = "https://raw.githubusercontent.com/variablepy/stuffs/main/luau.pyd"
luauname = "luau.pyd"
timeout = 15

luau_lsp_version = "1.71.0"
luau_lsp_url = "https://github.com/JohnnyMorganz/luau-lsp/releases/download/1.71.0/luau-lsp-win64.zip"
luau_lsp_archive_sha256 = "161e790671463b39b2f5060df1846c2e7cb1caa62bb579d0e49c695045cf1693"
luau_lsp_name = "luau-lsp.exe"
luau_lsp_sha256 = "745cb1210eeb6f4da1f83311e277a8ad65ea18b2f6fdfe6f02ba0c959cc2049e"
luau_lsp_timeout = 30
_luau_lsp_lock = threading.Lock()
_luau_lsp_thread = None


def download(url, wait=timeout):
    request = urllib.request.Request(url, headers={"User-Agent": "BetterIncognito-V3"})
    with urllib.request.urlopen(request, timeout=wait) as response:
        return response.read()


def ensure_luau(url=luauurl, directory=None, wait=timeout):
    folder = directory or paths.bindir()
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, luauname)
    try:
        remote = download(url, wait)
        if len(remote) < 2 or remote[:2] != b"MZ":
            raise ValueError("the downloaded file is not a Windows module")
    except Exception as problem:
        try:
            with open(target, "rb") as handle:
                existing = handle.read(2)
        except OSError:
            existing = b""
        if existing == b"MZ":
            return target
        raise RuntimeError("Couldn't download luau.pyd: " + str(problem)) from problem
    try:
        with open(target, "rb") as handle:
            local = handle.read()
    except OSError:
        local = None
    if local is not None and hashlib.sha256(local).digest() == hashlib.sha256(remote).digest():
        return target
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=folder, prefix=".luau-", suffix=".tmp", delete=False) as handle:
            temp = handle.name
            handle.write(remote)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, target)
        temp = None
    except Exception as problem:
        raise RuntimeError("Couldn't install luau.pyd: " + str(problem)) from problem
    finally:
        if temp is not None:
            try:
                os.remove(temp)
            except OSError:
                pass
    return target


def luau_lsp_path(directory=None):
    return os.path.join(directory or paths.bindir(), luau_lsp_name)


def _file_sha256(path):
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
    except OSError:
        return ""
    return digest.hexdigest()


def _valid_executable(path):
    try:
        with open(path, "rb") as handle:
            if handle.read(2) != b"MZ":
                return False
        return os.path.getsize(path) > 4096
    except OSError:
        return False


def ensure_luau_lsp(url=luau_lsp_url, directory=None, wait=luau_lsp_timeout, archive_sha256=luau_lsp_archive_sha256, executable_sha256=luau_lsp_sha256):
    folder = directory or paths.bindir()
    target = luau_lsp_path(folder)
    if executable_sha256 and _file_sha256(target) == executable_sha256:
        return target
    with _luau_lsp_lock:
        if executable_sha256 and _file_sha256(target) == executable_sha256:
            return target
        try:
            archive = download(url, wait)
            if archive_sha256 and hashlib.sha256(archive).hexdigest() != archive_sha256:
                raise ValueError("the downloaded analyzer archive failed verification")
            with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
                try:
                    payload = bundle.read(luau_lsp_name)
                except KeyError as problem:
                    raise ValueError("the downloaded analyzer archive is missing " + luau_lsp_name) from problem
            if len(payload) < 2 or payload[:2] != b"MZ":
                raise ValueError("the downloaded analyzer is not a Windows executable")
            if executable_sha256 and hashlib.sha256(payload).hexdigest() != executable_sha256:
                raise ValueError("the downloaded analyzer failed verification")
        except Exception as problem:
            if _valid_executable(target):
                return target
            raise RuntimeError("Couldn't download luau-lsp: " + str(problem)) from problem
        os.makedirs(folder, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode="wb", dir=folder, prefix=".luau-lsp-", suffix=".tmp", delete=False) as handle:
                temp = handle.name
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp, target)
            temp = None
        except Exception as problem:
            raise RuntimeError("Couldn't install luau-lsp: " + str(problem)) from problem
        finally:
            if temp is not None:
                try:
                    os.remove(temp)
                except OSError:
                    pass
        return target


def luau_lsp_available(directory=None):
    return _file_sha256(luau_lsp_path(directory)) == luau_lsp_sha256


def luau_lsp_pending():
    thread = _luau_lsp_thread
    return bool(thread is not None and thread.is_alive())


def warm_luau_lsp(directory=None, url=luau_lsp_url):
    global _luau_lsp_thread
    folder = directory or paths.bindir()
    if _file_sha256(luau_lsp_path(folder)) == luau_lsp_sha256:
        return None
    with _luau_lsp_lock:
        if _luau_lsp_thread is not None and _luau_lsp_thread.is_alive():
            return _luau_lsp_thread
        def install():
            try:
                ensure_luau_lsp(url=url, directory=folder)
            except Exception:
                pass
        thread = threading.Thread(target=install, name="bi-luau-lsp", daemon=True)
        _luau_lsp_thread = thread
        thread.start()
        return thread
