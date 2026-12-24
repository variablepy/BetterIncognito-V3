import ctypes
import ctypes.wintypes as wt

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

memcommit = 0x00001000
memreserve = 0x00002000
pageexecutereadwrite = 0x40

sysreadid = 63
syswriteid = 58

kernel32.VirtualAlloc.restype = ctypes.c_void_p
kernel32.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
kernel32.VirtualFree.restype = wt.BOOL
kernel32.VirtualFree.argtypes = [ctypes.c_void_p, ctypes.c_size_t, wt.DWORD]

stubtemplate = bytes([0x4C, 0x8B, 0xD1, 0xB8, 0x00, 0x00, 0x00, 0x00, 0x0F, 0x05, 0xC3])

readsignature = ctypes.CFUNCTYPE(
    ctypes.c_int32,
    wt.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.c_void_p,
)

def buildstub(idnumber):
    body = bytearray(stubtemplate)
    body[4] = idnumber & 0xFF
    body[5] = (idnumber >> 8) & 0xFF
    body[6] = (idnumber >> 16) & 0xFF
    body[7] = (idnumber >> 24) & 0xFF
    return bytes(body)

class syscaller:
    def __init__(self):
        self.block = 0
        self.readfunction = None
        self.writefunction = None
        self.ready = False
        self.error = ""
        self.setup()

    def setup(self):
        self.block = kernel32.VirtualAlloc(
            None, 4096, memcommit | memreserve, pageexecutereadwrite
        )
        if not self.block:
            self.error = "failed to allocate the syscall trampoline"
            return
        readstub = buildstub(sysreadid)
        writestub = buildstub(syswriteid)
        ctypes.memmove(self.block, readstub, len(readstub))
        ctypes.memmove(self.block + 32, writestub, len(writestub))
        self.readfunction = readsignature(self.block)
        self.writefunction = readsignature(self.block + 32)
        self.ready = True

    def readprocessmemory(self, handle, base, buffer, size, received):
        if not self.ready:
            return -1
        return self.readfunction(handle, base, buffer, size, received)

    def writeprocessmemory(self, handle, base, buffer, size, written):
        if not self.ready:
            return -1
        return self.writefunction(handle, base, buffer, size, written)


shared = syscaller()


def readprocessmemory(handle, base, buffer, size, received):
    return shared.readprocessmemory(handle, base, buffer, size, received)


def writeprocessmemory(handle, base, buffer, size, written):
    return shared.writeprocessmemory(handle, base, buffer, size, written)
