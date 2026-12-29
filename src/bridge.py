import base64
import ctypes
import hashlib
import ipaddress
import json
import math
import os
import re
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
from .rbx import luastate
from .update import paths

baseport = 6482
port = baseport
portrange = 160
listener_slots = ("bslot1", "bslot2", "bslot3", "bslot4")
loadslots = tuple("bi_load_%d" % index for index in range(1, 17))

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
listener = {"active": False, "port": port, "container": "", "generation": 0, "token": ""}
servers = []
gc_collect_lock = threading.Lock()
tp_queue = deque()
tp_lock = threading.Lock()


def queue_teleport(source):
    if not isinstance(source, str) or not source.strip():
        return "fail"
    with tp_lock:
        tp_queue.append(source)
    return "ok"


def drain_teleport_queue():
    with tp_lock:
        items = list(tp_queue)
        tp_queue.clear()
    return items


def gc_instances_init(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        return json.dumps({"ok": False, "count": 0})
    holder = runner.holder()
    if holder is None or not holder.addr:
        return json.dumps({"ok": False, "count": 0})
    if not getattr(runner, "ov_value_off", 0):
        probe_name = body.get("probe", "bi_ov_probe")
        probe = holder.findchild(probe_name)
        if probe is None or not probe.addr:
            return json.dumps({"ok": False, "count": 0})
        runner.ov_value_off = luastate.find_object_value_offset(runner.mem, probe.addr, runner.root.addr)
    if not runner.ov_value_off:
        return json.dumps({"ok": False, "count": 0})
    runner.gc_snapshot = luastate.walk_gc_instances(runner.mem, runner.root, runner.offs)
    return json.dumps({"ok": True, "count": len(runner.gc_snapshot)})


def gc_instances_batch(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or not getattr(runner, "ov_value_off", 0):
        return json.dumps({"filled": 0})
    snapshot = getattr(runner, "gc_snapshot", None) or []
    start = max(0, int(body.get("start", 0)))
    count = max(0, min(64, int(body.get("count", 64))))
    if start >= len(snapshot) or count == 0:
        runner.gc_snapshot = []
        return json.dumps({"filled": 0})
    holder = runner.holder()
    if holder is None or not holder.addr:
        return json.dumps({"filled": 0})
    folder = holder.findchild(body.get("folder", "bi_marshal"))
    if folder is None or not folder.addr:
        return json.dumps({"filled": 0})
    prefix = body.get("prefix", "bi_ov_")
    slots = {child.name(): child for child in folder.children()}
    filled = 0
    end = min(len(snapshot), start + count)
    for idx in range(start, end):
        slot = slots.get(f"{prefix}{filled + 1}")
        if slot is None or not slot.addr:
            break
        inst_ptr, ctrl_ptr = snapshot[idx]
        if luastate.write_object_value(runner.mem, slot.addr, runner.ov_value_off, inst_ptr, ctrl_ptr):
            filled += 1
    if end >= len(snapshot):
        runner.gc_snapshot = []
    return json.dumps({"filled": filled})


def getgc_objects(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        raise ValueError("getgc: the bridge is not attached")
    try:
        capacity = int(body.get("capacity", 0))
    except (TypeError, ValueError):
        raise ValueError("getgc: invalid buffer capacity") from None
    if capacity <= 0 or capacity > 0x100000:
        raise ValueError("getgc: invalid buffer capacity")
    include_tables = bool(body.get("include_tables", False))
    token = body.get("token", "")
    if not isinstance(token, str):
        raise ValueError("getgc: invalid buffer token")
    compact = token.replace("-", "")
    if len(compact) < 10:
        raise ValueError("getgc: invalid buffer token")
    try:
        marker = int(compact[:5], 16) * (1 << 20) + int(compact[5:10], 16)
    except ValueError:
        raise ValueError("getgc: invalid buffer token") from None
    root_proto = None
    if "root" in body and body.get("root") is not None:
        root_value = body.get("root")
        if isinstance(root_value, bool):
            raise ValueError("getgc: internal root is unavailable")
        if isinstance(root_value, float) and root_value.is_integer():
            root_value = int(root_value)
        if not isinstance(root_value, int) or root_value <= 0:
            raise ValueError("getgc: internal root is unavailable")
        root_proto = root_value
    mem = runner.mem
    root = runner.root
    offs = runner.offs
    if mem is None or not mem.valid() or not getattr(root, "addr", 0):
        raise ValueError("getgc: the bridge is not attached")
    with gc_collect_lock:
        try:
            count = luastate.collect_gc_objects(
                mem, root, offs, include_tables, capacity, marker, root_proto
            )
        except ValueError:
            raise
        except Exception as problem:
            raise ValueError("getgc: " + str(problem)) from problem
    return str(count)


def clear_teleport_queue():
    with tp_lock:
        tp_queue.clear()
    return "ok"


def fpscap_address(context):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        raise ValueError(context + ": the bridge is not attached")
    mem = runner.mem
    offs = runner.offs
    base = getattr(mem, "base", 0) or 0
    pointer = offs.TaskScheduler.Pointer
    offset = offs.TaskScheduler.MaxFPS
    if mem is None or not mem.valid() or not base or not pointer or not offset:
        raise ValueError(context + ": the task scheduler offset is not configured")
    scheduler = mem.readptr(base + pointer)
    if not scheduler:
        raise ValueError(context + ": the task scheduler is not available")
    return mem, scheduler + offset


def getfpscap(_body):
    mem, address = fpscap_address("getfpscap")
    raw = mem.readbytes(address, 8)
    if len(raw) != 8:
        raise ValueError("getfpscap: could not read the task scheduler")
    delay = struct.unpack("<d", raw)[0]
    if not math.isfinite(delay):
        raise ValueError("getfpscap: invalid task scheduler value")
    if delay <= 0.0:
        return "0"
    fps = 1.0 / delay
    if not math.isfinite(fps):
        return "0"
    rounded = round(fps)
    if abs(fps - rounded) < 1e-6:
        return str(int(rounded))
    return str(fps)


def setfpscap(body):
    if not isinstance(body, dict):
        raise ValueError("setfpscap: invalid request")
    value = body.get("fps")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("setfpscap: invalid FPS")
    fps = float(value)
    if not math.isfinite(fps) or fps < 0.0:
        raise ValueError("setfpscap: invalid FPS")
    mem, address = fpscap_address("setfpscap")
    delay = 1.0 / fps if fps > 0.0 else 0.0
    if not mem.writebytes(address, struct.pack("<d", delay)):
        raise ValueError("setfpscap: could not write the task scheduler")
    return "ok"


def debug_call(operation, body):
    if not isinstance(body, dict):
        raise ValueError("debug: invalid request")
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        raise ValueError("debug: the bridge is not attached")
    mem = runner.mem
    root = runner.root
    offs = runner.offs
    if mem is None or not mem.valid() or not getattr(root, "addr", 0):
        raise ValueError("debug: the bridge is not attached")
    with gc_collect_lock:
        try:
            return operation(mem, root, offs, body)
        except ValueError:
            raise
        except Exception as problem:
            raise ValueError("debug: " + str(problem)) from problem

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
        realroot = os.path.normcase(os.path.realpath(self.root))
        realtarget = os.path.normcase(os.path.realpath(target))
        try:
            contained = os.path.commonpath((realroot, realtarget)) == realroot
        except ValueError:
            contained = False
        if not contained:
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
        payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        if parent:
            os.makedirs(parent, exist_ok=True)
        target = self.resolve(path)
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
    sock = socket.create_connection((host, port), timeout=30)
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

_tls_local = threading.local()


def _get_http_conn(scheme, netloc):
    pool = getattr(_tls_local, "conns", None)
    if pool is None:
        pool = {}
        _tls_local.conns = pool
    key = (scheme, netloc)
    conn = pool.get(key)
    if conn is not None:
        return conn, pool, key
    import http.client
    if scheme == "https":
        conn = http.client.HTTPSConnection(netloc, timeout=60)
    else:
        conn = http.client.HTTPConnection(netloc, timeout=60)
    pool[key] = conn
    return conn, pool, key


blockeddomains = ("roblox.com", "roproxy.com")
blockedhostnames = {"localhost", "localhost.localdomain", "ip6-localhost", "ip6-loopback"}


def blockedaddress(address):
    try:
        parsed = ipaddress.ip_address(str(address).split("%", 1)[0])
    except ValueError:
        return False
    if isinstance(parsed, ipaddress.IPv6Address) and parsed.ipv4_mapped is not None:
        parsed = parsed.ipv4_mapped
    return (
        parsed.is_loopback
        or parsed.is_private
        or parsed.is_link_local
        or parsed.is_unspecified
        or parsed.is_multicast
        or parsed.is_reserved
    )


def blockedhost(host):
    if not isinstance(host, str):
        return True
    host = host.strip().lower().rstrip(".")
    if not host or "%" in host:
        return True
    if host in blockedhostnames or host.endswith(".localhost") or host.endswith(".local") or host.endswith(".localdomain"):
        return True
    for domain in blockeddomains:
        if host == domain or host.endswith("." + domain):
            return True
    try:
        parsed = ipaddress.ip_address(host)
    except ValueError:
        parsed = None
    if parsed is not None:
        return blockedaddress(parsed)
    return False


def validateurl(url):
    if not isinstance(url, str) or not url:
        return (False, "a Url is required")
    if any(ord(character) <= 0x20 or ord(character) == 0x7F for character in url) or "\\" in url:
        return (False, "invalid URL")
    try:
        parsed = urllib.parse.urlsplit(url)
        port = parsed.port
    except ValueError:
        return (False, "invalid URL")
    scheme = (parsed.scheme or "").lower()
    if scheme not in ("http", "https"):
        return (False, "unsupported URL scheme")
    host = parsed.hostname
    if not host:
        return (False, "URL has no host")
    host = host.strip().lower().rstrip(".")
    if blockedhost(host):
        return (False, "request blocked: vulnerable Roblox API endpoint")
    try:
        literal = ipaddress.ip_address(host)
    except ValueError:
        literal = None
    if literal is not None:
        if blockedaddress(literal):
            return (False, "request blocked: private or local address")
        return (True, "")
    try:
        infos = socket.getaddrinfo(host, port or (443 if scheme == "https" else 80), type=socket.SOCK_STREAM)
    except socket.gaierror as problem:
        return (False, "request failed: " + str(problem))
    if not infos:
        return (False, "request failed: host did not resolve")
    for info in infos:
        address = info[4][0]
        if blockedaddress(address):
            return (False, "request blocked: private or local address")
    return (True, "")


def sendrequest(payload):
    url = payload.get("url", "")
    if not isinstance(url, str) or not url:
        return ({"Success": False, "Body": "a Url is required", "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

    method = str(payload.get("method", "GET")).upper()
    if method not in allowedmethods:
        return ({"Success": False, "Body": "unsupported method: " + method, "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

    valid, reason = validateurl(url)
    if not valid:
        return ({"Success": False, "Body": reason, "StatusCode": 0,
                 "StatusMessage": reason, "Headers": {}}, True)

    headers = {}
    for key, value in (payload.get("headers") or {}).items():
        headers[str(key)] = str(value)

    cookies = payload.get("cookies") or {}
    if cookies:
        joined = "; ".join("%s=%s" % (key, value) for key, value in cookies.items())
        existing = headers.get("Cookie") or headers.get("cookie")
        headers["Cookie"] = (existing + "; " + joined) if existing else joined

    if not any(name.lower() == "user-agent" for name in headers):
        headers["User-Agent"] = "Roblox/WinInet" if payload.get("httpget") else useragent

    if payload.get("nocache"):
        headers["Cache-Control"] = "no-cache"
        headers["Pragma"] = "no-cache"

    body = payload.get("body", "")
    currentbody = body.encode("utf-8") if isinstance(body, str) and body else None
    currentmethod = method
    if currentbody is not None and currentmethod in ("GET", "HEAD"):
        if not any(name.lower() == "content-type" for name in headers):
            headers["Content-Type"] = "application/x-www-form-urlencoded"

    currenturl = url
    redirects = 0
    while True:
        parsed = urllib.parse.urlsplit(currenturl)
        scheme = parsed.scheme.lower()
        netloc = parsed.netloc.rsplit("@", 1)[-1]
        target_path = (parsed.path or "/") + (("?" + parsed.query) if parsed.query else "")
        redirect = None
        failure = None
        for attempt in range(2):
            pool = None
            key = None
            conn = None
            try:
                conn, pool, key = _get_http_conn(scheme, netloc)
                conn.request(currentmethod, target_path, body=currentbody, headers=headers)
                resp = conn.getresponse()
                raw = resp.read()
                status = resp.status
                reasontext = resp.reason or ""
                resp_headers = dict(resp.getheaders())
                location = resp.getheader("Location")
                if 300 <= status < 400 and location:
                    redirect = (currenturl, location, status, reasontext, resp_headers)
                    break
                encoding = ""
                for name, value in resp_headers.items():
                    if name.lower() == "content-encoding":
                        encoding = value.lower()
                        break
                if encoding == "gzip":
                    import gzip as _gzip
                    raw = _gzip.decompress(raw)
                return ({
                    "Success": 200 <= status < 400,
                    "Body": base64.b64encode(raw).decode("ascii"),
                    "StatusCode": status,
                    "StatusMessage": reasontext,
                    "Headers": resp_headers,
                }, False)
            except Exception as problem:
                if pool is not None and key is not None:
                    pool.pop(key, None)
                if conn is not None:
                    try:
                        conn.close()
                    except Exception:
                        pass
                if attempt == 1:
                    failure = str(problem)
                    break
        if redirect is None:
            return ({"Success": False, "Body": failure or "request failed",
                     "StatusCode": 0, "StatusMessage": "", "Headers": {}}, True)
        baseurl, location, status, reasontext, resp_headers = redirect
        redirects += 1
        if redirects > 5:
            return ({"Success": False, "Body": "too many redirects",
                     "StatusCode": status, "StatusMessage": reasontext,
                     "Headers": resp_headers}, True)
        nexturl = urllib.parse.urljoin(baseurl, location)
        valid, reason = validateurl(nexturl)
        if not valid:
            return ({"Success": False, "Body": reason, "StatusCode": status,
                     "StatusMessage": "Blocked redirect", "Headers": resp_headers}, True)
        if status in (301, 302, 303) and currentmethod not in ("GET", "HEAD"):
            currentmethod = "GET"
            currentbody = None
            for headerkey in list(headers.keys()):
                if headerkey.lower() in ("content-type", "content-length", "transfer-encoding"):
                    headers.pop(headerkey, None)
        currenturl = nexturl

def cryptrandom(size):
    if isinstance(size, bool) or not isinstance(size, int) or size < 0 or size > 1048576:
        raise denied("crypt.random: invalid size")
    return base64.b64encode(secrets.token_bytes(size)).decode("ascii")

_cached_hwid = None


def gethwid():
    global _cached_hwid
    if _cached_hwid is not None:
        return _cached_hwid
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
    _cached_hwid = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return _cached_hwid


_regexflagbits = {
    "i": re.IGNORECASE,
    "m": re.MULTILINE,
    "s": re.DOTALL,
    "x": re.VERBOSE,
    "a": re.ASCII,
    "u": re.UNICODE,
}
_regexflagorder = "imsxau"


def _regexstring(value, name):
    if not isinstance(value, str):
        raise denied("regex: " + name + " must be a string")
    return value


def _regexinteger(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise denied("regex: " + name + " must be a non-negative integer")
    if isinstance(value, float):
        if not math.isfinite(value) or not value.is_integer():
            raise denied("regex: " + name + " must be a non-negative integer")
        value = int(value)
    if value < 0:
        raise denied("regex: " + name + " must be a non-negative integer")
    return value


def _regexflags(flags):
    flags = _regexstring(flags, "flags")
    seen = set()
    for flag in flags:
        if flag in seen:
            continue
        seen.add(flag)
        if flag not in _regexflagbits:
            raise denied("regex: unknown flag '" + flag + "'")
    if "a" in seen and "u" in seen:
        raise denied("regex: flags 'a' and 'u' are mutually exclusive")
    value = 0
    for flag in _regexflagorder:
        if flag in seen:
            value |= _regexflagbits[flag]
    return value


def _regexcompiled(pattern, flags=""):
    pattern = _regexstring(pattern, "pattern")
    flagvalue = _regexflags(flags)
    try:
        return re.compile(pattern, flagvalue)
    except re.error as problem:
        raise denied(str(problem))


def _regexmatchtable(match):
    groups = {}
    for name, value in match.groupdict().items():
        groups[name] = value if value is not None else ""
    return {
        "matched": True,
        "value": match.group(0),
        "start": match.start() + 1,
        "end": match.end(),
        "captures": [match.group(0)] + [value if value is not None else "" for value in match.groups()],
        "groups": groups,
    }


def regexcompile(pattern, flags=""):
    compiled = _regexcompiled(pattern, flags)
    return json.dumps({"groups": compiled.groups, "names": list(compiled.groupindex.keys())})


def regexescape(text):
    return re.escape(_regexstring(text, "text"))


def regexmatch(pattern, text, flags=""):
    compiled = _regexcompiled(pattern, flags)
    text = _regexstring(text, "text")
    match = compiled.search(text)
    if match is None:
        return json.dumps({"matched": False})
    return json.dumps(_regexmatchtable(match))


def regexmatchall(pattern, text, flags="", limit=0):
    compiled = _regexcompiled(pattern, flags)
    text = _regexstring(text, "text")
    limit = _regexinteger(limit, "limit")
    matches = []
    for match in compiled.finditer(text):
        matches.append(_regexmatchtable(match))
        if limit > 0 and len(matches) >= limit:
            break
    return json.dumps({"matches": matches})


def regexreplace(pattern, text, replacement, flags="", count=0):
    compiled = _regexcompiled(pattern, flags)
    text = _regexstring(text, "text")
    replacement = _regexstring(replacement, "replacement")
    count = _regexinteger(count, "count")
    try:
        return compiled.sub(replacement, text, count=count)
    except (re.error, IndexError) as problem:
        raise denied(str(problem))


def regexsplit(pattern, text, flags="", limit=0):
    compiled = _regexcompiled(pattern, flags)
    text = _regexstring(text, "text")
    limit = _regexinteger(limit, "limit")
    return json.dumps({"parts": compiled.split(text, maxsplit=limit)})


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


_msgbox_lock = threading.Lock()
_msgbox_active = {}


def _run_custom_messagebox(payload):
    from ctypes import wintypes

    box_id = str(payload.get("id") or "")
    title = str(payload.get("title") or "BetterIncognito")
    text = str(payload.get("text") or "")
    buttons = payload.get("buttons") or ["OK"]
    if not isinstance(buttons, list) or not buttons:
        buttons = ["OK"]
    buttons = [str(b) for b in buttons[:16]]
    icon_id = int(payload.get("icon") or 0)
    duration_ms = max(0, min(86400000, int(payload.get("duration_ms") or 0)))

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    LRESULT = ctypes.c_ssize_t
    WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

    class WNDCLASSEXW(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.UINT),
            ("style", wintypes.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int),
            ("hInstance", wintypes.HINSTANCE),
            ("hIcon", wintypes.HICON),
            ("hCursor", wintypes.HCURSOR),
            ("hbrBackground", wintypes.HBRUSH),
            ("lpszMenuName", wintypes.LPCWSTR),
            ("lpszClassName", wintypes.LPCWSTR),
            ("hIconSm", wintypes.HICON),
        ]

    class PAINTSTRUCT(ctypes.Structure):
        _fields_ = [
            ("hdc", wintypes.HDC),
            ("fErase", wintypes.BOOL),
            ("rcPaint", wintypes.RECT),
            ("fRestore", wintypes.BOOL),
            ("fIncUpdate", wintypes.BOOL),
            ("rgbReserved", ctypes.c_byte * 32),
        ]

    class LOGFONTW(ctypes.Structure):
        _fields_ = [
            ("lfHeight", wintypes.LONG),
            ("lfWidth", wintypes.LONG),
            ("lfEscapement", wintypes.LONG),
            ("lfOrientation", wintypes.LONG),
            ("lfWeight", wintypes.LONG),
            ("lfItalic", wintypes.BYTE),
            ("lfUnderline", wintypes.BYTE),
            ("lfStrikeOut", wintypes.BYTE),
            ("lfCharSet", wintypes.BYTE),
            ("lfOutPrecision", wintypes.BYTE),
            ("lfClipPrecision", wintypes.BYTE),
            ("lfQuality", wintypes.BYTE),
            ("lfPitchAndFamily", wintypes.BYTE),
            ("lfFaceName", wintypes.WCHAR * 32),
        ]

    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HMODULE
    kernel32.MulDiv.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
    kernel32.MulDiv.restype = ctypes.c_int

    user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.DefWindowProcW.restype = LRESULT
    user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
    user32.RegisterClassExW.restype = wintypes.ATOM
    user32.UnregisterClassW.argtypes = [wintypes.LPCWSTR, wintypes.HINSTANCE]
    user32.UnregisterClassW.restype = wintypes.BOOL
    user32.LoadCursorW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
    user32.LoadCursorW.restype = wintypes.HCURSOR
    user32.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
    user32.LoadIconW.restype = wintypes.HICON
    user32.CreateWindowExW.argtypes = [
        wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID,
    ]
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.DestroyWindow.argtypes = [wintypes.HWND]
    user32.DestroyWindow.restype = wintypes.BOOL
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.UpdateWindow.argtypes = [wintypes.HWND]
    user32.UpdateWindow.restype = wintypes.BOOL
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.SetFocus.argtypes = [wintypes.HWND]
    user32.SetFocus.restype = wintypes.HWND
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.AdjustWindowRectEx.argtypes = [ctypes.POINTER(wintypes.RECT), wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    user32.AdjustWindowRectEx.restype = wintypes.BOOL
    user32.SystemParametersInfoW.argtypes = [wintypes.UINT, wintypes.UINT, ctypes.c_void_p, wintypes.UINT]
    user32.SystemParametersInfoW.restype = wintypes.BOOL
    user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    user32.GetSystemMetrics.restype = ctypes.c_int
    user32.GetDC.argtypes = [wintypes.HWND]
    user32.GetDC.restype = wintypes.HDC
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    user32.ReleaseDC.restype = ctypes.c_int
    user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetClientRect.restype = wintypes.BOOL
    user32.BeginPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
    user32.BeginPaint.restype = wintypes.HDC
    user32.EndPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
    user32.EndPaint.restype = wintypes.BOOL
    user32.FillRect.argtypes = [wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.HBRUSH]
    user32.FillRect.restype = ctypes.c_int
    user32.DrawIconEx.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.HICON, ctypes.c_int, ctypes.c_int, wintypes.UINT, wintypes.HBRUSH, wintypes.UINT]
    user32.DrawIconEx.restype = wintypes.BOOL
    user32.DrawTextW.argtypes = [wintypes.HDC, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.RECT), wintypes.UINT]
    user32.DrawTextW.restype = ctypes.c_int
    user32.GetSysColor.argtypes = [ctypes.c_int]
    user32.GetSysColor.restype = wintypes.DWORD
    user32.SetTimer.argtypes = [wintypes.HWND, ctypes.c_size_t, wintypes.UINT, ctypes.c_void_p]
    user32.SetTimer.restype = ctypes.c_size_t
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = LRESULT
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostMessageW.restype = wintypes.BOOL
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.GetMessageW.restype = wintypes.BOOL
    user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
    user32.TranslateMessage.restype = wintypes.BOOL
    user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
    user32.DispatchMessageW.restype = LRESULT

    gdi32.GetDeviceCaps.argtypes = [wintypes.HDC, ctypes.c_int]
    gdi32.GetDeviceCaps.restype = ctypes.c_int
    gdi32.CreateFontIndirectW.argtypes = [ctypes.POINTER(LOGFONTW)]
    gdi32.CreateFontIndirectW.restype = wintypes.HFONT
    gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    gdi32.SelectObject.restype = wintypes.HGDIOBJ
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    gdi32.DeleteObject.restype = wintypes.BOOL
    gdi32.SetBkMode.argtypes = [wintypes.HDC, ctypes.c_int]
    gdi32.SetBkMode.restype = ctypes.c_int
    gdi32.SetTextColor.argtypes = [wintypes.HDC, wintypes.COLORREF]
    gdi32.SetTextColor.restype = wintypes.COLORREF
    gdi32.GetTextExtentPoint32W.argtypes = [wintypes.HDC, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.SIZE)]
    gdi32.GetTextExtentPoint32W.restype = wintypes.BOOL
    gdi32.GetStockObject.argtypes = [ctypes.c_int]
    gdi32.GetStockObject.restype = wintypes.HGDIOBJ

    state = {
        "hwnd": None,
        "close_requested": False,
        "closed": False,
        "choice": "",
        "font": None,
        "owns_font": False,
        "icon": None,
        "margin": 16,
        "icon_size": 32,
        "text_x": 0,
        "text_y": 16,
        "text_width": 420,
        "text_height": 0,
        "deadline": time.monotonic() + (duration_ms / 1000.0) if duration_ms else 0.0,
    }

    with _msgbox_lock:
        existing = _msgbox_active.get(box_id)
        if existing and existing.get("close_requested"):
            _msgbox_active.pop(box_id, None)
            return "ForceClosed"
        if box_id:
            _msgbox_active[box_id] = state

    def wnd_proc(hwnd, msg, wparam, lparam):
        if msg == 0x0010:
            state["choice"] = "ForceClosed" if state["close_requested"] else "Closed"
            user32.DestroyWindow(hwnd)
            return 0
        if msg == 0x0113:
            if wparam == 1 and duration_ms and time.monotonic() >= state["deadline"]:
                state["choice"] = "TimedOut"
                user32.DestroyWindow(hwnd)
            return 0
        if msg == 0x0111:
            if ((wparam >> 16) & 0xFFFF) == 0:
                idx = (wparam & 0xFFFF) - 1000
                if 0 <= idx < len(buttons):
                    state["choice"] = buttons[idx]
                user32.DestroyWindow(hwnd)
            return 0
        if msg == 0x0100 and wparam == 0x1B:
            user32.SendMessageW(hwnd, 0x0010, 0, 0)
            return 0
        if msg == 0x000F:
            ps = PAINTSTRUCT()
            dc = user32.BeginPaint(hwnd, ctypes.byref(ps))
            client = wintypes.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(client))
            user32.FillRect(dc, ctypes.byref(client), ctypes.c_void_p(6))
            prev = gdi32.SelectObject(dc, state["font"])
            gdi32.SetBkMode(dc, 1)
            gdi32.SetTextColor(dc, user32.GetSysColor(8))
            if state["icon"]:
                user32.DrawIconEx(dc, state["margin"], state["text_y"], state["icon"], state["icon_size"], state["icon_size"], 0, None, 3)
            rect = wintypes.RECT(state["text_x"], state["text_y"], state["text_x"] + state["text_width"], state["text_y"] + state["text_height"])
            user32.DrawTextW(dc, text if text else " ", -1, ctypes.byref(rect), 0x0000 | 0x0010 | 0x0800)
            gdi32.SelectObject(dc, prev)
            user32.EndPaint(hwnd, ctypes.byref(ps))
            return 0
        if msg == 0x0014:
            return 1
        if msg == 0x0002:
            state["closed"] = True
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    proc_ref = WNDPROC(wnd_proc)
    hinstance = kernel32.GetModuleHandleW(None)
    class_name = f"PySploitMsgBox_{threading.get_ident()}_{int(time.monotonic() * 1000)}"

    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.style = 0x0008
    wc.lpfnWndProc = proc_ref
    wc.hInstance = hinstance
    wc.hCursor = user32.LoadCursorW(None, ctypes.c_void_p(32512))
    wc.lpszClassName = class_name
    if not user32.RegisterClassExW(ctypes.byref(wc)):
        with _msgbox_lock:
            _msgbox_active.pop(box_id, None)
        return "InternalError"

    ex_style = 0x00000001 | 0x00000080
    style = 0x80000000 | 0x00C00000 | 0x00080000 | 0x02000000
    hwnd = user32.CreateWindowExW(ex_style, class_name, title, style, -2147483648, -2147483648, 0, 0, None, None, hinstance, None)
    if not hwnd:
        with _msgbox_lock:
            _msgbox_active.pop(box_id, None)
        return "InternalError"

    state["hwnd"] = hwnd

    try:
        screen_dc = user32.GetDC(None)
        dpi = gdi32.GetDeviceCaps(screen_dc, 88) if screen_dc else 96
        if screen_dc:
            user32.ReleaseDC(None, screen_dc)
        if dpi <= 0:
            dpi = 96

        def scale(v):
            return kernel32.MulDiv(v, dpi, 96)

        state["margin"] = scale(16)
        state["icon_size"] = scale(32)
        state["text_width"] = scale(420)
        button_height = scale(26)
        state["text_y"] = state["margin"]

        lf = LOGFONTW()
        lf.lfHeight = -kernel32.MulDiv(9, dpi, 72)
        lf.lfWeight = 400
        lf.lfCharSet = 1
        lf.lfFaceName = "Segoe UI"
        font = gdi32.CreateFontIndirectW(ctypes.byref(lf))
        if font:
            state["font"] = font
            state["owns_font"] = True
        else:
            state["font"] = gdi32.GetStockObject(17)

        icon_map = {1: 32513, 2: 32514, 3: 32515, 4: 32516}
        if icon_id in icon_map:
            state["icon"] = user32.LoadIconW(None, ctypes.c_void_p(icon_map[icon_id]))

        dc = user32.GetDC(hwnd)
        prev = gdi32.SelectObject(dc, state["font"])
        measure = wintypes.RECT(0, 0, state["text_width"], 0)
        user32.DrawTextW(dc, text if text else " ", -1, ctypes.byref(measure), 0x0400 | 0x0000 | 0x0010 | 0x0800)
        state["text_height"] = measure.bottom - measure.top

        button_widths = []
        buttons_total = 0
        min_btn = scale(90)
        pad_btn = scale(28)
        gap_btn = scale(8)
        for i, label in enumerate(buttons):
            ext = wintypes.SIZE()
            gdi32.GetTextExtentPoint32W(dc, label, len(label), ctypes.byref(ext))
            w = max(min_btn, ext.cx + pad_btn)
            button_widths.append(w)
            buttons_total += w + (gap_btn if i else 0)
        gdi32.SelectObject(dc, prev)
        user32.ReleaseDC(hwnd, dc)

        state["text_x"] = state["margin"] + (state["icon_size"] + state["margin"] if state["icon"] else 0)
        client_width = max(state["text_x"] + state["text_width"] + state["margin"], buttons_total + state["margin"] * 2)
        content_height = max(state["text_height"], state["icon_size"] if state["icon"] else 0)
        client_height = state["margin"] + content_height + state["margin"] + button_height + state["margin"]

        frame = wintypes.RECT(0, 0, client_width, client_height)
        user32.AdjustWindowRectEx(ctypes.byref(frame), style, False, ex_style)
        win_w = frame.right - frame.left
        win_h = frame.bottom - frame.top

        area = wintypes.RECT()
        if not user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(area), 0):
            area = wintypes.RECT(0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1))
        pos_x = max(area.left, area.left + (area.right - area.left - win_w) // 2)
        pos_y = max(area.top, area.top + (area.bottom - area.top - win_h) // 2)
        user32.SetWindowPos(hwnd, None, pos_x, pos_y, win_w, win_h, 0x0004 | 0x0010)

        button_top = client_height - state["margin"] - button_height
        btn_x = (client_width - buttons_total) // 2
        first_btn = None
        for i, label in enumerate(buttons):
            btn_style = 0x40000000 | 0x10000000 | 0x00010000 | (0x00000001 if i == 0 else 0x00000000)
            btn = user32.CreateWindowExW(0, "BUTTON", label, btn_style, btn_x, button_top, button_widths[i], button_height, hwnd, ctypes.c_void_p(1000 + i), hinstance, None)
            if not btn:
                user32.DestroyWindow(hwnd)
                return "InternalError"
            user32.SendMessageW(btn, 0x0030, state["font"], 1)
            if first_btn is None:
                first_btn = btn
            btn_x += button_widths[i] + gap_btn

        if duration_ms:
            user32.SetTimer(hwnd, 1, 50, None)

        if state["close_requested"]:
            state["choice"] = "ForceClosed"
            user32.DestroyWindow(hwnd)
            return "ForceClosed"

        user32.SetWindowPos(hwnd, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010)
        user32.ShowWindow(hwnd, 1)
        user32.UpdateWindow(hwnd)
        user32.SetWindowPos(hwnd, ctypes.c_void_p(-2), 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010)
        user32.SetForegroundWindow(hwnd)
        if first_btn:
            user32.SetFocus(first_btn)

        msg = wintypes.MSG()
        while not state["closed"]:
            ret = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
            if ret <= 0:
                break
            if msg.message == 0x0100 and msg.wParam == 0x1B:
                user32.SendMessageW(hwnd, 0x0010, 0, 0)
                continue
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        if user32.IsWindow(hwnd):
            user32.DestroyWindow(hwnd)
    finally:
        with _msgbox_lock:
            _msgbox_active.pop(box_id, None)
        if state["owns_font"] and state["font"]:
            gdi32.DeleteObject(state["font"])
        user32.UnregisterClassW(class_name, hinstance)

    return state["choice"] or "Closed"


def close_custom_messagebox(payload):
    from ctypes import wintypes

    box_id = str(payload.get("id") or "")
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostMessageW.restype = wintypes.BOOL
    with _msgbox_lock:
        state = _msgbox_active.get(box_id)
        if state is None:
            _msgbox_active[box_id] = {"close_requested": True}
            return "ok"
        state["close_requested"] = True
        hwnd = state.get("hwnd")
    if hwnd:
        user32.PostMessageW(hwnd, 0x0010, 0, 0)
    return "ok"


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
            instance.interface_api.RConsoleCreate()
        except Exception:
            pass
    return "ok"


def rconsoledestroy():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleDestroy()
        except Exception:
            pass
    return "ok"


def rconsoleshow():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleShow()
        except Exception:
            pass
    return "ok"


def rconsolehidden():
    instance = _console_instance()
    if instance is None:
        return True
    try:
        return bool(instance.interface_api.RConsoleHidden())
    except Exception:
        return True


def rconsolehide():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleHide()
        except Exception:
            pass
    return "ok"


def rconsoleprint(text, kind="output"):
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsolePrint(str(text), kind)
        except Exception:
            pass
    return "ok"


def consolelogs(entries):
    instance = _console_instance()
    if instance is not None and isinstance(entries, list):
        try:
            instance.interface_api.ConsoleLogs(entries)
        except Exception:
            pass
    return "ok"


def rconsolesettitle(title):
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleSetTitle(str(title))
        except Exception:
            pass
    return "ok"


def rconsoleinput(body):
    instance = _console_instance()
    if instance is None:
        raise denied("rconsoleinput: RConsole UI unavailable")
    api = instance.interface_api
    operation = body.get("operation")
    try:
        if operation == "start":
            return api.RConsoleInputStart()
        if operation == "poll":
            return json.dumps(api.RConsoleInputPoll(body.get("id", "")))
        if operation == "cancel":
            api.RConsoleInputCancel(body.get("id"))
            return "ok"
    except RuntimeError as problem:
        text = str(problem)
        if not text.startswith("rconsoleinput:"):
            text = "rconsoleinput: " + text
        raise denied(text)
    raise denied("rconsoleinput: invalid operation")


def rconsoleclear():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleClear()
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
    "getfpscap": getfpscap,
    "setfpscap": setfpscap,
    "setclipboard": lambda body: setclipboard(body.get("text", "")),
    "getclipboard": lambda body: getclipboard(),
    "messagebox": lambda body: messagebox(body.get("text", ""), body.get("caption", ""), body.get("kind", 0)),
    "messagebox_custom": lambda body: _run_custom_messagebox(body),
    "messagebox_close": lambda body: close_custom_messagebox(body),
    "crypt_random": lambda body: cryptrandom(body.get("size", 0)),
    "gethwid": lambda body: gethwid(),
    "renamefile": lambda body: renamefile(body.get("old", ""), body.get("new", "")),
    "movefile": lambda body: movefile(body.get("old", ""), body.get("new", "")),
    "regex_compile": lambda body: regexcompile(body.get("pattern", ""), body.get("flags", "")),
    "regex_escape": lambda body: regexescape(body.get("text", "")),
    "regex_match": lambda body: regexmatch(body.get("pattern", ""), body.get("text", ""), body.get("flags", "")),
    "regex_matchall": lambda body: regexmatchall(body.get("pattern", ""), body.get("text", ""), body.get("flags", ""), body.get("limit", 0)),
    "regex_replace": lambda body: regexreplace(body.get("pattern", ""), body.get("text", ""), body.get("replacement", ""), body.get("flags", ""), body.get("count", 0)),
    "regex_split": lambda body: regexsplit(body.get("pattern", ""), body.get("text", ""), body.get("flags", ""), body.get("limit", 0)),
    "consolelogs": lambda body: consolelogs(body.get("entries", [])),
    "rconsolecreate": lambda body: rconsolecreate(),
    "rconsoledestroy": lambda body: rconsoledestroy(),
    "rconsoleshow": lambda body: rconsoleshow(),
    "rconsolehide": lambda body: rconsolehide(),
    "rconsolehidden": lambda body: "true" if rconsolehidden() else "false",
    "rconsoleprint": lambda body: rconsoleprint(body.get("text", "")),
    "rconsoleinfo": lambda body: rconsoleprint(body.get("text", ""), "info"),
    "rconsolewarn": lambda body: rconsoleprint(body.get("text", ""), "warning"),
    "rconsoleerr": lambda body: rconsoleprint(body.get("text", ""), "error"),
    "rconsoleerror": lambda body: rconsoleprint(body.get("text", ""), "error"),
    "rconsolesettitle": lambda body: rconsolesettitle(body.get("title", "")),
    "rconsoleclear": lambda body: rconsoleclear(),
    "rconsoleinput": rconsoleinput,
    "queue_on_teleport": lambda body: queue_teleport(body.get("script", "")),
    "clear_teleport_queue": lambda body: clear_teleport_queue(),
    "gc_instances_init": lambda body: gc_instances_init(body),
    "gc_instances_batch": lambda body: gc_instances_batch(body),
    "getgc": lambda body: getgc_objects(body),
    "debug_nups": lambda body: debug_call(luastate.debug_nups, body),
    "debug_upvalue": lambda body: debug_call(luastate.debug_upvalue, body),
    "debug_upvalues": lambda body: debug_call(luastate.debug_upvalues, body),
    "debug_constants": lambda body: debug_call(luastate.debug_constants, body),
    "debug_constant": lambda body: debug_call(luastate.debug_constant, body),
    "debug_proto": lambda body: debug_call(luastate.debug_proto, body),
    "debug_stack": lambda body: debug_call(luastate.debug_stack, body),
    "debug_source": lambda body: debug_call(luastate.debug_source, body),
    "debug_setinfo": lambda body: debug_call(luastate.debug_setinfo, body),
    "rawmt_get": lambda body: debug_call(luastate.rawmt_get, body),
    "rawmt_set": lambda body: debug_call(luastate.rawmt_set, body),
}

class handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True
    wbufsize = 65536
    timeout = 300

    def log_message(self, fmt, *args):
        return

    def log_request(self, *args):
        return

    def log_error(self, *args):
        return

    def send(self, code, payload, contenttype="text/plain"):
        body = payload if isinstance(payload, bytes) else str(payload).encode("utf-8")
        self.send_response(code)
        if code == 204:
            self.end_headers()
            return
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

    def guard(self):
        portvalue = self.server.server_address[1] if self.server else listener.get("port", port)
        host = (self.headers.get("Host") or "").strip().lower()
        if host != ("127.0.0.1:%d" % portvalue):
            self.send(403, "forbidden")
            return False
        if self.path.startswith("/health"):
            return True
        expected = str(listener.get("token") or "")
        supplied = str(self.headers.get("X-BI-Session") or "")
        try:
            allowed = bool(expected) and secrets.compare_digest(supplied, expected)
        except TypeError:
            allowed = False
        if not allowed:
            self.send(403, "forbidden")
            return False
        return True

    def doget(self):
        if not self.guard():
            return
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
        if name not in listener_slots:
            self.send(400, "invalid listener slot")
            return
        if generation != str(listener["generation"]):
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
            ok, detail = runner.fill(name, item.source, slots=listener_slots)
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
        if name not in loadslots:
            self.send(400, "invalid chunk slot")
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
        ok, detail = runner.fill(name, source, chunkname, slots=loadslots)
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
        if not self.guard():
            return
        try:
            length = max(0, int(self.headers.get("Content-Length") or 0))
        except ValueError:
            self.send(400, "invalid Content-Length")
            return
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
                if name not in listener_slots and name not in loadslots and name not in chunkpool.slotnames:
                    self.send(400, "invalid compile slot")
                    return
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
            raw = bytecode.compilewrapped(source, 2, 1)
            if not raw:
                self.send(422, bytecode.formaterror("", name))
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
                text, failed = runner.scriptbytecode(request)
                if failed:
                    self.send(404, "the script bytecode is not readable")
                    return
                self.send(200, text)
                return
            if name == "scriptstate":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.scriptstate(request)
                if failed:
                    self.send(404, text or "the script state is not readable")
                    return
                self.send(200, text)
                return
            if name == "fireclickdetector":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.fireclickdetector(request)
                if failed:
                    self.send(400, text or "the native call failed")
                    return
                self.send(200, text)
                return
            if name == "fireproximityprompt":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.fireproximityprompt(request)
                if failed:
                    self.send(400, text or "the native call failed")
                    return
                self.send(200, text)
                return
            if name == "firetouchinterest":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.firetouchinterest(request)
                if failed:
                    self.send(400, text or "the native call failed")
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
    request_queue_size = 128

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

    def scriptbytecode(self, payload):
        if self.service is None:
            return ("", True)
        return self.service.scriptbytecode(payload)

    def scriptstate(self, payload):
        if self.service is None:
            return ("", True)
        return self.service.scriptstate(payload)

    def fireclickdetector(self, payload):
        if self.service is None:
            return ("the bridge is not ready", True)
        return self.service.fireclickdetector(payload)

    def fireproximityprompt(self, payload):
        if self.service is None:
            return ("the bridge is not ready", True)
        return self.service.fireproximityprompt(payload)

    def firetouchinterest(self, payload):
        if self.service is None:
            return ("the bridge is not ready", True)
        return self.service.firetouchinterest(payload)

    def fill(self, name, source, chunkname=None, slots=None):
        if self.mem is None or not self.mem.valid():
            return (False, "roblox is not attached")
        if slots is not None and name not in slots:
            return (False, "invalid module slot")
        holder = self.holder()
        if holder is None or not holder.addr:
            return (False, "the listener holder is missing")
        node = holder.findchild(name)
        if node is None or not node.addr:
            return (False, "the listener did not create " + name)
        if node.classname() != "ModuleScript":
            return (False, "the listener slot is not a ModuleScript")
        parent = node.parent()
        if parent is None or parent.addr != holder.addr:
            return (False, "the listener slot has an invalid parent")
        raw = bytecode.compilewrapped(source, 2, 1)
        if not raw:
            return (False, bytecode.formaterror(chunkname or "", name))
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
        clear_teleport_queue()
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
