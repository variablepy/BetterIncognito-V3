import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .update.offsets import CLIENT_VERSION, getoffsets
from .rbx.mem import memory
from .rbx.instance import instance
from .rbx.attach import attachment
from .execution import bytecode
from .execution.engine import carrier, ranstates, loadedstate, runningstate

processname = "RobloxPlayerBeta.exe"
homename = "LuaApp"

pumprounds = 3
pumpwait = 0.35

markerprefix = "exec_mark_"
corruptneedle = "Jest: bytecode corrupted"
failneedle = "Requested module experienced an error"

listenerscript = """

local serverurl = "http://127.0.0.1:SERVERPORT"
local generation = GENERATION
local newinstance = env.rawnewinstance or Instance.new

local holder = env.hostfolder()
if holder == nil then
	holder = env.rs.CoreGui
end

local token = tostring(generation) .. "-" .. tostring(math.random(1000, 999999))

local beacon = holder:FindFirstChild("bigen")
if beacon == nil then
	beacon = newinstance("StringValue")
	beacon.Name = "bigen"
	beacon.Parent = holder
end
beacon.Value = token

local alive = holder:FindFirstChild("bilive")
if alive == nil then
	alive = newinstance("BoolValue")
	alive.Name = "bilive"
	alive.Parent = holder
end
alive.Value = true

local beat = holder:FindFirstChild("bibeat")
if beat == nil then
	beat = newinstance("IntValue")
	beat.Name = "bibeat"
	beat.Parent = holder
end
beat.Value = 0

local function owns()
	local ok, mine = pcall(function()
		local host = env.rs.CoreGui:FindFirstChild("bihost")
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
		found = newinstance("ModuleScript")
		found.Name = slotnames[index]
		found.Parent = holder
	end
	slots[index] = found
end

local serial = 0
local retired = false
local failures = 0

local pendinglogs = {}
local loghead = 1
local logcount = 0
local loglimit = 600
local logconnection = nil

local function logkind(messageType)
	local ok, name = pcall(function()
		return messageType.Name
	end)
	if not ok then
		return "output"
	end
	if name == "MessageError" then
		return "error"
	elseif name == "MessageWarning" then
		return "warning"
	elseif name == "MessageInfo" then
		return "info"
	end
	return "output"
end

local function queuelog(message, messageType)
	if retired or not owns() then
		return
	end
	local text = tostring(message)
	if text == "" then
		return
	end
	if #text > 4000 then
		text = string.sub(text, 1, 4000) .. "..."
	end
	if logcount >= loglimit then
		pendinglogs[loghead] = nil
		loghead = (loghead % loglimit) + 1
		logcount -= 1
	end
	local tail = ((loghead + logcount - 1) % loglimit) + 1
	pendinglogs[tail] = { text = text, kind = logkind(messageType) }
	logcount += 1
end

pcall(function()
	local okhist, history = pcall(function()
		return env.rs.LogService:GetLogHistory()
	end)
	if okhist and type(history) == "table" then
		local first = math.max(1, #history - 249)
		for index = first, #history do
			local entry = history[index]
			if type(entry) == "table" and entry.message ~= nil then
				queuelog(entry.message, entry.messageType)
			end
		end
	end
	local okconnect, connection = pcall(function()
		return env.rs.LogService.MessageOut:Connect(function(message, messageType)
			if retired or not owns() then
				if logconnection ~= nil then
					pcall(function()
						logconnection:Disconnect()
					end)
					logconnection = nil
				end
				return
			end
			queuelog(message, messageType)
		end)
	end)
	if okconnect then
		logconnection = connection
	end
end)

local function flushlogs()
	if logcount == 0 then
		return
	end
	local count = math.min(logcount, 100)
	local batch = table.create(count)
	for index = 1, count do
		batch[index] = pendinglogs[loghead]
		pendinglogs[loghead] = nil
		loghead = (loghead % loglimit) + 1
		logcount -= 1
	end
	local sent = pcall(env.bridgePost, "consolelogs", { entries = batch }, 1.5)
	if not sent then
		local keepCount = math.min(logcount, loglimit - count)
		local kept = table.create(keepCount)
		for index = 1, keepCount do
			kept[index] = pendinglogs[loghead]
			loghead = (loghead % loglimit) + 1
		end
		local fresh = {}
		for index = 1, count do
			fresh[index] = batch[index]
		end
		for index = 1, keepCount do
			fresh[count + index] = kept[index]
		end
		pendinglogs = fresh
		loghead = 1
		logcount = count + keepCount
	end
end

task.spawn(function()
	while not retired and owns() do
		if logcount > 0 then
			pcall(flushlogs)
		end
		task.wait(0.15)
	end
	if logconnection ~= nil then
		pcall(function()
			logconnection:Disconnect()
		end)
		logconnection = nil
	end
end)

task.spawn(function()
	while not retired and owns() do
		serial = serial + 1
		beat.Value = serial
		local index = ((serial - 1) % #slots) + 1
		local body, status = env.httpPost("/ls?c=" .. slotnames[index] .. "&g=" .. tostring(generation), "", 5)
		if status == 409 then
			retired = true
		elseif status == 200 then
			failures = 0
			local ok, chunk = pcall(env.rawrequire, env.unwrap(slots[index]))
			if ok and type(chunk) == "function" then
				pcall(setfenv, chunk, getfenv(0))
				task.spawn(function()
					local ran, problem = pcall(chunk)
					if not ran then
						warn(tostring(problem))
					end
				end)
			elseif not ok then
				warn(tostring(chunk))
			end
		elseif type(status) ~= "number" or status == 0 then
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
	if logconnection ~= nil then
		pcall(function()
			logconnection:Disconnect()
		end)
		logconnection = nil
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
        self._inject_lock = threading.Lock()
        self._watch_lock = threading.Lock()
        self._watch_stop = threading.Event()
        self._watch_thread = None
        self._last_dm = 0
        self._injected_dm = 0
        self._state = "idle"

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
            "\nenv.gameenv = env.buildgameenv()\n\nenv.finish()\n"
            "\nassert(type(env.installgameproxy) == \"function\", \"Security proxy installer missing\")\n"
            "assert(env.installgameproxy() ~= nil, \"Security proxy installation failed\")\n"
        )

    def loadenvironment(self, portnumber=None, token=None):
        if not os.path.isfile(os.path.join(self.environmentdir(), "loader.luau")):
            return ""
        from . import bridge

        portvalue = str(portnumber or bridge.port)
        tokenvalue = str(token or "unused")
        parts = []
        for path in self.environmentfiles():
            text = self.readluau(path)
            if text.strip():
                parts.append(text.replace("BRIDGEPORT", portvalue).replace("BRIDGETOKEN", tokenvalue))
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

    def datamodelinfo(self, probe, offs=None):
        offs = offs or getoffsets()
        layer = attachment(offs)
        layer.mem = probe
        address = layer.resolvedatamodel()
        if not address:
            return (0, None, 0, False)
        root = instance(probe, offs, address)
        place_off = offs.get("DataModel.PlaceId")
        if place_off:
            place_id = layer.placeid(address)
            in_menu = place_id == 0
        else:
            place_id = 0
            in_menu = (root.name() == homename)
        return (address, root, place_id, in_menu)

    def datamodelready(self, probe, offs, root):
        if not root or not root.addr:
            return False
        if not self.loaded(probe, offs, root):
            return False
        if not self.findscriptcontext(root):
            return False
        if not root.findchild("CoreGui"):
            return False
        players = root.findchild("Players")
        if not players or not players.childcount():
            return False
        return True

    def attached(self):
        if self.runner is None or not getattr(self.runner, "running", False):
            return False
        if self.probe is None or not self.probe.valid():
            return False
        base = getattr(self.probe, "base", 0) or 0
        if base and not self.probe.readbytes(base, 2):
            return False
        if self._state in ("menu", "loading", "teleporting"):
            return True
        return bool(self.runner.holderaddr())

    def attachroot(self, probe):
        offs = getoffsets()
        address, root, _, in_menu = self.datamodelinfo(probe, offs)
        if not address or root is None:
            return (None, 0, "Roblox isn't ready yet. Wait a moment and try again.")
        if in_menu:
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
            if self._state in ("menu", "loading", "teleporting"):
                return (False, "Roblox is in the menu or loading a game. Wait until you are in-game.")
            return (False, "Not attached. Click Attach first.")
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

    def _inject_into(self, root, portnumber, show=False, force=False):
        with self._inject_lock:
            if not force and self._injected_dm == root.addr and self.existinglistener(show=False):
                return (True, {"generation": 0, "reused": True})
            from . import bridge as bridgemod

            token = os.urandom(24).hex()
            environment = self.loadenvironment(portnumber, token)
            if not environment:
                return (False, "A required BetterIncognito file is missing. Verify the installation and try again.")
            tag = "%d" % int(time.time() * 1000)
            marker = self.loadmarker(tag)
            if not marker:
                return (False, "A required BetterIncognito file is missing. Verify the installation and try again.")

            bridgemod.listener["generation"] = bridgemod.listener.get("generation", 0) + 1
            bridgemod.listener["token"] = token
            generation = bridgemod.listener["generation"]
            boot = listenerscript.replace("SERVERPORT", str(portnumber))
            boot = boot.replace("GENERATION", str(generation))

            payload = environment + "\n" + marker + "\ndo\n" + boot + "\nend\n"
            payload += "\nreturn {HideTemp=print,GetIsModal=print}\n"
            ok, detail = self.fire(payload, tag, show, opentab=True)
            if not ok:
                bridgemod.listener["token"] = ""
                return (False, detail)

            bridgemod.listener["active"] = True
            bridgemod.listener["port"] = portnumber
            self._injected_dm = root.addr
            self._state = "ready"

            for queued in bridgemod.drain_teleport_queue():
                self.runvialistener(queued, show=False)

            return (True, {"generation": generation, "detail": detail})

    def _start_watchdog(self):
        with self._watch_lock:
            if self._watch_thread is not None and self._watch_thread.is_alive():
                return
            self._watch_stop.clear()
            self._watch_thread = threading.Thread(target=self._watch_loop, daemon=True)
            self._watch_thread.start()

    def _stop_watchdog(self):
        self._watch_stop.set()
        thread = self._watch_thread
        if thread is not None and thread is not threading.current_thread() and thread.is_alive():
            thread.join(timeout=1.0)
        self._watch_thread = None

    def _watch_loop(self):
        from . import bridge as bridgemod

        while not self._watch_stop.is_set():
            probe = self.probe
            runner = self.runner
            if probe is None or runner is None or not getattr(runner, "running", False):
                break
            base = getattr(probe, "base", 0) or 0
            if not probe.valid() or (base and not probe.readbytes(base, 2)):
                self.stopbridge()
                break

            offs = runner.offs or getoffsets()
            dm_addr, candidate, _, in_menu = self.datamodelinfo(probe, offs)

            if dm_addr != self._last_dm:
                bridgemod.listener["generation"] = bridgemod.listener.get("generation", 0) + 1
                bridgemod.listener["active"] = False
                bridgemod.queue.flush("Teleporting to a new server...")
                self.bypass = None
                self.previous = None
                self._injected_dm = 0
                runner.root = None
                runner.service = None
                self._last_dm = dm_addr
                if dm_addr and not in_menu:
                    self._state = "teleporting"

            if not dm_addr or in_menu:
                self._state = "menu"
                self._watch_stop.wait(0.2)
                continue

            if self._injected_dm == dm_addr and self.existinglistener(show=False):
                self._state = "ready"
                self._watch_stop.wait(0.2)
                continue

            if not self.datamodelready(probe, offs, candidate):
                self._state = "loading"
                self._watch_stop.wait(0.2)
                continue

            self._state = "loading"
            if self._watch_stop.wait(0.35):
                break

            latest_addr, latest_root, _, latest_menu = self.datamodelinfo(probe, offs)
            if latest_addr != dm_addr or latest_menu or not self.datamodelready(probe, offs, latest_root):
                continue

            runner.root = latest_root
            runner.startservice()
            self.bypass, self.previous = self.enablebypass(probe, latest_root)
            ok, _ = self._inject_into(latest_root, bridgemod.port, show=False)
            if not ok:
                self._watch_stop.wait(0.5)
                continue

            self._watch_stop.wait(0.2)

    def inject(self, show=True, force=False):
        if self.runner is not None and not getattr(self.runner, "running", False):
            self.runner = None
            self.probe = None
            self.bypass = None
            self.previous = None
        bridgeok, bridgereport = self.startbridge()
        if not bridgeok:
            return (False, str(bridgereport) or "Couldn't start the local bridge. Restart Roblox and try again.")

        if self._state in ("menu", "loading", "teleporting"):
            if show:
                print("bridge     ", "listening on 127.0.0.1:%d" % bridgereport["port"])
                print("listener   ", "waiting for a game (%s)" % self._state)
            return (True, {
                "pool": True,
                "poolreport": "",
                "bridge": True,
                "bridgereport": bridgereport,
                "listener": False,
                "listenerreport": "",
                "reused": False,
                "waiting": True,
                "in_menu": self._state == "menu",
            })

        existing = False if force else self.existinglistener(show=False)
        if existing:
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

        if self.runner is None or self.runner.root is None:
            return (False, "Roblox isn't ready yet. Wait a moment and try again.")

        ok, result = self._inject_into(self.runner.root, bridgereport["port"], show=show, force=force)
        if not ok:
            return (False, result)

        generation = result["generation"]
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

        if not bridge.listener.get("token"):
            return False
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

        offs = getoffsets()
        for event in ("MouseClick", "RightMouseClick", "MouseHoverEnter", "MouseHoverLeave"):
            name = "Fire" + event
            if offs.get("ClickDetector." + name) <= 0:
                return (False, f"missing ClickDetector.{name} for {CLIENT_VERSION}")
        if offs.get("ProximityPrompt.Fire") <= 0:
            return (False, f"missing ProximityPrompt.Fire for {CLIENT_VERSION}")
        if offs.get("Instance.ReportTouch") <= 0:
            return (False, f"missing Instance.ReportTouch for {CLIENT_VERSION}")
        if offs.get("Instance.Primitive") <= 0 or offs.get("Instance.PrimitiveWorld") <= 0:
            return (False, f"missing Instance physics offsets for {CLIENT_VERSION}")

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
        offs = getoffsets()
        dm_addr, root, _, in_menu = self.datamodelinfo(probe, offs)
        if not dm_addr or root is None:
            probe.detach()
            return (False, "Roblox isn't ready yet. Wait a moment and try again.")

        ready_game = (not in_menu) and self.datamodelready(probe, offs, root)
        address, previous = (self.enablebypass(probe, root) if ready_game else (None, None))
        runner = bridge.bridge(probe, root if ready_game else None, offs)
        listened, served = runner.start()
        if not served and ready_game:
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
        self._last_dm = dm_addr
        self._injected_dm = 0
        self._state = "menu" if in_menu else ("ready" if ready_game else "loading")
        self._start_watchdog()
        return (True, {
            "port": bridge.port,
            "listening": listened,
            "service": served,
            "workspace": bridge.vault.root,
        })

    def stopbridge(self):
        self._stop_watchdog()
        self._last_dm = 0
        self._injected_dm = 0
        self._state = "idle"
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
