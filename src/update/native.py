import hashlib
import os
import tempfile
import urllib.request

from . import paths

luauurl = "https://raw.githubusercontent.com/variablepy/stuffs/main/luau.pyd"
luauname = "luau.pyd"
timeout = 15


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
