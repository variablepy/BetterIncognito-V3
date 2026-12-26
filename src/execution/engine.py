import hashlib
import os
import time

from ..update.offsets import getoffsets

journalname = "carrierjournal.txt"
journalversion = "snap2"
journalparts = 11

prefixbytes = bytes.fromhex("527a104a5b3209e0")

_offs = getoffsets()
stateoffset = _offs.get("ModuleScript.State", 0x138)
containeroffset = _offs.get("ModuleScript.ByteCode", 0x120)
namefield = _offs.get("Instance.Name", 0x68)
triggerfield = _offs.get("Input.Trigger", 0x08)
menuisopenfield = _offs.get("ModuleScript.MenuIsOpen", 0x135)

containerbuffer = _offs.get("ByteCode.Buffer", 0x18)
containerlength = _offs.get("ByteCode.Length", 0x28)
containercapacity = _offs.get("ByteCode.Capacity", 0x30)
containerdigest = _offs.get("ByteCode.Digest", 0x00)

digestsize = 16
padbytes = 64
capacitymask = 0x0F
maxlength = 65536
settle = 0.02
verifyrounds = 3
verifywait = 0.03

idlestate = 0
loadedstate = 0xffffffff00000003
failedstate = 0xffffffff00000002
runningstate = 0x102
ranstates = (loadedstate, failedstate, runningstate, 0x3, 0x2)

carrierpaths = [
    ["CorePackages", "Packages", "_Index", "CollisionMatchers2D", "CollisionMatchers2D", "Jest"],
]

triggerpaths = [
    ["CoreGui", "RobloxGui", "Modules", "PlayerList", "PlayerListManager"],
]

discoverroots = [
    ["CoreGui", "RobloxGui", "Modules", "PlayerList"],
    ["CoreGui", "RobloxGui", "Modules", "TopBar"],
    ["CoreGui", "RobloxGui", "Modules", "InGameMenu"],
    ["CoreGui", "RobloxGui", "Modules", "Shell"],
    ["CoreGui", "RobloxGui", "Modules", "InGameChat"],
]

skiproots = (
    ["CorePackages"],
    ["CoreGui", "RobloxGui", "Modules", "Settings"],
)

skipnameprefixes = ()
skipcontaining = ("Packages", "Settings")

discoverdepth = 14

def journalpath():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), journalname)

burnname = "carrierburn.txt"

def burnpath():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), burnname)

def burnread():
    used = set()
    try:
        with open(burnpath(), "r", encoding="utf-8") as handle:
            for line in handle:
                fields = line.split()
                if len(fields) == 2:
                    used.add((int(fields[0]), int(fields[1], 16)))
    except (OSError, ValueError):
        return set()
    return used

