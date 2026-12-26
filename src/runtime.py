import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .update.offsets import getoffsets
from .rbx.mem import memory
from .rbx.instance import instance
from .rbx.attach import attachment
from .execution import bytecode
from .execution.engine import carrier, ranstates, loadedstate, runningstate

processname = "RobloxPlayerBeta.exe"
homename = "LuaApp"

pumprounds = 3
pumpwait = 0.35

markerprefix = "bi_mrk_"
corruptneedle = "Jest: bytecode corrupted"
failneedle = "Requested module experienced an error"

listenerscript = """
local http = bi.rawgame:GetService("HttpService")
local coregui = bi.rawgame:GetService("CoreGui")

local serverurl = "http://127.0.0.1:SERVERPORT"
local generation = GENERATION

local holder = coregui:FindFirstChild("bihost")
if holder == nil then
	holder = Instance.new("Folder")
	holder.Name = "bihost"
	holder.Parent = coregui
end

local token = tostring(generation) .. "-" .. tostring(math.random(1000, 999999))

local beacon = holder:FindFirstChild("bigen")
if beacon == nil then
	beacon = Instance.new("StringValue")
	beacon.Name = "bigen"
	beacon.Parent = holder
end
beacon.Value = token

local alive = holder:FindFirstChild("bilive")
if alive == nil then
	alive = Instance.new("BoolValue")
	alive.Name = "bilive"
	alive.Parent = holder
end
alive.Value = true

local beat = holder:FindFirstChild("bibeat")
if beat == nil then
	beat = Instance.new("IntValue")
	beat.Name = "bibeat"
	beat.Parent = holder
end
beat.Value = 0

local function owns()
	local ok, mine = pcall(function()
		local host = coregui:FindFirstChild("bihost")
		if host == nil then
			return false
		end
		local mark = host:FindFirstChild("bigen")
		if mark == nil then
			return false
		end
		return mark.Value == token
	end)
	if not ok then
		return false
	end
	return mine == true
end

local slotnames = { "bslot1", "bslot2", "bslot3", "bslot4" }
local slots = {}
for index = 1, #slotnames do
	local found = holder:FindFirstChild(slotnames[index])
	if found == nil or found.ClassName ~= "ModuleScript" then
		if found ~= nil then
			pcall(function()
				found:Destroy()
			end)
		end
		found = Instance.new("ModuleScript")
		found.Name = slotnames[index]
		found.Parent = holder
	end
	slots[index] = found
end

local serial = 0
local retired = false
local failures = 0

task.spawn(function()
	while not retired and owns() do
		serial = serial + 1
		beat.Value = serial
		local index = ((serial - 1) % #slots) + 1
		local body, status = bi.httpPost("/ls?c=" .. slotnames[index] .. "&g=" .. tostring(generation), "", 5)
		if status == 409 then
			retired = true
		elseif status == 200 then
			failures = 0
			local ok, chunk = pcall(require, slots[index])
			if ok and type(chunk) == "function" then
				pcall(setfenv, chunk, getfenv(0))
				task.spawn(pcall, chunk)
			end
		elseif status == nil or status == 0 then
			failures = failures + 1
			if failures >= 25 then
				retired = true
			else
				task.wait(0.1)
			end
		elseif status >= 500 then
			task.wait(0.1)
		else
			failures = 0
		end
	end
	if owns() then
		alive.Value = false
	end
end)
"""

