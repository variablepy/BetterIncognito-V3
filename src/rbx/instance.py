import struct

from ..update.offsets import getoffsets

maxchildren = 60000

_offs = getoffsets()
childstride = _offs.get("Instance.ChildrenStride")
namedata = _offs.get("Instance.Name")
descriptorette = _offs.get("Instance.ClassDescriptor")
cldescname = _offs.get("Instance.ClassName")
parentfield = _offs.get("Instance.Parent")
childrenfield = _offs.get("Instance.ChildrenStart")

def unpackpointer(raw, offset):
    return struct.unpack_from("<Q", raw, offset)[0]

class instance:
    __slots__ = ("mem", "offs", "addr")

    def __init__(self, mem, offs, addr=0):
        self.mem = mem
        self.offs = offs
        self.addr = int(addr) if addr else 0

    def valid(self):
        return self.addr != 0 and self.mem is not None and self.mem.valid()

    def __bool__(self):
        return self.valid()

    def __eq__(self, other):
        if not isinstance(other, instance):
            return NotImplemented
        return self.addr == other.addr

    def __hash__(self):
        return hash(self.addr)

    def __repr__(self):
        return "instance(%s,%s,0x%x)" % (self.classname(), self.name(), self.addr)

    def name(self):
        if not self.addr:
            return ""
        container = self.mem.readptr(self.addr + namedata)
        if not container:
            return ""
        return self.mem.readstring(container)

    def classdescriptor(self):
        if not self.addr:
            return 0
        return self.mem.readptr(self.addr + descriptorette)

    def classname(self):
        descriptor = self.classdescriptor()
        if not descriptor:
            return ""
        container = self.mem.readptr(descriptor + cldescname)
        if not container:
            return ""
        return self.mem.readstring(container)

    def parent(self):
        if not self.addr:
            return instance(self.mem, self.offs)
        return instance(self.mem, self.offs, self.mem.readptr(self.addr + parentfield))

    def childcontainer(self):
        if not self.addr:
            return 0
        return self.mem.readptr(self.addr + childrenfield)

    def bounds(self):
        container = self.childcontainer()
        if not container:
            return (0, 0, 0)
        pair = self.mem.readbytes(container, 16)
        if len(pair) < 16:
            return (0, 0, 0)
        begin, end = struct.unpack_from("<QQ", pair, 0)
        if not begin or not end or end <= begin:
            return (0, 0, 0)
        count = (end - begin) // childstride
        if count <= 0 or count > maxchildren:
            return (0, 0, 0)
        return (begin, end, count)

    def childcount(self):
        return self.bounds()[2]

    def children(self):
        result = []
        begin, end, count = self.bounds()
        if not count:
            return result
        block = self.mem.readbytes(begin, count * childstride)
        if len(block) < count * childstride:
            return result
        for index in range(count):
            raw = unpackpointer(block, index * childstride)
            if raw:
                result.append(instance(self.mem, self.offs, raw))
        return result

    def findchild(self, want):
        if not want:
            return instance(self.mem, self.offs)
        begin, end, count = self.bounds()
        if not count:
            return instance(self.mem, self.offs)
        block = self.mem.readbytes(begin, count * childstride)
        if len(block) < count * childstride:
            return instance(self.mem, self.offs)
        for index in range(count):
            raw = unpackpointer(block, index * childstride)
            if not raw:
                continue
            candidate = instance(self.mem, self.offs, raw)
            if candidate.name() == want:
                return candidate
        return instance(self.mem, self.offs)

    def find(self, path):
        current = self
        for part in path:
            if not current:
                return current
            current = current.findchild(part)
        return current

    def descendants(self, depth=8):
        found = []
        frontier = [self]
        level = 0
        while frontier and level <= depth:
            following = []
            for node in frontier:
                for kid in node.children():
                    found.append(kid)
                    following.append(kid)
            frontier = following
            level += 1
        return found