def burnwrite(pid, node):
    try:
        with open(burnpath(), "a", encoding="utf-8") as handle:
            handle.write(str(pid) + " " + hex(node) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        return True
    except OSError:
        return False

def burnmark(pid, node):
    if not pid or not node:
        return False
    if (pid, node) in burnread():
        return False
    return burnwrite(pid, node)

def journalclear():
    target = journalpath()
    for path in (target, target + ".new"):
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass

def journalwrite(record):
    fields = [
        journalversion,
        str(record["pid"]),
        hex(record["node"]),
        hex(record["container"]),
        hex(record["buffer"]),
        hex(record["length"]),
        hex(record["capacity"]),
        hex(record["state"]),
        hex(record["triggerself"]),
        hex(record["remote"]),
        record["digest"].hex(),
    ]
    if len(fields) != journalparts:
        return False
    target = journalpath()
    temporary = target + ".new"
    try:
        with open(temporary, "w", encoding="utf-8") as handle:
            handle.write(" ".join(fields) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
        return True
    except OSError:
        try:
            if os.path.exists(temporary):
                os.remove(temporary)
        except OSError:
            pass
        return False

def journalread():
    target = journalpath()
    if not os.path.exists(target):
        return {}
    try:
        with open(target, "r", encoding="utf-8") as handle:
            line = handle.readline().strip()
    except OSError:
        return {}
    fields = line.split(" ")
    if len(fields) != journalparts or fields[0] != journalversion:
        return {}
    try:
        record = {
            "pid": int(fields[1]),
            "node": int(fields[2], 16),
            "container": int(fields[3], 16),
            "buffer": int(fields[4], 16),
            "length": int(fields[5], 16),
            "capacity": int(fields[6], 16),
            "state": int(fields[7], 16),
            "triggerself": int(fields[8], 16),
            "remote": int(fields[9], 16),
            "digest": bytes.fromhex(fields[10]),
        }
    except ValueError:
        return {}
    return record

def journalcheck(memorylayer, pid, node, container, record):
    if not record or not memorylayer or not pid:
        return False
    if record["pid"] != pid:
        return False
    if record["node"] != node or record["container"] != container:
        return False
    if len(record["digest"]) != digestsize:
        return False
    if record["length"] > maxlength:
        return False
    if record["capacity"] < record["length"]:
        return False
    if record["state"] not in (idlestate, loadedstate, runningstate, 0x3, 0x2):
        return False
    if not record["buffer"]:
        return False
    if len(memorylayer.readbytes(record["buffer"], len(prefixbytes))) != len(prefixbytes):
        return False
    if record["triggerself"] and len(memorylayer.readbytes(record["triggerself"], 8)) != 8:
        return False
    if len(memorylayer.readbytes(container + containerdigest, digestsize)) != digestsize:
        return False
    return True

class carrier:
    def __init__(self, memorylayer, offs, root):
        self.mem = memorylayer
        self.offs = offs
        self.root = root
        self.node = 0
        self.container = 0
        self.triggernode = 0
        self.remote = 0
        self.saved = {}
        self.path = []
        self.savedstate = 0

    def clear(self):
        self.node = 0
        self.container = 0
        self.triggernode = 0
        self.path = []

    def locate(self):
        self.node = 0
        self.container = 0
        self.path = []
        if not self.mem or not self.mem.valid():
            return False
        if not self.root or not self.root.addr:
            return False
        used = burnread()
        pid = self.mem.pid
        preferred = []
        fallback = []
        for path in carrierpaths:
            node = self.root.find(path)
            if not node or not node.addr:
                continue
            if (pid, node.addr) in used:
                fallback.append((node, list(path)))
            else:
                preferred.append((node, list(path)))
        candidates = preferred + fallback
        if not candidates:
            return self.discover(used)
        for node, path in candidates:
            container = self.mem.readptr(node.addr + containeroffset)
            if not container:
                continue
            if len(self.mem.readbytes(container + containerdigest, digestsize)) != digestsize:
                continue
            length = self.mem.readptr(container + containerlength)
            if length <= 0 or length > maxlength:
                continue
            self.node = node.addr
            self.container = container
            self.path = path
            self.savedstate = self.mem.readptr(node.addr + stateoffset)
            return True
        return self.discover(used)

    def protected(self, node):
        if not node or not node.addr:
            return True
        parts = []
        cursor = node
        depth = 0
        while cursor and cursor.addr and depth < 32:
            parts.append(cursor.name())
            cursor = cursor.parent()
            depth += 1
        lineage = ".".join(reversed([part for part in parts if part]))
        for path in carrierpaths:
            if all(part in parts for part in path):
                return False
        if "Jest" in parts:
            return False
        for root in skiproots:
            if root[0] in parts:
                return True
        for word in skipcontaining:
            if "." + word + "." in "." + lineage + ".":
                return True
        return False

    def discover(self, used):
        classes = ("ModuleScript", "CoreScript")
        spare = None
        for rootpath in discoverroots:
            service = self.root.find(rootpath)
            if not service or not service.addr:
                continue
            for node in service.descendants(discoverdepth):
                if node.classname() not in classes:
                    continue
                if node.name().startswith(skipnameprefixes):
                    continue
                if self.protected(node):
                    continue
                container = self.mem.readptr(node.addr + containeroffset)
                if not container:
                    continue
                if len(self.mem.readbytes(container + containerdigest, digestsize)) != digestsize:
                    continue
                if self.mem.readptr(node.addr + stateoffset) != idlestate:
                    continue
                length = self.mem.readptr(container + containerlength)
                capacity = self.mem.readptr(container + containercapacity)
                if length <= 0 or capacity != (length | capacitymask):
                    continue
                sample = self.mem.readbytes(self.mem.readptr(container + containerbuffer), len(prefixbytes))
                if sample != prefixbytes:
                    continue
                if (self.mem.pid, node.addr) in used:
                    if spare is None:
                        spare = (node, container, list(rootpath) + [node.name()])
                    continue
                self.node = node.addr
                self.container = container
                self.savedstate = idlestate
                self.path = list(rootpath) + [node.name()]
                return True
        if spare is None:
            return False
        node, container, path = spare
        self.node = node.addr
        self.container = container
        self.savedstate = idlestate
        self.path = path
        return True

    def locatetrigger(self):
        self.triggernode = 0
        if not self.mem or not self.mem.valid():
            return False
        if not self.root or not self.root.addr:
            return False
        for path in triggerpaths:
            node = self.root.find(path)
            if node and node.addr:
                self.triggernode = node.addr
                return True
        return False

    def triggertidy(self):
        if not self.triggernode or not self.mem or not self.mem.valid():
            return False
        current = self.mem.readptr(self.triggernode + triggerfield)
        if current == self.triggernode:
            return True
        return bool(self.mem.writeptr(self.triggernode + triggerfield, self.triggernode))

    def refresh(self):
        if not self.mem or not self.mem.valid():
            self.clear()
            return False
        located = self.locate()
        self.locatetrigger()
        return located

    def found(self):
        return self.refresh()

    def name(self):
        if not self.node:
            return ""
        container = self.mem.readptr(self.node + namefield)
        return self.mem.readstring(container) if container else ""

    def buffer(self):
        return self.mem.readptr(self.container + containerbuffer) if self.container else 0

    def length(self):
        return self.mem.readptr(self.container + containerlength) if self.container else 0

    def capacity(self):
        return self.mem.readptr(self.container + containercapacity) if self.container else 0

    def digest(self):
        if not self.container:
            return b""
        return self.mem.readbytes(self.container + containerdigest, digestsize)

    def state(self):
        return self.mem.readptr(self.node + stateoffset) if self.node else 0

    def healthcheck(self):
        report = {
            "ok": False,
            "reason": "",
            "node": 0,
            "container": 0,
            "length": 0,
            "capacity": 0,
            "state": 0,
            "buffer": 0,
            "prefix": False,
            "digest": False,
            "trigger": False,
            "path": [],
        }
        if not self.mem or not self.mem.valid():
            report["reason"] = "roblox is not attached"
            return report
        if not self.refresh():
            report["reason"] = "carrier module not found"
            return report
        report["node"] = self.node
        report["container"] = self.container
        report["path"] = list(self.path)
        report["length"] = self.length()
        report["capacity"] = self.capacity()
        report["state"] = self.state()
        report["buffer"] = self.buffer()
        sample = self.mem.readbytes(report["buffer"], len(prefixbytes)) if report["buffer"] else b""
        report["prefix"] = sample == prefixbytes
        report["digest"] = len(self.digest()) == digestsize
        report["trigger"] = bool(self.triggernode)
        report["burned"] = len([item for item in burnread() if item[0] == self.mem.pid])
        problems = []
        if report["length"] <= 0:
            problems.append("carrier length is " + str(report["length"]))
        if report["length"] > maxlength:
            problems.append("carrier length is out of range")
        if report["state"] not in (idlestate, loadedstate, failedstate, runningstate, 0x3, 0x2):
            problems.append("carrier state is " + hex(report["state"]))
        if report["capacity"] and report["capacity"] < report["length"]:
            problems.append("carrier capacity is smaller than its length")
        if not report["buffer"]:
            problems.append("carrier buffer is null")
        elif not sample:
            problems.append("carrier buffer is unreadable")
        if not report["digest"]:
            problems.append("carrier digest is unreadable")
        report["ok"] = not problems
        report["reason"] = "; ".join(problems)
        return report

    def snapshot(self):
        if not self.container or not self.node:
            return {"ok": False, "reason": "carrier is not located"}
        digest = self.mem.readbytes(self.container + containerdigest, digestsize)
        if len(digest) != digestsize:
            return {"ok": False, "reason": "could not read the carrier digest"}
        record = {
            "pid": self.mem.pid,
            "node": self.node,
            "container": self.container,
            "buffer": self.mem.readptr(self.container + containerbuffer),
            "length": self.mem.readptr(self.container + containerlength),
            "capacity": self.mem.readptr(self.container + containercapacity),
            "state": self.mem.readptr(self.node + stateoffset),
            "triggerself": self.mem.readptr(self.triggernode + triggerfield) if self.triggernode else 0,
            "remote": self.remote,
            "digest": digest,
        }
        if not record["buffer"]:
            return {"ok": False, "reason": "carrier buffer is null"}
        if record["length"] > maxlength:
            return {"ok": False, "reason": "carrier length is out of range"}
        if record["state"] not in (idlestate, loadedstate, runningstate, 0x3, 0x2):
            return {"ok": False, "reason": "carrier state is " + hex(record["state"])}
        if record["triggerself"] and record["triggerself"] == self.node:
            return {"ok": False, "reason": "trigger still points at the carrier, restore before snapshotting"}
        self.saved = record
        if not journalwrite(record):
            self.saved = {}
            return {"ok": False, "reason": "could not write the journal"}
        return {"ok": True, "reason": ""}

    def loadsaved(self):
        if not self.node or not self.container:
            if not self.refresh():
                return {"ok": False, "reason": "carrier module not found"}
        record = journalread()
        if not record:
            return {"ok": False, "reason": "no saved carrier state"}
        if not journalcheck(self.mem, self.mem.pid, self.node, self.container, record):
            journalclear()
            return {"ok": False, "reason": "saved carrier state is stale"}
        self.saved = dict(record)
        return {"ok": True, "reason": ""}

    def fire(self, blob, opentab=None):
        if not blob:
            return {"ok": False, "reason": "empty payload"}
        if self.saved or self.remote:
            return {"ok": False, "reason": "carrier is already armed, restore before firing again"}
        if not self.mem or not self.mem.valid():
            return {"ok": False, "reason": "roblox is not attached"}

        keepnode = self.node
        keepcontainer = self.container
        keeppath = list(self.path)
        keeptrigger = self.triggernode

        if keepnode and keepcontainer:
            self.triggernode = keeptrigger
            if not self.locatetrigger():
                return {"ok": False, "reason": "trigger module not found"}
        else:
            health = self.healthcheck()
            if not health["ok"]:
                return {"ok": False, "reason": health["reason"], "health": health}
            if not health["trigger"]:
                return {"ok": False, "reason": "trigger module not found", "health": health}

        if self.mem.readptr(self.node + stateoffset) not in (idlestate, loadedstate, failedstate, runningstate, 0x3, 0x2):
            return {"ok": False, "reason": "carrier state is " + hex(self.mem.readptr(self.node + stateoffset))}
        pending = self.loadsaved()
        if pending["ok"]:
            self.saved = {}
            return {"ok": False, "reason": "a previous run left the carrier armed, restore before firing again"}
        if not self.triggertidy():
            return {"ok": False, "reason": "could not reset the trigger module to point at itself"}
        snap = self.snapshot()
        if not snap["ok"]:
            return {"ok": False, "reason": snap["reason"]}
        self.saved["escape"] = bool(opentab)
        if not journalwrite(self.saved):
            self.saved = {}
            return {"ok": False, "reason": "could not write the journal"}

        digest = hashlib.blake2b(blob, digest_size=digestsize).digest()
        remote = self.mem.alloc(len(blob) + padbytes)
        if not remote:
            self.saved = {}
            journalclear()
            return {"ok": False, "reason": "allocation failed"}
        payload = blob + b"\x00" * padbytes
        if not self.mem.writebytes(remote, payload) or self.mem.readbytes(remote, len(blob)) != blob:
            self.mem.free(remote)
            self.saved = {}
            journalclear()
            return {"ok": False, "reason": "could not write the payload"}
        self.remote = remote
        self.saved["remote"] = remote
        if not journalwrite(self.saved):
            self.mem.free(remote)
            self.remote = 0
            self.saved = {}
            journalclear()
            return {"ok": False, "reason": "could not write the journal"}

        steps = [
            (self.container + containercapacity, len(blob) | capacitymask, "capacity"),
            (self.container + containerlength, len(blob), "length"),
            (self.container + containerbuffer, remote, "buffer"),
        ]
        for address, value, label in steps:
            if not self.mem.writeptr(address, value):
                return self.abandon("could not write the carrier " + label)
        if not self.mem.writebytes(self.container + containerdigest, digest):
            return self.abandon("could not write the carrier digest")
        if not self.mem.writeptr(self.node + stateoffset, idlestate):
            return self.abandon("could not reset the carrier state")
        if self.triggernode and not self.mem.writeptr(self.triggernode + triggerfield, self.node):
            return self.abandon("could not arm the trigger")

        time.sleep(settle)
        applied = self.buffer() == remote and self.length() == len(blob)
        applied = applied and self.digest() == digest and self.state() == idlestate
        if not applied:
            return self.abandon("the carrier did not accept the payload")
        return {
            "ok": True,
            "reason": "",
            "remote": remote,
            "size": len(blob),
            "digest": digest.hex(),
            "path": list(self.path),
        }

    def abandon(self, message):
        report = self.restore()
        reason = message
        if not report["ok"]:
            reason = message + "; restore failed: " + report["reason"]
        return {"ok": False, "reason": reason, "restored": report["ok"]}

    def triggerkey(self):
        return "escape"

    def pump(self, rounds=3, wait=0.35):
        from ..rbx import window

        if not self.mem or not self.mem.valid():
            return False
        handle = window.findwindow(self.mem.pid)
        if not handle:
            return False
        key = self.triggerkey()
        previous = window.getforegroundwindow()
        try:
            if previous != handle:
                window.foreground(handle)
                time.sleep(0.15)
            for step in range(rounds):
                if self.state() in ranstates:
                    return True
                if key == "escape":
                    window.pressescape()
                else:
                    window.presstab()
                for _ in range(15):
                    time.sleep(wait / 15)
                    if self.state() in ranstates:
                        return True
            return self.state() in ranstates
        finally:
            if previous and previous != handle:
                window.foreground(previous)

    def menuopen(self):
        guiservice = self.root.findchild("GuiService") if self.root else None
        if not guiservice or not guiservice.addr:
            return None
        value = self.mem.readbytes(guiservice.addr + menuisopenfield, 1)
        if not value:
            return None
        return value[0] != 0

    def closeui(self):
        from ..rbx import window

        if self.triggerkey() != "escape":
            return True
        if not self.mem or not self.mem.valid():
            return False
        handle = window.findwindow(self.mem.pid)
        if not handle:
            return False
        previous = window.getforegroundwindow()
        try:
            if previous != handle:
                window.foreground(handle)
                time.sleep(0.12)
            for attempt in range(4):
                state = self.menuopen()
                if state is False:
                    return True
                window.pressescape()
                for _ in range(10):
                    time.sleep(0.08)
                    if self.menuopen() is False:
                        return True
            return self.menuopen() is not True
        finally:
            if previous and previous != handle:
                window.foreground(previous)

    def restore(self):
        report = {
            "ok": False,
            "skipped": False,
            "capacity": False,
            "buffer": False,
            "length": False,
            "digest": False,
            "state": False,
            "trigger": False,
            "freed": False,
            "reason": "",
        }
        if not self.mem or not self.mem.valid():
            report["reason"] = "roblox is not attached"
            return report
        if not self.saved:
            pending = self.loadsaved()
            if not pending["ok"]:
                journalclear()
                report["ok"] = True
                report["skipped"] = True
                report["reason"] = pending["reason"]
                return report
        saved = self.saved
        self.node = saved["node"]
        self.container = saved["container"]
        self.locatetrigger()
        marker = self.mem.readbytes(self.container + containerdigest, digestsize)
        if len(marker) != digestsize:
            burnmark(self.mem.pid, self.node)
            report["reason"] = "carrier module not found"
            return report
        settled = False
        for attempt in range(verifyrounds):
            self.mem.writeptr(self.container + containercapacity, saved["capacity"])
            self.mem.writeptr(self.container + containerbuffer, saved["buffer"])
            self.mem.writeptr(self.container + containerlength, saved["length"])
            self.mem.writebytes(self.container + containerdigest, saved["digest"])
            self.mem.writeptr(self.node + stateoffset, saved["state"])
            if self.triggernode:
                self.mem.writeptr(self.triggernode + triggerfield, saved["triggerself"])
            report["capacity"] = self.capacity() == saved["capacity"]
            report["buffer"] = self.buffer() == saved["buffer"]
            report["length"] = self.length() == saved["length"]
            report["digest"] = self.digest() == saved["digest"]
            report["state"] = self.state() == saved["state"]
            if self.triggernode:
                report["trigger"] = self.mem.readptr(self.triggernode + triggerfield) == saved["triggerself"]
            else:
                report["trigger"] = not saved["triggerself"]
            settled = report["capacity"] and report["buffer"] and report["length"]
            settled = settled and report["digest"] and report["state"]
            settled = settled and (report["trigger"] or not self.triggernode)
            if settled:
                break
            time.sleep(verifywait)
        if not settled:
            burnmark(self.mem.pid, self.node)
            report["reason"] = "carrier fields did not return to the saved values"
            return report
        remote = self.remote or saved.get("remote", 0)
        if remote and remote != saved["buffer"] and self.mem.readbytes(remote, len(prefixbytes)) == prefixbytes:
            report["freed"] = bool(self.mem.free(remote))
        self.remote = 0
        self.saved = {}
        journalclear()
        report["ok"] = True
        report["reason"] = ""
        return report

    def recover(self):
        report = {"ok": True, "restored": False, "cleared": False, "reason": ""}
        if not self.mem or not self.mem.valid():
            report["ok"] = False
            report["reason"] = "roblox is not attached"
            return report
        record = journalread()
        if not record:
            journalclear()
            report["cleared"] = True
            report["reason"] = "no journal"
            return report
        if record["pid"] != self.mem.pid:
            journalclear()
            report["cleared"] = True
            report["reason"] = "journal belonged to another process"
            return report
        if not self.refresh():
            journalclear()
            report["cleared"] = True
            report["reason"] = "journal could not be validated"
            return report
        if not journalcheck(self.mem, self.mem.pid, self.node, self.container, record):
            journalclear()
            report["cleared"] = True
            report["reason"] = "journal was stale"
            return report
        self.saved = dict(record)
        result = self.restore()
        report["restored"] = result["ok"]
        report["cleared"] = result["ok"]
        if not result["ok"]:
            report["ok"] = False
            report["reason"] = result["reason"] or "could not restore the carrier"
            return report
        report["reason"] = "previous run was restored"
        return report