class runtime:
    def __init__(self, root=None):
        self.base = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.logs = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "logs")
        self.error = ""
        self.runner = None
        self.probe = None
        self.bypass = None
        self.previous = None
        self.mem_holder = None

    def markerpath(self):
        return os.path.join(self.base, "src", "environment", "utils", "marker.luau")

    def environmentdir(self):
        return os.path.join(self.base, "src", "environment")

    def loadmarker(self, tag):
        target = self.markerpath()
        if not os.path.isfile(target):
            return ""
        with open(target, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        return text.replace("TAGVALUE", '"' + tag + '"')

    def readluau(self, target):
        if not os.path.isfile(target):
            return ""
        with open(target, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        depth = 0
        kept = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped == "return exported" and depth == 0:
                continue
            kept.append(line)
            depth += stripped.count("function")
            depth -= stripped.count("end")
            if depth < 0:
                depth = 0
        return "\n".join(kept)

    def collect(self, folder):
        target = os.path.join(self.environmentdir(), folder)
        if not os.path.isdir(target):
            return []
        names = sorted(
            name for name in os.listdir(target)
            if name.endswith(".luau") and name != "marker.luau"
        )
        return [os.path.join(target, name) for name in names]

    def environmentfiles(self):
        root = self.environmentdir()
        ordered = [os.path.join(root, "loader.luau")]
        ordered.extend(self.collect("utils"))
        ordered.extend(self.collect("modules"))
        return [path for path in ordered if os.path.isfile(path)]

    def epilogue(self):
        return (
            "\nbi.gameenv = bi.buildgameenv()\n\nbi.finish()\n"
            "\nif type(bi.installgameproxy) == \"function\" then\n\tpcall(bi.installgameproxy)\nend\n"
        )

    def loadenvironment(self, portnumber=None):
        if not os.path.isfile(os.path.join(self.environmentdir(), "loader.luau")):
            return ""
        from . import bridge

        portvalue = str(portnumber or bridge.port)
        parts = []
        for path in self.environmentfiles():
            text = self.readluau(path)
            if text.strip():
                parts.append(text.replace("BRIDGEPORT", portvalue))
        parts.append(self.epilogue())
        return "\n".join(parts)

    def newestlog(self):
        if not os.path.isdir(self.logs):
            return None
        newest = None
        best = 0
        for entry in os.listdir(self.logs):
            if entry.endswith(".log"):
                path = os.path.join(self.logs, entry)
                stamp = os.path.getmtime(path)
                if stamp > best:
                    best = stamp
                    newest = path
        return newest

    def count(self, path, needle):
        if not path:
            return 0
        total = 0
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if needle in line:
                    total += 1
        return total

    def findmarkers(self, root, tag):
        wanted = markerprefix + tag
        for hostname in ("CoreGui", "Workspace"):
            host = root.findchild(hostname)
            if not host or not host.addr:
                continue
            for child in host.children():
                if child.name() == wanted:
                    return True
        return False

    def completionflag(self, root):
        value_off = getoffsets().get("Misc.Value")
        for hostname in ("CoreGui", "Workspace"):
            host = root.findchild(hostname)
            if not host or not host.addr:
                continue
            for child in host.children():
                if child.name() == "zzuncflag":
                    if not self.mem_holder:
                        return ""
                    return self.mem_holder.readstring(child.addr + value_off)
        return None

    def awaitcompletion(self, root, deadline=300.0):
        holder = getattr(self, "mem_holder", None)
        if holder is None:
            return False
        start = time.time()
        while time.time() - start < deadline:
            value = self.completionflag(root)
            if value is None:
                return False
            if value.startswith("done"):
                return True
            time.sleep(0.25)
        return False

    def findscriptcontext(self, root):
        for child in root.children():
            name = child.name()
            if name and name.replace(" ", "").lower() == "scriptcontext":
                return child
        return None

    def processpresent(self):
        return memory().findprocessid(processname)

    def connect(self):
        probe = memory()
        pid = probe.findprocessid(processname)
        if not pid:
            return (None, "Roblox is not running. Open Roblox and join a game first.")
        if not probe.attach(processname, writable=True):
            return (None, "Couldn't access Roblox. Restart Roblox and try again as administrator.")
        return (probe, "")

    def loaded(self, probe, offs, root):
        flagoffset = offs.get("DataModel.GameLoaded")
        if flagoffset:
            flag = probe.readbytes(root.addr + flagoffset, 1)
            if flag and flag != b"\x00":
                return True
        return bool(root.findchild("Players")) and bool(root.findchild("Workspace"))

    def attachroot(self, probe):
        offs = getoffsets()
        layer = attachment(offs)
        layer.mem = probe
        address = layer.resolvedatamodel()
        if not address:
            return (None, 0, "Roblox isn't ready yet. Wait a moment and try again.")
        root = instance(probe, offs, address)
        title = root.name()
        if not title:
            return (None, 0, "Roblox isn't ready yet. Wait a moment and try again.")
        if title == homename:
            return (None, 0, "You're still on the Roblox home screen. Join a game first.")
        if not self.loaded(probe, offs, root):
            return (None, 0, "The game is still loading. Wait until you can see the world, then try again.")
        return (root, offs, "")

    def enablebypass(self, probe, root, value=1):
        context = self.findscriptcontext(root)
        if not context or not context.addr:
            return (None, None)
        bypass_off = getoffsets().get("ScriptContext.RequireBypass")
        address = context.addr + bypass_off
        previous = probe.readuint8(address)
        probe.writeuint8(address, value)
        return (address, previous)

    def fire(self, source, tag, show=True, opentab=False):
        reused_handle = False
        if self.runner is not None and getattr(self.runner, "running", False) and self.runner.usable():
            probe = self.runner.mem
            root = self.runner.root
            offs = self.runner.offs
            reused_handle = True
        else:
            probe, problem = self.connect()
            if probe is None:
                return (False, problem)
            root, offs, problem = self.attachroot(probe)
            if root is None:
                probe.detach()
                return (False, problem)
        self.mem_holder = probe
        try:

            engine = carrier(probe, offs, root)
            recovered = engine.recover()
            if not recovered["ok"]:
                return (False, "Roblox's script engine is stuck from an earlier run. Restart Roblox and try again.")
            health = engine.healthcheck()
            if not health["ok"]:
                return (False, self.explain(health))

            raw = bytecode.compile(source, 0, 1)
            if not raw:
                return (False, "Couldn't compile your script. Check the Lua syntax and try again.")
            valid, reason = bytecode.verify_bytecode(raw)
            if not valid:
                return (False, "Your script produced invalid bytecode. Try simplifying it and try again.")
            blob = bytecode.buildblob(raw)
            if not blob:
                return (False, "Couldn't prepare your script for execution. Restart Roblox and try again.")

            logpath = self.newestlog()
            before = self.count(logpath, failneedle)
            beforecorrupt = self.count(logpath, corruptneedle)

            state = 0
            fired = False
            failure = ""
            restored = False
            restorereason = ""
            try:
                shot = engine.fire(blob, opentab=opentab)
                if not shot["ok"]:
                    failure = shot["reason"]
                else:
                    fired = True
                    engine.pump(rounds=pumprounds, wait=pumpwait)
                    state = engine.state()
                    if state in ranstates and "zzuncflag" in source:
                        self.awaitcompletion(root)
            except Exception as issue:
                failure = "engine raised " + type(issue).__name__ + ": " + str(issue)
            finally:
                try:
                    engine.closeui()
                except Exception:
                    pass
                try:
                    report = engine.restore()
                    restored = report["ok"]
                    restorereason = report["reason"]
                except Exception as issue:
                    restored = False
                    restorereason = "restore raised " + type(issue).__name__ + ": " + str(issue)

            if not fired:
                if not restored and restorereason:
                    return (False, "Couldn't run your script and Roblox's script engine couldn't be restored. Restart Roblox and try again.")
                return (False, failure)

            if not restored:
                return (False, "Your script may have run, but Roblox's script engine couldn't be restored. Restart Roblox and try again.")

            hit = bool(self.findmarkers(root, tag))
            after = self.count(logpath, failneedle)
            aftercorrupt = self.count(logpath, corruptneedle)

            detail = {
                "state": state,
                "restored": restored,
                "marker": hit,
                "corruption": aftercorrupt - beforecorrupt,
                "failures": after - before,
                "size": len(blob),
                "via": "carrier",
            }

            if show:
                print("state      ", hex(state))
                print("restored   ", restored)
                if restorereason:
                    print("restore say", restorereason)
                print("marker     ", "found" if hit else "missing")
                print("corruption ", detail["corruption"])
                print("failures   ", detail["failures"])
                print("payload    ", detail["size"])

            if hit:
                return (True, detail)
            if state in (loadedstate, runningstate, 0x3):
                return (True, detail)
            return (False, "Your script was delivered but didn't run. Check it for errors and try again.")

        finally:
            self.mem_holder = None
            if not reused_handle:
                probe.detach()

    def explain(self, health):
        state = health.get("state", 0)
        length = health.get("length", 0)
        reason = health.get("reason", "") or ""
        if "not found" in reason:
            return "This Roblox client can't be attached to right now. Restart Roblox and try again."
        if state not in (0, 0xFFFFFFFF00000003, 0xFFFFFFFF00000002, 0x102, 0x3, 0x2):
            return "Roblox's script engine is busy from an earlier run. Restart Roblox and try again."
        if length <= 0 or length > 65536:
            return "Roblox's script engine isn't ready. Restart Roblox and try again."
        return "Roblox's script engine isn't ready. Restart Roblox and try again."

    def run(self, source, show=True):
        if not self.runviaexists():
            ok, detail = self.inject(show=False)
            if not ok:
                return (False, detail)
        return self.runvialistener(source, show=show)

    def runviaexists(self):
        from . import bridge

        runner = bridge.listener.get("runner")
        if runner is None or not bridge.listener.get("active"):
            return False
        if not getattr(runner, "running", False):
            return False
        if not runner.usable():
            return False
        return bool(runner.holderaddr())

    def runvialistener(self, source, show=False):
        from . import bridge

        ticket = bridge.queue.offer(source)
        if not ticket.done.wait(6.0):
            return (False, "The listener is busy. Try again.")
        if not ticket.ok:
            return (False, ticket.message or "The listener couldn't run your script.")
        if show:
            print("via        listener")
            print("queued     " + str(len(source)) + " bytes")
        return (True, {
            "via": "listener",
            "queued": len(source),
            "marker": True,
            "restored": True,
            "corruption": 0,
            "failures": 0,
            "size": len(source),
        })

    def inject(self, show=True, force=False):
        if self.runner is not None and not getattr(self.runner, "running", False):
            self.runner = None
            self.probe = None
            self.bypass = None
            self.previous = None
        bridgeok, bridgereport = self.startbridge()
        if not bridgeok:
            return (False, str(bridgereport) or "Couldn't start the local bridge. Restart Roblox and try again.")

        existing = False if force else self.existinglistener(show=False)
        if existing:
            from . import bridge

            started, startreport = self.pokelistener(bridgereport["port"], show=False)
            report = {
                "pool": True,
                "poolreport": "",
                "bridge": True,
                "bridgereport": bridgereport,
                "listener": started,
                "listenerreport": startreport if not started else "",
                "reused": True,
            }
            if show:
                print("bridge     ", "listening on 127.0.0.1:%d" % bridgereport["port"])
                print("listener   ", "reused" if started else "failed: " + str(startreport))
            return (True, report)

        environment = self.loadenvironment(bridgereport["port"])
        if not environment:
            return (False, "A required BetterIncognito file is missing. Verify the installation and try again.")
        tag = "%d" % int(time.time() * 1000)
        marker = self.loadmarker(tag)
        if not marker:
            return (False, "A required BetterIncognito file is missing. Verify the installation and try again.")

        from . import bridge as bridgemod

        bridgemod.listener["generation"] = bridgemod.listener.get("generation", 0) + 1
        generation = bridgemod.listener["generation"]
        boot = listenerscript.replace("SERVERPORT", str(bridgereport["port"]))
        boot = boot.replace("GENERATION", str(generation))

        payload = environment + "\n" + marker + "\ndo\n" + boot + "\nend\n"
        payload += "\nreturn {HideTemp=print,GetIsModal=print}\n"
        ok, detail = self.fire(payload, tag, show, opentab=True)
        if not ok:
            return (False, detail)

        bridgemod.listener["active"] = True
        bridgemod.listener["port"] = bridgereport["port"]

        report = {
            "pool": True,
            "poolreport": "",
            "bridge": True,
            "bridgereport": bridgereport,
            "listener": True,
            "listenerreport": "",
            "reused": False,
            "generation": generation,
        }
        if show:
            print("bridge     ", "listening on 127.0.0.1:%d" % bridgereport["port"])
            print("workspace  ", bridgereport["workspace"])
            print("listener   ", "running (generation %d)" % generation)
        return (True, report)

    def existinglistener(self, show=False):
        from . import bridge

        runner = bridge.listener.get("runner")
        if runner is None:
            return False
        if not runner.usable():
            return False
        node = runner.holder()
        if node is None or not getattr(node, "addr", 0):
            return False
        alive = node.findchild("bilive")
        if alive is None or not alive.addr:
            return False
        generation = bridge.listener.get("generation", 0)
        if generation <= 0:
            return False
        value_off = (runner.offs or getoffsets()).get("Misc.Value")
        mark = node.findchild("bigen")
        if mark is None or not mark.addr:
            return False
        current = runner.mem.readstring(mark.addr + value_off)
        if not current or not current.startswith(f"{generation}-"):
            return False
        return bool(runner.mem.readuint8(alive.addr + value_off))

    def pokelistener(self, portnumber, show=False):
        from . import bridge

        bridge.listener["active"] = True
        bridge.listener["port"] = portnumber
        if show:
            print("listener   ", "reusing the running loop on 127.0.0.1:%d" % portnumber)
        return (True, {"port": portnumber, "reused": True})

    def startbridge(self):
        from . import bridge

        if self.runner is not None:
            runner_pid = getattr(getattr(self.runner, "mem", None), "pid", 0)
            probe_pid = getattr(getattr(self, "probe", None), "pid", 0)
            if not getattr(self.runner, "running", False) or (probe_pid and runner_pid != probe_pid):
                try:
                    self.runner.stop()
                except Exception:
                    pass
                self.runner = None
                self.probe = None
                self.bypass = None
                self.previous = None
        if self.runner is not None and self.runner.running:
            bridge.listener["runner"] = self.runner
            return (True, {"already": True, "port": bridge.port})

        probe, problem = self.connect()
        if probe is None:
            return (False, problem)
        root, offs, problem = self.attachroot(probe)
        if root is None:
            probe.detach()
            return (False, problem)

        address, previous = self.enablebypass(probe, root)
        runner = bridge.bridge(probe, root, offs)
        listened, served = runner.start()
        if not served:
            runner.stop()
            probe.detach()
            return (False, "Couldn't start the local bridge. Restart Roblox and try again.")
        if not listened:
            runner.stop()
            probe.detach()
            return (False, runner.error or "Couldn't start the local bridge. Restart Roblox and try again.")

        self.runner = runner
        self.probe = probe
        self.bypass = address
        self.previous = previous
        return (True, {
            "port": bridge.port,
            "listening": listened,
            "service": served,
            "workspace": bridge.vault.root,
        })

    def stopbridge(self):
        if self.runner is not None:
            self.runner.stop()
            self.runner = None
        if self.bypass is not None and self.previous is not None and self.probe is not None:
            try:
                self.probe.writeuint8(self.bypass, self.previous)
            except Exception:
                pass
        if self.probe is not None:
            try:
                self.probe.detach()
            except Exception:
                pass
        self.probe = None
        self.bypass = None
        self.previous = None