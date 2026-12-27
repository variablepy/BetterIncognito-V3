import ctypes
import ctypes.wintypes as wt

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

memcommit = 0x00001000
memreserve = 0x00002000
pagereadwrite = 0x04
pageexecuteread = 0x20

_DEFAULT_READ_SSN = 63
_DEFAULT_WRITE_SSN = 58
_DEFAULT_PROTECT_SSN = 80

kernel32.VirtualAlloc.restype = ctypes.c_void_p
kernel32.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
kernel32.VirtualFree.restype = wt.BOOL
kernel32.VirtualFree.argtypes = [ctypes.c_void_p, ctypes.c_size_t, wt.DWORD]
kernel32.VirtualProtect.restype = wt.BOOL
kernel32.VirtualProtect.argtypes = [ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, ctypes.POINTER(wt.DWORD)]
kernel32.GetModuleHandleW.restype = wt.HMODULE
kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
kernel32.GetProcAddress.restype = ctypes.c_void_p
kernel32.GetProcAddress.argtypes = [wt.HMODULE, ctypes.c_char_p]

stubtemplate = bytes([0x4C, 0x8B, 0xD1, 0xB8, 0x00, 0x00, 0x00, 0x00, 0x0F, 0x05, 0xC3])

readsignature = ctypes.CFUNCTYPE(
    ctypes.c_int32,
    wt.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.c_void_p,
)

protectsignature = ctypes.CFUNCTYPE(
    ctypes.c_int32,
    wt.HANDLE,
    ctypes.POINTER(ctypes.c_void_p),
    ctypes.POINTER(ctypes.c_size_t),
    wt.DWORD,
    ctypes.POINTER(wt.DWORD),
)


def _resolve_ssn(func_name, fallback):
    ntdll = kernel32.GetModuleHandleW("ntdll.dll")
    if not ntdll:
        return fallback
    addr = kernel32.GetProcAddress(ntdll, func_name)
    if not addr:
        return fallback
    prologue = (ctypes.c_ubyte * 8).from_address(addr)
    if prologue[0] == 0x4C and prologue[1] == 0x8B and prologue[2] == 0xD1 and prologue[3] == 0xB8:
        return int.from_bytes(bytes(prologue[4:8]), "little")
    return fallback


sysreadid = _resolve_ssn(b"NtReadVirtualMemory", _DEFAULT_READ_SSN)
syswriteid = _resolve_ssn(b"NtWriteVirtualMemory", _DEFAULT_WRITE_SSN)
sysprotectid = _resolve_ssn(b"NtProtectVirtualMemory", _DEFAULT_PROTECT_SSN)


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
        self.protectfunction = None
        self.ready = False
        self.error = ""
        self.setup()

    def setup(self):
        self.block = kernel32.VirtualAlloc(
            None, 4096, memcommit | memreserve, pagereadwrite
        )
        if not self.block:
            self.error = "failed to allocate the syscall trampoline"
            return
        readstub = buildstub(sysreadid)
        writestub = buildstub(syswriteid)
        protectstub = buildstub(sysprotectid)
        ctypes.memmove(self.block, readstub, len(readstub))
        ctypes.memmove(self.block + 32, writestub, len(writestub))
        ctypes.memmove(self.block + 64, protectstub, len(protectstub))
        old = wt.DWORD(0)
        if not kernel32.VirtualProtect(self.block, 4096, pageexecuteread, ctypes.byref(old)):
            self.error = "failed to protect the syscall trampoline"
            return
        self.readfunction = readsignature(self.block)
        self.writefunction = readsignature(self.block + 32)
        self.protectfunction = protectsignature(self.block + 64)
        self.ready = True

    def readprocessmemory(self, handle, base, buffer, size, received):
        if not self.ready:
            return -1
        return self.readfunction(handle, base, buffer, size, received)

    def writeprocessmemory(self, handle, base, buffer, size, written):
        if not self.ready:
            return -1
        return self.writefunction(handle, base, buffer, size, written)

    def protectprocessmemory(self, handle, address, size, protection):
        if not self.ready:
            return -1, 0
        base = ctypes.c_void_p(address)
        region = ctypes.c_size_t(size)
        old = wt.DWORD(0)
        status = self.protectfunction(
            handle,
            ctypes.byref(base),
            ctypes.byref(region),
            protection,
            ctypes.byref(old),
        )
        return status, old.value


shared = syscaller()


def readprocessmemory(handle, base, buffer, size, received):
    return shared.readprocessmemory(handle, base, buffer, size, received)


def writeprocessmemory(handle, base, buffer, size, written):
    return shared.writeprocessmemory(handle, base, buffer, size, written)


def protectprocessmemory(handle, address, size, protection):
    return shared.protectprocessmemory(handle, address, size, protection)
