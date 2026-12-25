import base64
import ctypes
import hashlib
import json
import os
import secrets
import shutil
import socket
import ssl
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from .execution import bytecode, chunkpool, chunkservice
from .update import paths

baseport = 6482
port = baseport
portrange = 160

blockedextensions = (
    ".exe", ".com", ".scr", ".pif", ".cpl", ".msc", ".bat", ".cmd", ".ps1",
    ".psd1", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".wsh", ".hta", ".scf",
    ".lnk", ".zip", ".rar", ".7z", ".cab", ".iso", ".img", ".xml", ".msi",
    ".msp", ".reg", ".inf", ".url",
)

class denied(Exception):
    pass

class pending:
    class ticket:
        def __init__(self, source):
            self.source = source
            self.ok = False
            self.message = ""
            self.done = threading.Event()

    def __init__(self):
        self.condition = threading.Condition()
        self.items = deque()

    def offer(self, body):
        item = pending.ticket(body)
        with self.condition:
            self.items.append(item)
            self.condition.notify_all()
        return item

    def take(self, timeout=2.5):
        deadline = time.monotonic() + timeout
        with self.condition:
            while not self.items:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return None
                self.condition.wait(remaining)
            return self.items.popleft()

    def flush(self, message):
        with self.condition:
            items = list(self.items)
            self.items.clear()
        for item in items:
            item.message = message
            item.done.set()

    def waiting(self):
        with self.condition:
            return bool(self.items)

queue = pending()
listener = {"active": False, "port": port, "container": "", "generation": 0}
servers = []

class workspace:
    def __init__(self, root=None):
        self.root = os.path.abspath(root or paths.workspacedir())
        os.makedirs(self.root, exist_ok=True)

    def resolve(self, path):
        if not isinstance(path, str):
            raise denied("path must be a string")
        if "\x00" in path:
            raise denied("invalid path: embedded null byte")
        text = path.replace("\\", "/").strip()
        if text.startswith("/") or text.startswith("~") or text.startswith(".."):
            raise denied("paths must stay inside the workspace")
        parts = []
        for piece in text.split("/"):
            if not piece or piece == ".":
                continue
            if piece == "..":
                raise denied("paths must stay inside the workspace")
            if ":" in piece:
                raise denied("drive letters are not allowed")
            parts.append(piece)
        target = os.path.abspath(os.path.join(self.root, *parts)) if parts else self.root
        if target != self.root and not target.startswith(self.root + os.sep):
            raise denied("paths must stay inside the workspace")
        return target

    def relative(self, target):
        try:
            piece = os.path.relpath(target, self.root)
        except ValueError:
            return os.path.basename(target)
        return piece.replace(os.sep, "/")

    def blocked(self, target):
        name = os.path.basename(target).rstrip(" .").lower()
        return any(name.endswith(extension) for extension in blockedextensions)

    def readfile(self, path):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        with open(target, "rb") as handle:
            return handle.read()

    def writefile(self, path, data):
        target = self.resolve(path)
        if self.blocked(target):
            raise denied("extension is blocked: " + str(path))
        parent = os.path.dirname(target)
        if parent and not os.path.isdir(parent):
            raise denied("the parent folder does not exist: " + str(path))
        payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        with open(target, "wb") as handle:
            handle.write(payload)
        return True

    def appendfile(self, path, data):
        target = self.resolve(path)
        if self.blocked(target):
            raise denied("extension is blocked: " + str(path))
        parent = os.path.dirname(target)
        if parent and not os.path.isdir(parent):
            raise denied("the parent folder does not exist: " + str(path))
        payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        with open(target, "ab") as handle:
            handle.write(payload)
        return True

    def isfile(self, path):
        try:
            return os.path.isfile(self.resolve(path))
        except denied:
            return False

    def isfolder(self, path):
        try:
            return os.path.isdir(self.resolve(path))
        except denied:
            return False

    def makefolder(self, path):
        target = self.resolve(path)
        if os.path.isfile(target):
            raise denied("a file already exists at " + str(path))
        os.makedirs(target, exist_ok=True)
        return True

    def delfile(self, path):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        os.remove(target)
        return True

    def delfolder(self, path):
        target = self.resolve(path)
        if target == self.root:
            raise denied("cannot delete the workspace root")
        if not os.path.isdir(target):
            raise denied("no such folder: " + str(path))
        shutil.rmtree(target)
        return True

    def listfiles(self, path, recursive=False):
        target = self.resolve(path)
        if not os.path.isdir(target):
            raise denied("no such folder: " + str(path))
        if not recursive:
            return sorted(self.relative(os.path.join(target, name)) for name in os.listdir(target))
        result = []
        for root, dirs, files in os.walk(target):
            for name in dirs + files:
                result.append(self.relative(os.path.join(root, name)))
        return sorted(result)

    def robloxexe(self, pid=0):
        if pid:
            exe = self.processexe(pid)
            if exe:
                return exe
        try:
            import psutil

            for process in psutil.process_iter(["name", "exe"]):
                try:
                    if (process.info.get("name") or "").lower() == "robloxplayerbeta.exe" and process.info.get("exe"):
                        return process.info["exe"]
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception:
            pass
        local = os.environ.get("LOCALAPPDATA", "")
        if not local:
            return ""
        best = ""
        beststamp = 0.0
        for base in ("Roblox", "Fishstrap", "Bloxstrap"):
            versions = os.path.join(local, base, "Versions")
            if not os.path.isdir(versions):
                continue
            for name in os.listdir(versions):
                exe = os.path.join(versions, name, "RobloxPlayerBeta.exe")
                if not os.path.isfile(exe):
                    continue
                stamp = os.path.getmtime(os.path.join(versions, name))
                if stamp > beststamp:
                    beststamp = stamp
                    best = exe
        return best

    def processexe(self, pid):
        try:
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return ""
            try:
                buffer = ctypes.create_unicode_buffer(32768)
                size = ctypes.c_ulong(32768)
                if not kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
                    return ""
                return buffer.value
            finally:
                kernel32.CloseHandle(handle)
        except Exception:
            return ""

    def assetdir(self, pid=0):
        exe = self.robloxexe(pid)
        if not exe:
            return None
        return os.path.join(os.path.dirname(exe), "ExtraContent", "betterincognito")

    def getcustomasset(self, path, pid=0):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        directory = self.assetdir(pid)
        if directory is None:
            raise denied("could not find RobloxPlayerBeta.exe")
        if os.path.islink(directory):
            raise denied("the asset folder is not safe")
        os.makedirs(directory, exist_ok=True)
        if os.path.islink(directory):
            raise denied("the asset folder is not safe")
        filename = os.path.basename(target)
        destination = os.path.join(directory, filename)
        temporary = destination + ".tmp"
        shutil.copyfile(target, temporary)
        os.replace(temporary, destination)
        return "rbxasset://betterincognito/" + filename

