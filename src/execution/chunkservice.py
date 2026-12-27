import json
import math
import threading
import time

from . import chunkpool
from ..rbx import luastate, nativecall
from ..rbx.instance import instance
from ..update.offsets import getoffsets

requestslot = "request"
seqslot = "seq"
ackslot = "ack"
indexslot = "index"
opslot = "op"
argslot = "arg"
resultslot = "result"
valuefield = 160

class service:
    def __init__(self, mem, root, offs, interval=0.02):
        self.mem = mem
        self.root = root
        self.offs = offs
        self.interval = interval
        self.running = False
        self.thread = None
        self.served = 0
        self.error = ""
        self.pool = chunkpool.pool(mem, root)
        self.lastsource = ""
        self.lastindex = 0
        self.handled = 0
        self.vault = None
        self.fscalls = 0

    def holder(self):
        node = self.root
        for name in chunkpool.holderpath:
            if not node or not node.addr:
                return None
            node = node.findchild(name)
            if not node or not node.addr:
                return None
        return node

    def child(self, name):
        holder = self.holder()
        if not holder:
            return None
        found = holder.findchild(name)
        if found and found.addr:
            return found
        return None

    def readstring(self, node):
        offs = self.offs or getoffsets()
        valuefield = offs.get("Misc.Value")
        lengthfield = offs.get("Misc.StringLength")
        base = node.addr + valuefield
        pointer = self.mem.readptr(base)
        length = self.mem.readint(base + lengthfield)
        if not length or length <= 0 or length > 65536:
            return ""
        if length < lengthfield:
            block = self.mem.readbytes(base, length)
            return block[:length].decode("utf-8", "replace") if block else ""
        if not pointer:
            return ""
        block = self.mem.readbytes(pointer, length)
        return block.decode("utf-8", "replace") if block else ""

    def readint(self, node):
        offs = self.offs or getoffsets()
        return self.mem.readint(node.addr + offs.get("Misc.Value"))

    def writeint(self, node, value):
        offs = self.offs or getoffsets()
        return self.mem.writeint(node.addr + offs.get("Misc.Value"), value)

    def writebytes(self, node, text):
        offs = self.offs or getoffsets()
        valuebase = node.addr + offs.get("Misc.Value")
        lengthfield = offs.get("Misc.StringLength")
        payload = text.encode("utf-8")
        if len(payload) < lengthfield:
            block = payload + b"\x00" * (lengthfield - len(payload))
            if not self.mem.writebytes(valuebase, block):
                return False
            if not self.mem.writeint(valuebase + lengthfield, len(payload)):
                return False
            return bool(self.mem.writeint(valuebase + lengthfield + 8, 15))
        buffer = self.mem.alloc(len(payload) + 64)
        if not buffer:
            return False
        if not self.mem.writebytes(buffer, payload + b"\x00" * 64):
            self.mem.free(buffer)
            return False
        if not self.mem.writeptr(valuebase, buffer):
            return False
        if not self.mem.writeint(valuebase + lengthfield, len(payload)):
            return False
        return bool(self.mem.writeint(valuebase + lengthfield + 8, len(payload) + 64))

    def step(self):
        request = self.child(requestslot)
        seq = self.child(seqslot)
        ack = self.child(ackslot)
        index = self.child(indexslot)
        if request is None or seq is None or ack is None or index is None:
            return False

        wanted = self.readint(seq)
        if not wanted or wanted == self.handled:
            return False

        ops = self.child(opslot)
        args = self.child(argslot)
        result = self.child(resultslot)

        operation = ""
        payloadtext = ""
        if ops is not None and args is not None and result is not None:
            operation = self.readstring(ops)
            if operation:
                payloadtext = self.readstring(args)

        source = ""
        if not operation:
            source = self.readstring(request)

        if not operation and not source:
            return False

        self.handled = wanted

        if operation:
            self.fscalls += 1
            try:
                payload = json.loads(payloadtext or "{}")
            except ValueError:
                payload = {}
            outcome, failed = self.runoperation(operation, payload)
            self.writebytes(result, ("!" if failed else "+") + outcome)
            self.writeint(index, 0)
            self.writeint(ack, wanted)
            return True

        self.lastsource = source
        ok, detail = self.pool.install(source)
        if not ok:
            self.error = str(detail)
            self.writeint(ack, -wanted)
            return True
        slots = self.pool.allslots()
        position = 0
        for step in range(len(slots)):
            if slots[step].name() == detail.get("slot", ""):
                position = step + 1
                break
        self.served += 1
        self.lastindex = position
        self.writeint(index, position)
        self.writeint(ack, wanted)
        return True

    def _decode_rsb1(self, data):
        if len(data) < 12:
            return data
        import compression.zstd as zstd

        magic = b"RSB1"
        h_roll = [((data[i] ^ magic[i]) - i * 41) & 0xFF for i in range(4)]
        if bytes(data[i] ^ ((h_roll[i & 3] + i * 41) & 0xFF) for i in range(8, 12)) == b"\x28\xb5\x2f\xfd":
            try:
                decoded = bytes(data[i] ^ ((h_roll[i & 3] + i * 41) & 0xFF) for i in range(len(data)))
                return zstd.decompress(decoded[8:])
            except Exception:
                pass

        key = [data[i] ^ magic[i] for i in range(4)]
        if bytes(data[i] ^ key[i & 3] for i in range(8, 12)) == b"\x28\xb5\x2f\xfd":
            try:
                decoded = bytes(data[i] ^ key[i & 3] for i in range(len(data)))
                return zstd.decompress(decoded[8:])
            except Exception:
                pass

        return data

    def scriptbytecode(self, payload):
        import base64

        if isinstance(payload, dict):
            name = payload.get("path", "")
            token = payload.get("token", "")
        else:
            name = payload
            token = ""

        node = None
        if isinstance(token, str) and token:
            host = self.root.findchild("CoreGui").findchild("bihost")
            holder = host.findchild(token) if host else None
            if holder and holder.addr and holder.classname() == "ObjectValue":
                offs = self.offs or getoffsets()
                target = self.mem.readptr(holder.addr + offs.get("ObjectValue.Value"))
                if target and 0x10000 < target < 0x7FFFFFFFFFFF:
                    node = instance(self.mem, self.offs, target)
        elif isinstance(name, str) and name:
            node = self.root
            for piece in name.split("."):
                if piece == "game" and node is self.root:
                    continue
                if not node or not node.addr:
                    return ("", True)
                node = node.findchild(piece)
                if not node or not node.addr:
                    return ("", True)

        if not node or not node.addr:
            return ("", True)

        kind = node.classname()
        if kind not in ("LocalScript", "ModuleScript", "Script", "CoreScript"):
            return ("", True)

        offs = self.offs or getoffsets()
        offsets = [
            offs.get("LocalScript.ByteCode"),
            offs.get("LocalScript.AltByteCode"),
            offs.get("ModuleScript.ByteCode"),
        ]
        buf_off = offs.get("ByteCode.Buffer")
        len_off = offs.get("ByteCode.Length")
        cap_off = offs.get("ByteCode.Capacity")
        for offset in offsets:
            container = self.mem.readptr(node.addr + offset)
            if not container or not (0x10000 < container < 0x7FFFFFFFFFFF):
                continue
            buffer = self.mem.readptr(container + buf_off)
            length = self.mem.readptr(container + len_off)
            capacity = self.mem.readptr(container + cap_off)
            if not buffer or not length or length > 5000000:
                continue
            if capacity < length:
                continue
            data = self.mem.readbytes(buffer, length)
            if not data or len(data) != length:
                continue
            data = self._decode_rsb1(data)
            return (base64.b64encode(data).decode("ascii"), False)

        return ("", True)

    def _scriptstate_entries(self, folder_name):
        if not isinstance(folder_name, str) or not folder_name:
            return []
        node = self.root
        for piece in ("CoreGui", "bihost", folder_name):
            if not node or not node.addr:
                return []
            node = node.findchild(piece)
            if not node or not node.addr:
                return []
        offs = self.offs or getoffsets()
        value_off = offs.get("ObjectValue.Value")
        entries = []
        for child in node.children():
            try:
                index = int(child.name())
            except (TypeError, ValueError):
                continue
            if child.classname() != "ObjectValue":
                continue
            target = self.mem.readptr(child.addr + value_off)
            if 0x10000 <= target <= 0x7FFFFFFFFFFF:
                entries.append((index, target))
        entries.sort(key=lambda item: item[0])
        return entries

    def scriptstate(self, payload):
        if not isinstance(payload, dict):
            return ("", True)
        mode = payload.get("mode", "")
        include_core = bool(payload.get("include_core", False))
        entries = self._scriptstate_entries(payload.get("folder", ""))
        offs = self.offs or getoffsets()
        if mode == "loaded":
            sc = luastate.find_script_context(self.root)
            if sc is None or not sc.addr:
                return ("the ScriptContext is unavailable", True)
            lua_state = luastate.decrypt_lua_state(
                self.mem, sc.addr, offs, offs.get("ScriptContext.EncryptedState")
            )
            if not lua_state:
                return ("the script VM state is unavailable", True)
            global_state = self.mem.readptr(lua_state + offs.get("LuaState.Global"))
            if not global_state:
                return ("the script global state is unavailable", True)
            mainthread = self.mem.readptr(global_state + offs.get("GlobalState.MainThread"))
            if not mainthread:
                return ("the script main thread is unavailable", True)
            indices = []
            for index, target in entries:
                node = instance(self.mem, offs, target)
                if node.classname() != "ModuleScript":
                    continue
                if luastate.is_module_loaded(
                    self.mem, target, offs, mainthread, any_vm=include_core
                ):
                    indices.append(index)
            return (json.dumps({"ok": True, "indices": indices}), False)
        if mode == "running":
            addresses = luastate.walk_running_scripts(
                self.mem, self.root, offs, include_core=include_core
            )
            lookup = {}
            for index, target in entries:
                lookup.setdefault(target, index)
            indices = []
            seen = set()
            for address in addresses:
                if address in seen:
                    continue
                seen.add(address)
                index = lookup.get(address)
                if index is not None:
                    indices.append(index)
            return (json.dumps({"ok": True, "indices": indices}), False)
        return ("unknown scriptstate mode", True)

    def _click_refs(self, folder_name, names=("detector", "player")):
        if not isinstance(folder_name, str) or not folder_name:
            return {}
        node = self.root
        for piece in ("CoreGui", "bihost", folder_name):
            if not node or not node.addr:
                return {}
            node = node.findchild(piece)
            if not node or not node.addr:
                return {}
        offs = self.offs or getoffsets()
        value_off = offs.get("ObjectValue.Value")
        refs = {}
        if not value_off:
            return refs
        for child in node.children():
            if child.classname() != "ObjectValue":
                continue
            name = child.name()
            if name not in names:
                continue
            target = self.mem.readptr(child.addr + value_off)
            if 0x10000 <= target <= 0x7FFFFFFFFFFF:
                refs[name] = target
        return refs

    def fireclickdetector(self, payload):
        if not isinstance(payload, dict):
            return ("fireclickdetector: invalid request", True)
        ident = payload.get("id", "")
        if not isinstance(ident, str) or not ident:
            return ("fireclickdetector: pending request is missing", True)
        raw_event = payload.get("event", "")
        if not isinstance(raw_event, str):
            return ("fireclickdetector: event name expected", True)
        names = ("MouseClick", "RightMouseClick", "MouseHoverEnter", "MouseHoverLeave")
        event_name = {name.lower(): name for name in names}.get(raw_event.lower())
        if event_name is None:
            return ("fireclickdetector: invalid event name", True)
        raw_distance = payload.get("distance", 0)
        if isinstance(raw_distance, bool):
            return ("fireclickdetector: finite distance expected", True)
        try:
            distance = float(raw_distance)
        except (TypeError, ValueError):
            return ("fireclickdetector: finite distance expected", True)
        if not math.isfinite(distance):
            return ("fireclickdetector: finite distance expected", True)
        offs = self.offs or getoffsets()
        rva = offs.get("ClickDetector.Fire" + event_name)
        if rva <= 0:
            return (f"missing ClickDetector.Fire{event_name} offset", True)
        if self.mem is None or not self.mem.valid():
            return ("fireclickdetector: roblox is not attached", True)
        base = getattr(self.mem, "base", 0) or 0
        if not base:
            return ("fireclickdetector: the Roblox module base is unavailable", True)
        size = getattr(self.mem, "size", 0) or 0
        if size and not (0 < rva < size):
            return (
                "fireclickdetector: the ClickDetector function offset is outside the module",
                True,
            )
        refs = self._click_refs(ident)
        detector = refs.get("detector", 0)
        player = refs.get("player", 0)
        if not detector or not player:
            return (
                "fireclickdetector: pending ClickDetector reference is unavailable",
                True,
            )
        if instance(self.mem, offs, detector).classname() != "ClickDetector":
            return ("fireclickdetector: ClickDetector is no longer available", True)
        if instance(self.mem, offs, player).classname() != "Player":
            return ("fireclickdetector: LocalPlayer is no longer available", True)
        hover = event_name in ("MouseHoverEnter", "MouseHoverLeave")
        ok, detail = nativecall.callclick(
            self.mem,
            base + rva,
            detector,
            distance,
            player,
            hover=hover,
        )
        if not ok:
            return ("fireclickdetector: " + detail, True)
        return ("1", False)

    def fireproximityprompt(self, payload):
        if not isinstance(payload, dict):
            return ("fireproximityprompt: invalid request", True)
        ident = payload.get("id", "")
        if not isinstance(ident, str) or not ident:
            return ("fireproximityprompt: pending request is missing", True)
        offs = self.offs or getoffsets()
        rva = offs.get("ProximityPrompt.Fire")
        if rva <= 0:
            return ("missing ProximityPrompt.Fire offset", True)
        if self.mem is None or not self.mem.valid():
            return ("fireproximityprompt: roblox is not attached", True)
        base = getattr(self.mem, "base", 0) or 0
        if not base:
            return ("fireproximityprompt: the Roblox module base is unavailable", True)
        size = getattr(self.mem, "size", 0) or 0
        if size and not (0 < rva < size):
            return (
                "fireproximityprompt: the ProximityPrompt function offset is outside the module",
                True,
            )
        refs = self._click_refs(ident, ("prompt",))
        prompt = refs.get("prompt", 0)
        if not prompt:
            return (
                "fireproximityprompt: pending ProximityPrompt reference is unavailable",
                True,
            )
        if instance(self.mem, offs, prompt).classname() != "ProximityPrompt":
            return ("fireproximityprompt: ProximityPrompt is no longer available", True)
        ok, detail = nativecall.callproximityprompt(
            self.mem,
            base + rva,
            prompt,
        )
        if not ok:
            return ("fireproximityprompt: " + detail, True)
        return ("1", False)

    def firetouchinterest(self, payload):
        if not isinstance(payload, dict):
            return ("firetouchinterest: invalid request", True)
        ident = payload.get("id", "")
        if not isinstance(ident, str) or not ident:
            return ("firetouchinterest: pending request is missing", True)
        raw_state = payload.get("state", 0)
        if isinstance(raw_state, bool):
            raw_state = int(raw_state)
        if not isinstance(raw_state, int) or raw_state not in (0, 1):
            return ("firetouchinterest: touch state must be 0 or 1", True)
        offs = self.offs or getoffsets()
        rva = offs.get("Instance.ReportTouch")
        primitive_off = offs.get("Instance.Primitive")
        world_off = offs.get("Instance.PrimitiveWorld")
        if rva <= 0:
            return ("missing Instance.ReportTouch offset", True)
        if primitive_off <= 0 or world_off <= 0:
            return ("missing Instance touch offsets", True)
        if self.mem is None or not self.mem.valid():
            return ("firetouchinterest: roblox is not attached", True)
        base = getattr(self.mem, "base", 0) or 0
        if not base:
            return ("firetouchinterest: the Roblox module base is unavailable", True)
        size = getattr(self.mem, "size", 0) or 0
        if size and not (0 < rva < size):
            return (
                "firetouchinterest: the touch function offset is outside the module",
                True,
            )
        refs = self._click_refs(ident, ("part1", "part2"))
        first = refs.get("part1", 0)
        second = refs.get("part2", 0)
        if not first or not second:
            return (
                "firetouchinterest: pending BasePart reference is unavailable",
                True,
            )
        if first == second:
            return ("firetouchinterest: two different BaseParts are required", True)
        if (
            instance(self.mem, offs, first).classname() == ""
            or instance(self.mem, offs, second).classname() == ""
        ):
            return ("firetouchinterest: BasePart is no longer available", True)
        first_primitive = self.mem.readptr(first + primitive_off)
        second_primitive = self.mem.readptr(second + primitive_off)
        if not (
            0x10000 <= first_primitive <= 0x7FFFFFFFFFFF
            and 0x10000 <= second_primitive <= 0x7FFFFFFFFFFF
        ):
            return ("firetouchinterest: parts have no active physics primitive", True)
        first_world = self.mem.readptr(first_primitive + world_off)
        second_world = self.mem.readptr(second_primitive + world_off)
        if not (
            0x10000 <= first_world <= 0x7FFFFFFFFFFF
            and 0x10000 <= second_world <= 0x7FFFFFFFFFFF
        ):
            return ("firetouchinterest: parts have no active physics world", True)
        if first_world != second_world:
            return ("firetouchinterest: parts belong to different physics worlds", True)
        ok, detail = nativecall.calltouch(
            self.mem,
            base + rva,
            first_world,
            first_primitive,
            second_primitive,
            raw_state,
        )
        if not ok:
            return ("firetouchinterest: " + detail, True)
        return ("1", False)

    def runoperation(self, operation, payload):
        if operation == "request":
            try:
                from .. import bridge

                answer, failed = bridge.sendrequest(payload)
                return (json.dumps(answer), failed)
            except Exception as problem:
                return (str(problem), True)
        if operation == "getscriptbytecode":
            return self.scriptbytecode(payload)
        vault = self.vault
        if vault is None:
            return ("the filesystem is unavailable", True)
        path = payload.get("path", "")
        try:
            if operation == "readfile":
                return (vault.readfile(path).decode("utf-8", "replace"), False)
            if operation == "writefile":
                vault.writefile(path, payload.get("data", ""))
                return ("", False)
            if operation == "appendfile":
                vault.appendfile(path, payload.get("data", ""))
                return ("", False)
            if operation == "isfile":
                return ("true" if vault.isfile(path) else "false", False)
            if operation == "isfolder":
                return ("true" if vault.isfolder(path) else "false", False)
            if operation == "makefolder":
                vault.makefolder(path)
                return ("", False)
            if operation == "delfile":
                vault.delfile(path)
                return ("", False)
            if operation == "delfolder":
                vault.delfolder(path)
                return ("", False)
            if operation == "listfiles":
                return ("\n".join(vault.listfiles(path)), False)
            if operation == "getcustomasset":
                return (vault.getcustomasset(path), False)
        except Exception as problem:
            return (str(problem), True)
        return ("unknown operation: " + str(operation), True)

    def loop(self):
        while self.running:
            try:
                self.step()
            except Exception as issue:
                self.error = type(issue).__name__ + ": " + str(issue)
            time.sleep(self.interval)

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
            self.thread = None

    def report(self):
        return {
            "running": self.running,
            "served": self.served,
            "error": self.error,
            "lastsource": self.lastsource,
            "lastindex": self.lastindex,
        }
