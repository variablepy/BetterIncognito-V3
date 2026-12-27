import hashlib
import os
from collections import deque

from . import bytecode
from ..update.offsets import getoffsets

_offs = getoffsets()
containeroffset = _offs.get("ModuleScript.ByteCode")
containerbuffer = _offs.get("ByteCode.Buffer")
containerlength = _offs.get("ByteCode.Length")
containercapacity = _offs.get("ByteCode.Capacity")
containerdigest = _offs.get("ByteCode.Digest")
digestsize = 16
containersize = _offs.get("ByteCode.Size")
modulecachefield = _offs.get("ModuleScript.State")
moduleflagfield = _offs.get("ModuleScript.Flag")
moduleotherfield = _offs.get("ModuleScript.Others")
capacitymask = 0x0F
padbytes = 16
holderpath = ("CoreGui", "bihost")
slotnames = ("slot", "slot2", "slot3", "slot4")

recent = deque()


def cleanup(mem):
    while recent:
        container, buffer = recent.popleft()
        try:
            mem.free(buffer)
        except Exception:
            pass
        try:
            mem.free(container)
        except Exception:
            pass


def installnode(mem, node, blob):
    if not mem or not mem.valid():
        return (False, "roblox is not attached")
    if not node or not getattr(node, "addr", 0):
        return (False, "the module is missing")
    if not blob:
        return (False, "the payload is empty")

    oldcontainer = mem.readptr(node.addr + containeroffset)
    container = mem.alloc(containersize)
    if not container:
        return (False, "container allocation failed")
    buffer = mem.alloc(len(blob) + padbytes)
    if not buffer:
        mem.free(container)
        return (False, "payload allocation failed")

    if not mem.writebytes(buffer, blob + b"\x00" * padbytes):
        mem.free(buffer)
        mem.free(container)
        return (False, "payload write failed")

    header = bytearray(containersize)
    if oldcontainer and 0x10000 < oldcontainer < 0x7FFFFFFFFFFF:
        previous = mem.readbytes(oldcontainer, containersize)
        if len(previous) == containersize:
            header[:len(previous)] = previous
    digest = hashlib.blake2b(blob + os.urandom(16), digest_size=digestsize).digest()
    header[containerdigest:containerdigest + digestsize] = digest
    header[containerbuffer:containerbuffer + 8] = buffer.to_bytes(8, "little")
    header[containerlength:containerlength + 8] = len(blob).to_bytes(8, "little")
    header[containercapacity:containercapacity + 8] = (len(blob) | capacitymask).to_bytes(8, "little")

    if not mem.writebytes(container, bytes(header)):
        mem.free(buffer)
        mem.free(container)
        return (False, "container write failed")
    if not mem.writeptr(node.addr + containeroffset, container):
        mem.free(buffer)
        mem.free(container)
        return (False, "container pointer write failed")
    cacheend = moduleotherfield if moduleotherfield and moduleotherfield > modulecachefield else modulecachefield + 0x28
    cachelength = cacheend - modulecachefield
    if cachelength <= 0 or cachelength > 0x100:
        cachelength = 0x28
    if not mem.writebytes(node.addr + modulecachefield, b"\x00" * cachelength):
        mem.free(buffer)
        mem.free(container)
        return (False, "cache reset failed")

    flag137 = mem.readbytes(node.addr + moduleflagfield, 1)
    if flag137 and not mem.writeuint8(node.addr + moduleflagfield, flag137[0] | 1):
        mem.free(buffer)
        mem.free(container)
        return (False, "flag reset failed")

    recent.append((container, buffer))
    while len(recent) > 64:
        oldcontainer, oldbuffer = recent.popleft()
        try:
            mem.free(oldbuffer)
        except Exception:
            pass
        try:
            mem.free(oldcontainer)
        except Exception:
            pass

    return (True, {
        "ok": True,
        "reason": "",
        "container": container,
        "buffer": buffer,
        "size": len(blob),
        "digest": digest.hex(),
        "chunkname": "",
        "slot": node.name() or "",
    })


class pool:
    def __init__(self, mem, root):
        self.mem = mem
        self.root = root
        self.holder = None
        self.cursor = 0

    def locate(self):
        holder = self.root
        for name in holderpath:
            if not holder or not holder.addr:
                return False
            holder = holder.findchild(name)
            if not holder or not holder.addr:
                return False
        self.holder = holder
        return True

    def allslots(self):
        if not self.locate():
            return []
        found = []
        for name in slotnames:
            slot = self.holder.findchild(name)
            if slot and slot.addr:
                found.append(slot)
        return found

    def install(self, source, chunkname=""):
        slots = self.allslots()
        if not slots:
            return (False, "holder is not present in the datamodel")

        raw = bytecode.compilewrapped(source, 2, 1)
        if not raw:
            return (False, bytecode.formaterror(chunkname, ""))

        blob = bytecode.buildblob(raw)
        if not blob:
            return (False, "sign failed")

        slot = slots[self.cursor % len(slots)]
        self.cursor = (self.cursor + 1) % len(slots)

        ok, record = installnode(self.mem, slot, blob)
        if not ok:
            return (False, record)
        record["chunkname"] = chunkname
        return (True, record)
