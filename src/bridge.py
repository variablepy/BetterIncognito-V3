import hashlib
import json
import os
import shutil
import socket
import sys
import threading
import time
import urllib.error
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

    def listfiles(self, path):
        target = self.resolve(path)
        if not os.path.isdir(target):
            raise denied("no such folder: " + str(path))
        return sorted(self.relative(os.path.join(target, name)) for name in os.listdir(target))

    def contentdir(self):
        local = os.environ.get("LOCALAPPDATA", "")
        if not local:
            return None
        versions = os.path.join(local, "Roblox", "Versions")
        if not os.path.isdir(versions):
            return None
        best = None
        beststamp = 0.0
        for name in os.listdir(versions):
            folder = os.path.join(versions, name)
            content = os.path.join(folder, "content")
            if not os.path.isdir(content):
                continue
            stamp = os.path.getmtime(folder)
            if stamp > beststamp:
                beststamp = stamp
                best = content
        return best

    def getcustomasset(self, path):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        content = self.contentdir()
        if content is None:
            raise denied("could not find the roblox content directory")
        with open(target, "rb") as handle:
            payload = handle.read()
        name = hashlib.sha1(payload).hexdigest() + (os.path.splitext(target)[1] or "")
        destination = os.path.join(content, name)
        if not (os.path.isfile(destination) and os.path.getsize(destination) == len(payload)):
            temporary = destination + ".tmp"
            with open(temporary, "wb") as handle:
                handle.write(payload)
            os.replace(temporary, destination)
        return "rbxasset://" + name

vault = workspace()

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
            text = raw.decode("utf-8", "replace")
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
        text = raw.decode("utf-8", "replace")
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

routes = {
    "readfile": lambda body: vault.readfile(body.get("path", "")).decode("utf-8", "replace"),
    "writefile": lambda body: "ok" if vault.writefile(body.get("path", ""), body.get("data", "")) else "fail",
    "appendfile": lambda body: "ok" if vault.appendfile(body.get("path", ""), body.get("data", "")) else "fail",
    "isfile": lambda body: "true" if vault.isfile(body.get("path", "")) else "false",
    "isfolder": lambda body: "true" if vault.isfolder(body.get("path", "")) else "false",
    "makefolder": lambda body: "ok" if vault.makefolder(body.get("path", "")) else "fail",
    "delfile": lambda body: "ok" if vault.delfile(body.get("path", "")) else "fail",
    "delfolder": lambda body: "ok" if vault.delfolder(body.get("path", "")) else "fail",
    "listfiles": lambda body: "\n".join(vault.listfiles(body.get("path", ""))),
    "getcustomasset": lambda body: vault.getcustomasset(body.get("path", "")),
    "request": lambda body: json.dumps(sendrequest(body)[0]),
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
        for pair in query.split("&"):
            if pair.startswith("c="):
                name = urllib.parse.unquote(pair[2:])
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
        ok, detail = runner.fill(name, source)
        if not ok:
            self.send(422, str(detail))
            return
        self.send(200, "ok")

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
            action = routes.get(name)
            if action is None:
                self.send(404, "unknown filesystem call")
                return
            try:
                self.send(200, action(request))
            except denied as problem:
                self.send(403, str(problem))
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

    def fill(self, name, source):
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
            return (False, "compile failed: " + bytecode.lasterror())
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