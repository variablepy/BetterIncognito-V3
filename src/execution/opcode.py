import struct

decodemultiplier = 203
encodemultiplier = 227

longopcodes = [
    7, 8, 12, 15, 16, 20, 27, 28, 29, 30, 31, 32, 53, 55, 58, 60,
    66, 74, 75, 77, 78, 79, 80, 83, 84, 85, 86, 87, 88, 90, 91, 93, 94,
]

oplengthtable = [1] * 256
for op in longopcodes:
    oplengthtable[op] = 2

def decode(raw):
    return (raw * decodemultiplier) & 0xFF

def encode(std):
    return (std * encodemultiplier) & 0xFF

def oplength(std):
    if std < 0 or std > 255:
        return 1
    return oplengthtable[std]

class cursor:
    def __init__(self, data, pos=0):
        self.data = data
        self.pos = pos

    def byte(self):
        value = self.data[self.pos]
        self.pos += 1
        return value

    def varint(self):
        result = 0
        shift = 0
        while True:
            value = self.data[self.pos]
            self.pos += 1
            result |= (value & 0x7F) << shift
            if value < 0x80:
                break
            shift += 7
            if shift > 63:
                raise ValueError("varint overflow")
        return result

    def skip(self, count):
        if self.pos + count > len(self.data):
            raise ValueError("truncated at " + str(self.pos))
        self.pos += count

def findcoderegions(data):
    read = cursor(data, 0)
    version = read.byte()
    typesversion = read.byte()
    if version != 0x0E:
        raise ValueError("unexpected version " + hex(version))
    stringcount = read.varint()
    for index in range(stringcount):
        length = read.varint()
        read.skip(length)
    while True:
        tag = read.byte()
        if tag == 0:
            break
        read.varint()
    functioncount = read.varint()
    regions = []
    for index in range(functioncount):
        chunksize = read.varint()
        start = read.pos
        inner = cursor(data, start)
        inner.byte()
        inner.byte()
        inner.byte()
        inner.byte()
        inner.byte()
        typeinfosize = inner.varint()
        inner.skip(typeinfosize)
        sizecode = inner.varint()
        regions.append((inner.pos, sizecode))
        read.pos = start + chunksize
    return regions, version, typesversion

def walk(data, codeoffset, sizecode, encoded=True):
    offset = codeoffset
    end = codeoffset + sizecode * 4
    sequence = []
    while offset < end:
        word = struct.unpack_from("<I", data, offset)[0]
        raw = word & 0xFF
        standard = decode(raw) if encoded else raw
        sequence.append((offset, raw, standard, word))
        offset += oplength(standard) * 4
    return sequence

def encodemodule(data, multiplier=None):
    factor = encodemultiplier if multiplier is None else multiplier
    regions, version, typesversion = findcoderegions(data)
    output = bytearray(data)
    total = 0
    for codeoffset, sizecode in regions:
        offset = codeoffset
        end = codeoffset + sizecode * 4
        while offset < end:
            word = struct.unpack_from("<I", output, offset)[0]
            std = word & 0xFF
            struct.pack_into("<I", output, offset, (word & 0xFFFFFF00) | ((std * factor) & 0xFF))
            total += 1
            offset += oplength(std) * 4
    return (bytes(output), total, len(regions))