vault = workspace()

wsguid = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
wsmaxframe = 64 * 1024 * 1024
wsmaxpending = 32 * 1024 * 1024
wsclients = {}
wslock = threading.Lock()
wsnextid = [1]


class wsclient:
    def __init__(self, sock):
        self.sock = sock
        self.buffer = bytearray()
        self.pending = bytearray()
        self.pendinglock = threading.Lock()
        self.sendlock = threading.Lock()
        self.closing = threading.Event()
        self.reader = None
        self.closesent = False

    def record(self, kind, data):
        if isinstance(data, str):
            data = data.encode("utf-8", "replace")
        with self.pendinglock:
            self.pending += ("%d\n%d\n" % (kind, len(data))).encode("ascii") + data
            if len(self.pending) > wsmaxpending:
                self.closing.set()

    def drain(self):
        with self.pendinglock:
            data = bytes(self.pending)
            self.pending.clear()
            return data

    def fill(self, count):
        while len(self.buffer) < count:
            if self.closing.is_set() and not self.buffer:
                raise ConnectionError("websocket is closing")
            chunk = self.sock.recv(65536)
            if not chunk:
                self.buffer = bytearray()
                raise ConnectionError("websocket closed by the peer")
            self.buffer += chunk

    def readexactly(self, count):
        self.fill(count)
        data = bytes(self.buffer[:count])
        del self.buffer[:count]
        return data

    def readline(self, limit=65536):
        while True:
            index = self.buffer.find(b"\n")
            if index >= 0:
                line = bytes(self.buffer[:index + 1])
                del self.buffer[:index + 1]
                return line
            if len(self.buffer) > limit:
                raise ValueError("websocket handshake header is too large")
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("websocket closed during the handshake")
            self.buffer += chunk

    def sendframe(self, opcode, payload):
        if isinstance(payload, str):
            payload = payload.encode("utf-8")
        header = bytearray([0x80 | opcode])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length <= 0xFFFF:
            header.append(0x80 | 126)
            header += struct.pack(">H", length)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", length)
        mask = os.urandom(4)
        masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
        with self.sendlock:
            self.sock.sendall(bytes(header) + mask + masked)

    def sendclose(self, payload=b"\x03\xe8"):
        if self.closesent:
            return
        self.closesent = True
        try:
            self.sendframe(8, payload)
        except OSError:
            pass

    def shutdownsock(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass

    def run(self):
        message = bytearray()
        messagebinary = False
        assembling = False
        try:
            while not self.closing.is_set():
                head = self.readexactly(2)
                fin = head[0] & 0x80
                opcode = head[0] & 0x0F
                masked = head[1] & 0x80
                length = head[1] & 0x7F
                if length == 126:
                    length = struct.unpack(">H", self.readexactly(2))[0]
                elif length == 127:
                    length = struct.unpack(">Q", self.readexactly(8))[0]
                if length > wsmaxframe:
                    raise ValueError("websocket frame is too large")
                maskkey = self.readexactly(4) if masked else None
                payload = self.readexactly(length) if length else b""
                if maskkey:
                    payload = bytes(byte ^ maskkey[index % 4] for index, byte in enumerate(payload))
                if opcode == 9:
                    self.sendframe(10, payload)
                elif opcode == 8:
                    self.sendclose(payload)
                    self.record(3, b"")
                    return
                elif opcode in (0, 1, 2):
                    if opcode != 0:
                        assembling = True
                        message = bytearray(payload)
                        messagebinary = opcode == 2
                    else:
                        message += payload
                    if fin:
                        self.record(2 if messagebinary else 1, bytes(message))
                        message = bytearray()
                        assembling = False
                elif self.closing.is_set():
                    return
                if self.closing.is_set():
                    return
                if assembling and len(message) > wsmaxframe:
                    raise ValueError("websocket message is too large")
        except Exception as problem:
            if not self.closing.is_set():
                self.record(4, "websocket read failed: " + str(problem))
                self.record(3, b"")
        finally:
            self.shutdownsock()

    def start(self):
        self.reader = threading.Thread(target=self.run, daemon=True)
        self.reader.start()


def wsopen(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("ws", "wss"):
        raise ValueError("WebSocket.connect: a ws:// or wss:// url is expected")
    host = parts.hostname
    if not host:
        raise ValueError("WebSocket.connect: the url has no host")
    secure = parts.scheme == "wss"
    port = parts.port or (443 if secure else 80)
    path = parts.path or "/"
    if parts.query:
        path += "?" + parts.query
    key = base64.b64encode(os.urandom(16)).decode("ascii")
    sock = socket.create_connection((host, port), timeout=10)
    client = None
    try:
        if secure:
            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
        client = wsclient(sock)
        hostheader = parts.netloc or host
        request = (
            "GET %s HTTP/1.1\r\n"
            "Host: %s\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            "Sec-WebSocket-Key: %s\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "User-Agent: BetterIncognito/3.0\r\n\r\n" % (path, hostheader, key)
        )
        sock.sendall(request.encode("ascii"))
        statusline = client.readline().decode("iso-8859-1", "replace").strip()
        headers = {}
        while True:
            line = client.readline().decode("iso-8859-1", "replace")
            if line in ("\r\n", "\n", ""):
                break
            name, _, value = line.partition(":")
            headers[name.strip().lower()] = value.strip()
        if " 101" not in statusline:
            raise ValueError("WebSocket.connect: " + url + " refused the upgrade (" + statusline + ")")
        expected = base64.b64encode(hashlib.sha1((key + wsguid).encode("ascii")).digest()).decode("ascii")
        if headers.get("sec-websocket-accept") != expected:
            raise ValueError("WebSocket.connect: " + url + " gave a bad handshake")
        sock.settimeout(None)
        client.start()
        return client
    except Exception:
        if client is not None:
            client.closing.set()
            client.shutdownsock()
        else:
            try:
                sock.close()
            except OSError:
                pass
        raise


def wsfind(clientid):
    with wslock:
        return wsclients.get(clientid)


def wsdrop(clientid):
    with wslock:
        client = wsclients.pop(clientid, None)
    if client is None:
        return False
    client.closing.set()
    client.sendclose()
    client.shutdownsock()
    reader = client.reader
    if reader is not None and reader is not threading.current_thread():
        reader.join(timeout=2)
    return True


def wscloseall():
    with wslock:
        ids = list(wsclients.keys())
    for clientid in ids:
        wsdrop(clientid)

allowedmethods = ("GET", "HEAD", "POST", "PUT", "DELETE", "OPTIONS", "PATCH")
useragent = "BetterIncognito/3.0"

def sendrequest(payload):
    url = payload.get("url", "")
    if not isinstance(url, str) or not url:
        return ({"Success": False, "Body": "a Url is required", "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

    method = str(payload.get("method", "GET")).upper()
    if method not in allowedmethods:
        return ({"Success": False, "Body": "unsupported method: " + method, "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

    headers = {}
    for key, value in (payload.get("headers") or {}).items():
        headers[str(key)] = str(value)

    cookies = payload.get("cookies") or {}
    if cookies:
        joined = "; ".join("%s=%s" % (key, value) for key, value in cookies.items())
        existing = headers.get("Cookie") or headers.get("cookie")
        headers["Cookie"] = (existing + "; " + joined) if existing else joined

    if not any(name.lower() == "user-agent" for name in headers):
        headers["User-Agent"] = useragent

    if payload.get("nocache"):
        headers["Cache-Control"] = "no-cache"
        headers["Pragma"] = "no-cache"

    body = payload.get("body", "")
    encoded = body.encode("utf-8") if isinstance(body, str) and body else None
    if encoded is not None and method in ("GET", "HEAD"):
        if not any(name.lower() == "content-type" for name in headers):
            headers["Content-Type"] = "application/x-www-form-urlencoded"

    try:
        requested = urllib.request.Request(url, data=encoded, headers=headers, method=method)
        with urllib.request.urlopen(requested, timeout=30) as response:
            raw = response.read()
            if response.headers.get("Content-Encoding", "").lower() == "gzip":
                import gzip as _gzip
                raw = _gzip.decompress(raw)
            text = base64.b64encode(raw).decode("ascii")
            answer = {
                "Success": 200 <= response.status < 400,
                "Body": text,
                "StatusCode": response.status,
                "StatusMessage": response.reason or "",
                "Headers": dict(response.headers.items()),
            }
            return (answer, False)
    except urllib.error.HTTPError as problem:
        raw = problem.read()
        text = base64.b64encode(raw).decode("ascii")
        answer = {
            "Success": False,
            "Body": text,
            "StatusCode": problem.code,
            "StatusMessage": problem.reason or "",
            "Headers": dict(problem.headers.items()) if problem.headers else {},
        }
        return (answer, False)
    except urllib.error.URLError as problem:
        return ({"Success": False, "Body": str(problem.reason), "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)
    except Exception as problem:
        return ({"Success": False, "Body": str(problem), "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

def cryptrandom(size):
    if isinstance(size, bool) or not isinstance(size, int) or size < 0 or size > 1048576:
        raise denied("crypt.random: invalid size")
    return base64.b64encode(secrets.token_bytes(size)).decode("ascii")

def gethwid():
    import hashlib
    import platform
    import winreg

    machine_id = ""
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
            machine_id = winreg.QueryValueEx(key, "MachineGuid")[0]
    except Exception:
        machine_id = ""
    if not machine_id:
        try:
            import uuid

            machine_id = str(uuid.getnode())
        except Exception:
            machine_id = platform.node()
    seed = str(machine_id) + "|" + platform.node() + "|" + platform.system() + "|" + platform.machine()
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()


def regexescape(text):
    import re

    return re.escape(str(text))


def regexmatch(pattern, text):
    import json
    import re

    try:
        match = re.search(pattern, str(text))
    except re.error as problem:
        raise denied("regex: " + str(problem))
    if match is None:
        return json.dumps({"captures": None})
    captures = [match.group(0)]
    for group in match.groups():
        captures.append(group if group is not None else "")
    return json.dumps({"captures": captures})


def regexreplace(pattern, text, replacement):
    import re

    try:
        return re.sub(pattern, replacement, str(text))
    except re.error as problem:
        raise denied("regex: " + str(problem))


def renamefile(oldpath, newpath):
    oldtarget = vault.resolve(oldpath)
    if not os.path.isfile(oldtarget):
        raise denied("no such file: " + str(oldpath))
    if "/" not in str(newpath) and "\\" not in str(newpath):
        newtarget = os.path.join(os.path.dirname(oldtarget), str(newpath))
    else:
        newtarget = vault.resolve(newpath)
    if vault.blocked(newtarget):
        raise denied("extension is blocked: " + str(newpath))
    parent = os.path.dirname(newtarget)
    if parent and not os.path.isdir(parent):
        raise denied("the parent folder does not exist: " + str(newpath))
    os.replace(oldtarget, newtarget)
    return "ok"


def movefile(oldpath, newpath):
    oldtarget = vault.resolve(oldpath)
    newtarget = vault.resolve(newpath)
    if not os.path.isfile(oldtarget):
        raise denied("no such file: " + str(oldpath))
    if vault.blocked(newtarget):
        raise denied("extension is blocked: " + str(newpath))
    parent = os.path.dirname(newtarget)
    if parent and not os.path.isdir(parent):
        raise denied("the parent folder does not exist: " + str(newpath))
    os.replace(oldtarget, newtarget)
    return "ok"


def messagebox(text, caption, kind):
    import ctypes

    MB_OK = 0
    MB_OKCANCEL = 1
    MB_YESNOCANCEL = 3
    MB_YESNO = 4
    MB_ICONERROR = 0x10
    MB_ICONQUESTION = 0x20
    MB_ICONWARNING = 0x30
    MB_ICONINFORMATION = 0x40

    kind = int(kind) if isinstance(kind, (int, float)) else 0
    if kind == 1:
        flags = MB_OKCANCEL
    elif kind == 2:
        flags = MB_YESNO
    elif kind == 3:
        flags = MB_YESNOCANCEL
    elif kind in (16, 32, 48, 64):
        flags = MB_OK | kind
    else:
        flags = kind

    result = ctypes.windll.user32.MessageBoxW(None, str(text), str(caption), flags)
    return str(int(result))


def _clipboard_api():
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.argtypes = []
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE

    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.restype = wintypes.HGLOBAL
    kernel32.GlobalSize.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalSize.restype = ctypes.c_size_t

    return user32, kernel32


def getclipboard():
    user32, kernel32 = _clipboard_api()
    opened = False
    for _ in range(10):
        if user32.OpenClipboard(None):
            opened = True
            break
        time.sleep(0.05)
    if not opened:
        return ""
    try:
        handle = user32.GetClipboardData(13)
        if not handle:
            return ""
        locked = kernel32.GlobalLock(handle)
        if not locked:
            return ""
        try:
            size = kernel32.GlobalSize(handle)
            if not size:
                return ""
            raw = ctypes.string_at(locked, size)
            return raw.decode("utf-16-le", "replace").split("\x00", 1)[0]
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def setclipboard(text):
    if not isinstance(text, str):
        raise denied("setclipboard: expected a string")
    user32, kernel32 = _clipboard_api()
    opened = False
    for _ in range(10):
        if user32.OpenClipboard(None):
            opened = True
            break
        time.sleep(0.05)
    if not opened:
        raise denied("setclipboard: clipboard unavailable")
    try:
        user32.EmptyClipboard()
        payload = text.encode("utf-16-le") + b"\x00\x00"
        memory = kernel32.GlobalAlloc(0x0002, len(payload))
        if not memory:
            raise denied("setclipboard: out of memory")
        locked = kernel32.GlobalLock(memory)
        if not locked:
            kernel32.GlobalFree(memory)
            raise denied("setclipboard: out of memory")
        ctypes.memmove(locked, payload, len(payload))
        kernel32.GlobalUnlock(memory)
        if not user32.SetClipboardData(13, memory):
            kernel32.GlobalFree(memory)
            raise denied("setclipboard: could not set the clipboard")
    finally:
        user32.CloseClipboard()
    return "ok"


def _console_instance():
    try:
        from src.ui.interface import BetterIncognitoInterface
    except Exception:
        return None
    return getattr(BetterIncognitoInterface, "instance", None)


def rconsolecreate():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.ConsoleCreate()
        except Exception:
            pass
    return "ok"


def rconsoledestroy():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.ConsoleDestroy()
        except Exception:
            pass
    return "ok"


def rconsoleshow():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.ConsoleShow()
        except Exception:
            pass
    return "ok"


def rconsolehidden():
    instance = _console_instance()
    if instance is None:
        return True
    try:
        return bool(instance.interface_api.ConsoleHidden())
    except Exception:
        return True


def rconsoleprint(text, kind="output"):
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.ConsolePrint(str(text), kind)
        except Exception:
            pass
    return "ok"


def rconsolesettitle(title):
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.ConsoleSetTitle(str(title))
        except Exception:
            pass
    return "ok"


def rconsoleclear():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.ConsoleClear()
        except Exception:
            pass
    return "ok"


routes = {
    "readfile": lambda body: base64.b64encode(vault.readfile(body.get("path", ""))).decode("ascii"),
    "writefile": lambda body: "ok" if vault.writefile(body.get("path", ""), base64.b64decode(body.get("data", "")) if body.get("encoding") == "base64" else body.get("data", "")) else "fail",
    "appendfile": lambda body: "ok" if vault.appendfile(body.get("path", ""), base64.b64decode(body.get("data", "")) if body.get("encoding") == "base64" else body.get("data", "")) else "fail",
    "isfile": lambda body: "true" if vault.isfile(body.get("path", "")) else "false",
    "isfolder": lambda body: "true" if vault.isfolder(body.get("path", "")) else "false",
    "makefolder": lambda body: "ok" if vault.makefolder(body.get("path", "")) else "fail",
    "delfile": lambda body: "ok" if vault.delfile(body.get("path", "")) else "fail",
    "delfolder": lambda body: "ok" if vault.delfolder(body.get("path", "")) else "fail",
    "listfiles": lambda body: "\n".join(vault.listfiles(body.get("path", ""), bool(body.get("recursive", False)))),
    "getcustomasset": lambda body: vault.getcustomasset(body.get("path", "")),
    "request": lambda body: json.dumps(sendrequest(body)[0]),
    "setclipboard": lambda body: setclipboard(body.get("text", "")),
    "getclipboard": lambda body: getclipboard(),
    "messagebox": lambda body: messagebox(body.get("text", ""), body.get("caption", ""), body.get("kind", 0)),
    "crypt_random": lambda body: cryptrandom(body.get("size", 0)),
    "gethwid": lambda body: gethwid(),
    "renamefile": lambda body: renamefile(body.get("old", ""), body.get("new", "")),
    "movefile": lambda body: movefile(body.get("old", ""), body.get("new", "")),
    "regex_escape": lambda body: regexescape(body.get("text", "")),
    "regex_match": lambda body: regexmatch(body.get("pattern", ""), body.get("text", "")),
    "regex_replace": lambda body: regexreplace(body.get("pattern", ""), body.get("text", ""), body.get("replacement", "")),
    "rconsolecreate": lambda body: rconsolecreate(),
    "rconsoledestroy": lambda body: rconsoledestroy(),
    "rconsoleshow": lambda body: rconsoleshow(),
    "rconsolehidden": lambda body: "true" if rconsolehidden() else "false",
    "rconsoleprint": lambda body: rconsoleprint(body.get("text", "")),
    "rconsoleinfo": lambda body: rconsoleprint(body.get("text", ""), "info"),
    "rconsolewarn": lambda body: rconsoleprint(body.get("text", ""), "warning"),
    "rconsoleerr": lambda body: rconsoleprint(body.get("text", ""), "error"),
    "rconsolesettitle": lambda body: rconsolesettitle(body.get("title", "")),
    "rconsoleclear": lambda body: rconsoleclear(),
}

class handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def log_request(self, *args):
        return

    def log_error(self, *args):
        return

    def send(self, code, payload, contenttype="text/plain"):
        body = payload if isinstance(payload, bytes) else str(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", contenttype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def runner(self):
        server = getattr(self, "server", None)
        owned = getattr(server, "runner", None) if server is not None else None
        if owned is not None:
            return owned
        return listener.get("runner")

    def doget(self):
        if self.path.startswith("/health"):
            runner = self.runner()
            holder = bool(runner is not None and runner.holderaddr())
            attached = False
            pid = 0
            if runner is not None:
                mem = getattr(runner, "mem", None)
                if mem is not None and mem.valid():
                    pid = getattr(mem, "pid", 0) or 0
                    base = getattr(mem, "base", 0) or 0
                    attached = bool(base and mem.readbytes(base, 2))
            self.send(200, json.dumps({
                "ok": True,
                "port": self.server.server_address[1] if self.server else port,
                "process": os.getpid(),
                "runner": id(runner) if runner is not None else 0,
                "listener": listener["active"],
                "generation": listener.get("generation", 0),
                "holder": holder,
                "attached": attached,
                "pid": pid,
                "stale": bool(pid and not attached),
            }), "application/json")
            return
        self.send(404, "not found")

    def dolisten(self, body):
        if not listener["active"]:
            self.send(503, "the listener is not running")
            return
        name = ""
        generation = ""
        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        for pair in query.split("&"):
            if pair.startswith("c="):
                name = pair[2:]
            elif pair.startswith("g="):
                generation = pair[2:]
        if not name:
            self.send(400, "a module name is required")
            return
        if generation and generation != str(listener["generation"]):
            self.send(409, "stale")
            return
        item = queue.take(2.5)
        if item is None:
            self.send(204, "")
            return
        runner = self.runner()
        if runner is None:
            item.message = "the bridge has no memory access"
            item.done.set()
            queue.items.appendleft(item)
            self.send(503, item.message)
            return
        if not runner.holderaddr():
            item.message = "the listener holder is missing"
            item.done.set()
            queue.items.appendleft(item)
            self.send(503, item.message)
            return
        try:
            ok, detail = runner.fill(name, item.source)
        except Exception as problem:
            item.message = str(problem)
            item.done.set()
            queue.items.appendleft(item)
            self.send(500, item.message)
            return
        if not ok:
            item.message = str(detail)
            item.done.set()
            self.send(422, item.message)
            return
        item.ok = True
        self.send(200, "ok")
        item.done.set()

    def dochunk(self, body):
        runner = self.runner()
        if runner is None:
            self.send(503, "the bridge has no memory access")
            return
        if not runner.holderaddr():
            self.send(503, "the listener holder is missing")
            return
        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        name = ""
        chunkname = ""
        for pair in query.split("&"):
            if pair.startswith("c="):
                name = urllib.parse.unquote(pair[2:])
            elif pair.startswith("n="):
                chunkname = urllib.parse.unquote(pair[2:])
        if not name:
            self.send(400, "a module name is required")
            return
        if not body:
            self.send(400, "empty script")
            return
        try:
            source = body.decode("utf-8")
        except UnicodeDecodeError:
            self.send(400, "the script is not valid utf-8")
            return
        if len(source) > 4 * 1024 * 1024:
            self.send(413, "script is too large")
            return
        ok, detail = runner.fill(name, source, chunkname)
        if not ok:
            self.send(422, str(detail))
            return
        self.send(200, "ok")

    def dows(self, name, body):
        if name == "ws_connect":
            url = body.decode("utf-8", "replace").strip()
            try:
                client = wsopen(url)
            except Exception as problem:
                text = str(problem)
                if not text.startswith("WebSocket.connect:"):
                    text = "WebSocket.connect: " + text
                self.send(500, text)
                return
            with wslock:
                clientid = str(wsnextid[0])
                wsnextid[0] += 1
                wsclients[clientid] = client
            self.send(200, clientid)
            return
        if name == "ws_send":
            separator = body.find(b"\n")
            if separator < 0:
                self.send(400, "ws_send: expected a connection id and data")
                return
            clientid = body[:separator].decode("ascii", "replace").strip()
            client = wsfind(clientid)
            if client is None or client.closing.is_set():
                self.send(404, "WebSocket: the connection is not open")
                return
            try:
                client.sendframe(1, body[separator + 1:])
            except OSError as problem:
                self.send(500, "ws_send: the frame was refused (" + str(problem) + ")")
                return
            self.send(200, "1")
            return
        clientid = body.decode("ascii", "replace").strip()
        if name == "ws_poll":
            client = wsfind(clientid)
            if client is None:
                self.send(404, "WebSocket: the connection is not open")
                return
            self.send(200, client.drain())
            return
        self.send(200, "1" if wsdrop(clientid) else "0")

    def dopost(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b""

        if self.path.startswith("/ls"):
            self.dolisten(body)
            return

        if self.path.startswith("/chunk"):
            self.dochunk(body)
            return

        if self.path.startswith("/execute"):
            try:
                source = body.decode("utf-8")
            except UnicodeDecodeError:
                self.send(400, "the script is not valid utf-8")
                return
            if not source.strip():
                self.send(400, "empty script")
                return
            queue.offer(source)
            self.send(200, "queued")
            return

        if self.path.startswith("/compile"):
            try:
                request = json.loads(body.decode("utf-8"))
                source = request.get("source", "")
                name = request.get("name", "")
            except ValueError:
                self.send(400, "bad request")
                return
            if not isinstance(source, str) or not source:
                self.send(400, "source is required")
                return
            if name:
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                ok, detail = runner.fill(name, source)
                if not ok:
                    self.send(422, str(detail))
                    return
                self.send(200, "ok")
                return
            raw = bytecode.compile("return function(...)\n" + source + "\nend", 0, 1)
            if not raw:
                self.send(422, bytecode.error or "compile failed")
                return
            blob = bytecode.buildblob(raw)
            if not blob:
                self.send(422, "sign failed")
                return
            self.send(200, blob, "application/octet-stream")
            return

        if self.path.startswith("/fs/"):
            name = self.path[4:].split("?")[0].strip("/")
            if name in ("ws_connect", "ws_send", "ws_poll", "ws_close"):
                self.dows(name, body)
                return
            if name in ("writefile", "appendfile") and "?" in self.path:
                from urllib.parse import unquote, parse_qs

                query = self.path.split("?", 1)[1]
                params = parse_qs(query)
                path = unquote(params.get("path", [""])[0])
                try:
                    if name == "writefile":
                        vault.writefile(path, body)
                    else:
                        vault.appendfile(path, body)
                    self.send(200, "ok")
                except denied as problem:
                    self.send(403, str(problem))
                except OSError as problem:
                    self.send(500, str(problem))
                return
            try:
                request = json.loads(body.decode("utf-8")) if body else {}
            except ValueError:
                self.send(400, "bad request")
                return
            if name == "getscriptbytecode":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.scriptbytecode(request.get("path", ""))
                if failed:
                    self.send(404, "the script bytecode is not readable")
                    return
                self.send(200, text)
                return
            if name == "getcustomasset":
                runner = self.runner()
                pid = 0
                if runner is not None and getattr(runner, "mem", None) is not None:
                    pid = getattr(runner.mem, "pid", 0) or 0
                try:
                    self.send(200, vault.getcustomasset(request.get("path", ""), pid))
                except denied as problem:
                    self.send(403, str(problem))
                except OSError as problem:
                    self.send(500, str(problem))
                return
            action = routes.get(name)
            if action is None:
                self.send(404, "unknown filesystem call")
                return
            try:
                self.send(200, action(request))
            except denied as problem:
                self.send(403, str(problem))
            except ValueError as problem:
                self.send(400, str(problem))
            except OSError as problem:
                self.send(500, str(problem))
            return

        self.send(404, "not found")

    do_GET = doget
    do_POST = dopost

def strictbind(self):
    self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    ThreadingHTTPServer.server_bind(self)

class strictserver(ThreadingHTTPServer):
    allow_reuse_address = False
    daemon_threads = True

strictserver.server_bind = strictbind

class bridge:
    def __init__(self, mem=None, root=None, offs=None):
        self.mem = mem
        self.root = root
        self.offs = offs
        self.service = None
        self.server = None
        self.thread = None
        self.runstate = False
        self.ignored = []
        self.error = ""

    @property
    def running(self):
        return self.runstate

    def startservice(self):
        if self.mem is None or self.root is None or self.offs is None:
            return False
        if self.service is None:
            self.service = chunkservice.service(self.mem, self.root, self.offs)
            self.service.vault = vault
        return True

    def holder(self):
        if self.root is None or not self.root.addr:
            return None
        coregui = self.root.findchild("CoreGui")
        if coregui is None or not coregui.addr:
            return None
        node = coregui.findchild("bihost")
        if node is None or not getattr(node, "addr", 0):
            return None
        return node

    def usable(self):
        if self.mem is None or not self.mem.valid():
            return False
        if self.root is None or not self.root.addr:
            return False
        return not self.stale()

    def holderaddr(self):
        node = self.holder()
        if node is None:
            return 0
        return getattr(node, "addr", 0) or 0

    def scriptbytecode(self, name):
        if self.service is None:
            return ("", True)
        return self.service.scriptbytecode({"path": name})

    def fill(self, name, source, chunkname=None):
        if self.mem is None or not self.mem.valid():
            return (False, "roblox is not attached")
        holder = self.holder()
        if holder is None or not holder.addr:
            return (False, "the listener holder is missing")
        node = holder.findchild(name)
        if node is None or not node.addr:
            return (False, "the listener did not create " + name)
        wrapped = "return function(...)\n" + source + "\nend"
        raw = bytecode.compile(wrapped, 0, 1)
        if not raw:
            label = chunkname if chunkname else name
            return (False, "compile failed: " + label + ": " + bytecode.lasterror())
        blob = bytecode.buildblob(raw)
        if not blob:
            return (False, "sign failed")
        ok, detail = chunkpool.installnode(self.mem, node, blob)
        if not ok:
            return (False, detail)
        self.lastfill = {"name": name, "size": len(blob), "container": detail["container"]}
        return (True, detail)

    def startserver(self):
        global port
        self.closeforeign()
        self.closeserver()
        self.ignored = []
        first = baseport
        for candidate in range(first, first + portrange):
            server = self.bindsocket(candidate)
            if server is not None:
                self.server = server
                self.thread = threading.Thread(target=server.serve_forever, daemon=True)
                self.thread.start()
                self.runstate = True
                port = candidate
                listener["port"] = candidate
                listener["server"] = server
                self.error = ""
                return True
            if self.foreign(candidate):
                self.ignored.append(candidate)
        self.error = "no free port in %d..%d" % (first, first + portrange - 1)
        return False

    def probe(self, candidate, timeout=0.5):
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/health" % candidate, timeout=timeout) as answer:
                if answer.status != 200:
                    return None
                return json.loads(answer.read(4096).decode("utf-8", "replace"))
        except Exception:
            return None

    def foreign(self, candidate):
        report = self.probe(candidate)
        if not report:
            return False
        return report.get("process") != os.getpid() or report.get("port") != candidate

    def bindsocket(self, candidate):
        try:
            server = strictserver(("127.0.0.1", candidate), handler)
        except OSError:
            return None
        server.runner = self
        servers.append(server)
        return server

    def closeserver(self):
        closed = []
        for server in (self.server,):
            if server is None or any(server is item for item in closed):
                continue
            closed.append(server)
            self.shutdownsafe(server)
        for server in list(servers):
            if getattr(server, "runner", None) is not self:
                continue
            servers.remove(server)
            if any(server is item for item in closed):
                continue
            closed.append(server)
            self.shutdownsafe(server)
        if self.thread is not None and self.thread is not threading.current_thread():
            deadline = time.time() + 1.5
            while self.thread.is_alive() and time.time() < deadline:
                try:
                    self.thread.join(0.05)
                except KeyboardInterrupt:
                    continue
                except Exception:
                    break
        self.server = None
        self.thread = None
        for server in closed:
            if listener.get("server") is server:
                listener["server"] = None
        self.runstate = False

    def closeforeign(self):
        existing = listener.get("server")
        if existing is None or existing is self.server:
            return
        owner = getattr(existing, "runner", None)
        if owner is not None and owner is not self:
            owner.server = None
            owner.thread = None
            owner.runstate = False
        if existing in servers:
            servers.remove(existing)
        self.shutdownsafe(existing)
        listener["server"] = None

    def shutdownsafe(self, server, wait=1.5):
        guard = threading.Thread(target=server.shutdown, daemon=True)
        guard.start()
        deadline = time.time() + wait
        while guard.is_alive() and time.time() < deadline:
            try:
                guard.join(0.05)
            except KeyboardInterrupt:
                continue
            except Exception:
                break
        try:
            server.server_close()
        except Exception:
            pass
        for entry in list(servers):
            if entry is server:
                servers.remove(entry)

    def stale(self):
        if self.mem is None:
            return "roblox is not attached"
        if not self.mem.valid():
            return "roblox is not attached"
        base = getattr(self.mem, "base", 0) or 0
        if base and not self.mem.readbytes(base, 2):
            return "the memory handle is stale, roblox restarted"
        return ""

    def start(self):
        problem = self.stale()
        served = self.startservice()
        if problem:
            self.error = problem
            return (False, served)
        listened = self.startserver()
        if listened:
            listener["runner"] = self
            listener["server"] = self.server
            listener["port"] = port
            self.server.runner = self
        else:
            self.closeserver()
            if self.service:
                self.service.stop()
                self.service = None
        return (listened, served)

    def stop(self):
        owns = listener.get("server") is self.server and self.server is not None
        if owns:
            listener["active"] = False
        if listener.get("runner") is self:
            listener["runner"] = None
        wscloseall()
        queue.flush("the bridge stopped")
        self.closeserver()
        service = self.service
        self.service = None
        if service is not None:
            try:
                service.stop()
            except (Exception, KeyboardInterrupt):
                pass
        if self.mem is not None:
            chunkpool.cleanup(self.mem)
        self.runstate = False

    def report(self):
        bound = self.server.server_address[1] if self.server else port
        mem = self.mem
        detail = {
            "port": bound,
            "listening": self.running,
            "workspace": vault.root,
            "error": self.error,
            "attached": bool(mem is not None and mem.valid()),
            "pid": getattr(mem, "pid", 0) or 0,
        }
        detail["stale"] = bool(detail["attached"] and self.stale())
        if self.ignored:
            detail["ignored"] = list(self.ignored)
        if self.service:
            detail.update(self.service.report())
        return detail