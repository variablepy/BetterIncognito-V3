import hashlib

from . import bytecode

containeroffset = 0x120
containerbuffer = 0x18
containerlength = 0x28
containercapacity = 0x30
containerdigest = 0x00
digestsize = 16
containersize = 0x40
modulecachefield = 0x138
capacitymask = 0x0F
padbytes = 16
holderpath = ("CoreGui", "bihost")
slotnames = ("slot", "slot2", "slot3", "slot4")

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
    if mem.readbytes(buffer, len(blob)) != blob:
        mem.free(buffer)
        mem.free(container)
        return (False, "payload readback mismatch")

    digest = hashlib.blake2b(blob, digest_size=digestsize).digest()
    writes = [
        (container + containerdigest, digest),
        (container + containercapacity, (len(blob) | capacitymask).to_bytes(8, "little")),
        (container + containerlength, len(blob).to_bytes(8, "little")),
        (container + containerbuffer, buffer.to_bytes(8, "little")),
    ]
    if oldcontainer and 0x10000 < oldcontainer < 0x7FFFFFFFFFFF:
        for fieldoffset in (0x10, 0x38):
            preserved = mem.readbytes(oldcontainer + fieldoffset, 8)
            if preserved and len(preserved) == 8 and any(preserved):
                writes.append((container + fieldoffset, preserved))
    for address, data in writes:
        if not mem.writebytes(address, data):
            mem.free(buffer)
            mem.free(container)
            return (False, "container write failed at " + hex(address))

    if not mem.writeptr(node.addr + containeroffset, container):
        mem.free(buffer)
        mem.free(container)
        return (False, "container pointer write failed")

    if not mem.writeptr(node.addr + modulecachefield, 0):
        mem.free(buffer)
        mem.free(container)
        return (False, "cache reset failed")

    flag137 = mem.readbytes(node.addr + 0x130, 1)
    if flag137 and not mem.writeuint8(node.addr + 0x130, flag137[0] | 1):
        mem.free(buffer)
        mem.free(container)
        return (False, "flag reset failed")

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

        wrapped = "return function(...)\n" + source + "\nend"
        raw = bytecode.compile(wrapped, 0, 1)
        if not raw:
            return (False, "compile failed: " + (bytecode.error or "unknown"))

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
