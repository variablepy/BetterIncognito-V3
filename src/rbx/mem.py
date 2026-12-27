import ctypes
import ctypes.wintypes as wt

from . import syscall
from ..update.offsets import getoffsets

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_STRING_LENGTH_OFFSET = getoffsets().get("Misc.StringLength")

th32csnapprocess = 0x00000002
th32csnapmodule = 0x00000008
th32csnapmodule32 = 0x00000010
invalidhandle = ctypes.c_void_p(-1).value
maxpath = 260

querylimitedinformation = 0x1000
processvmoperation = 0x0008
processvmread = 0x0010
processvmwrite = 0x0020

memcommit = 0x00001000
memreserve = 0x00002000
memrelease = 0x8000
pagereadwrite = 0x04

stringcap = 4096

class processentry(ctypes.Structure):
    _fields_ = [
        ("dwsize", wt.DWORD),
        ("cntusage", wt.DWORD),
        ("th32processid", wt.DWORD),
        ("th32defaultheapid", ctypes.POINTER(ctypes.c_ulong)),
        ("th32moduleid", wt.DWORD),
        ("cntthreads", wt.DWORD),
        ("th32parentprocessid", wt.DWORD),
        ("pcprioclassbase", ctypes.c_long),
        ("dwflags", wt.DWORD),
        ("szexefile", ctypes.c_char * maxpath),
    ]


class moduleentry(ctypes.Structure):
    _fields_ = [
        ("dwsize", wt.DWORD),
        ("th32moduleid", wt.DWORD),
        ("th32processid", wt.DWORD),
        ("glblcntusage", wt.DWORD),
        ("proccntusage", wt.DWORD),
        ("modbaseaddr", ctypes.POINTER(ctypes.c_byte)),
        ("modbasesize", wt.DWORD),
        ("hmodule", wt.HMODULE),
        ("szmodule", ctypes.c_char * 256),
        ("szexepath", ctypes.c_char * maxpath),
    ]

kernel32.CreateToolhelp32Snapshot.restype = wt.HANDLE
kernel32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
kernel32.Process32First.argtypes = [wt.HANDLE, ctypes.POINTER(processentry)]
kernel32.Process32Next.argtypes = [wt.HANDLE, ctypes.POINTER(processentry)]
kernel32.Module32First.argtypes = [wt.HANDLE, ctypes.POINTER(moduleentry)]
kernel32.Module32Next.argtypes = [wt.HANDLE, ctypes.POINTER(moduleentry)]
kernel32.OpenProcess.restype = wt.HANDLE
kernel32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
kernel32.CloseHandle.argtypes = [wt.HANDLE]
kernel32.CloseHandle.restype = wt.BOOL
kernel32.ReadProcessMemory.argtypes = [
    wt.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_size_t),
]
kernel32.WriteProcessMemory.argtypes = [
    wt.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_size_t),
]
kernel32.VirtualAllocEx.restype = ctypes.c_void_p
kernel32.VirtualAllocEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
kernel32.VirtualFreeEx.restype = wt.BOOL
kernel32.VirtualFreeEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD]
kernel32.VirtualProtectEx.restype = wt.BOOL
kernel32.VirtualProtectEx.argtypes = [
    wt.HANDLE,
    ctypes.c_void_p,
    ctypes.c_size_t,
    wt.DWORD,
    ctypes.POINTER(wt.DWORD),
]
kernel32.QueryFullProcessImageNameW.restype = wt.BOOL
kernel32.QueryFullProcessImageNameW.argtypes = [
    wt.HANDLE,
    wt.DWORD,
    wt.LPWSTR,
    ctypes.POINTER(wt.DWORD),
]

class memory:
    def __init__(self):
        self.pid = 0
        self.handle = None
        self.base = 0
        self.size = 0
        self.imagepath = ""
        self.usesyscall = True
        self.error = ""

    def valid(self):
        return self.handle is not None

    def findprocessid(self, name):
        snapshot = kernel32.CreateToolhelp32Snapshot(th32csnapprocess, 0)
        if snapshot == invalidhandle or snapshot is None:
            return 0
        entry = processentry()
        entry.dwsize = ctypes.sizeof(processentry)
        target = name.lower().encode()
        result = 0
        walking = kernel32.Process32First(snapshot, ctypes.byref(entry))
        while walking:
            if entry.szexefile.lower() == target:
                result = entry.th32processid
                break
            walking = kernel32.Process32Next(snapshot, ctypes.byref(entry))
        kernel32.CloseHandle(snapshot)
        return result

    def findmodulebase(self, name):
        self.base = 0
        self.size = 0
        if not self.handle:
            return 0
        snapshot = kernel32.CreateToolhelp32Snapshot(th32csnapmodule | th32csnapmodule32, self.pid)
        if snapshot == invalidhandle or snapshot is None:
            return 0
        entry = moduleentry()
        entry.dwsize = ctypes.sizeof(moduleentry)
        target = name.lower().encode()
        walking = kernel32.Module32First(snapshot, ctypes.byref(entry))
        while walking:
            if entry.szmodule.lower() == target:
                self.base = ctypes.cast(entry.modbaseaddr, ctypes.c_void_p).value
                self.size = entry.modbasesize
                break
            walking = kernel32.Module32Next(snapshot, ctypes.byref(entry))
        kernel32.CloseHandle(snapshot)
        return self.base

    def readimagepath(self):
        if not self.handle:
            return ""
        buffer = ctypes.create_unicode_buffer(maxpath * 2)
        length = wt.DWORD(len(buffer))
        if not kernel32.QueryFullProcessImageNameW(self.handle, 0, buffer, ctypes.byref(length)):
            return ""
        self.imagepath = buffer.value
        return self.imagepath

    def attach(self, name, writable=True):
        self.detach()
        pid = self.findprocessid(name)
        if not pid:
            self.error = "process not found"
            return False
        access = querylimitedinformation | processvmread
        if writable:
            access = access | processvmoperation | processvmwrite
        handle = kernel32.OpenProcess(access, False, pid)
        if not handle:
            self.error = "openprocess failed"
            return False
        self.pid = pid
        self.handle = handle
        self.findmodulebase(name)
        self.readimagepath()
        self.error = ""
        return True

    def detach(self):
        if self.handle:
            kernel32.CloseHandle(self.handle)
        self.handle = None
        self.pid = 0
        self.base = 0
        self.size = 0
        self.imagepath = ""

    def readbytes(self, address, size):
        if not self.handle or not address or size <= 0:
            return b""
        buffer = ctypes.create_string_buffer(size)
        received = ctypes.c_size_t(0)
        status = -1
        if self.usesyscall:
            status = syscall.readprocessmemory(
                self.handle,
                ctypes.c_void_p(address),
                buffer,
                size,
                ctypes.byref(received),
            )
        if status < 0 or received.value == 0:
            received = ctypes.c_size_t(0)
            wrote = kernel32.ReadProcessMemory(
                self.handle,
                ctypes.c_void_p(address),
                buffer,
                size,
                ctypes.byref(received),
            )
            if not wrote:
                return b""
        return buffer.raw[: received.value]

    def writebytes(self, address, data):
        if not self.handle or not address or not data:
            return False
        payload = bytes(data)
        buffer = ctypes.create_string_buffer(payload, len(payload))
        written = ctypes.c_size_t(0)
        status = -1
        if self.usesyscall:
            status = syscall.writeprocessmemory(
                self.handle,
                ctypes.c_void_p(address),
                buffer,
                len(payload),
                ctypes.byref(written),
            )
        if status < 0 or written.value == 0:
            written = ctypes.c_size_t(0)
            wrote = kernel32.WriteProcessMemory(
                self.handle,
                ctypes.c_void_p(address),
                buffer,
                len(payload),
                ctypes.byref(written),
            )
            if not wrote:
                return False
        return written.value == len(payload)

    def setprotect(self, address, size, protection):
        if not self.handle or not address or size <= 0:
            return False
        if self.usesyscall:
            status, _ = syscall.protectprocessmemory(self.handle, address, size, protection)
            if status >= 0:
                return True
        old = wt.DWORD(0)
        return bool(
            kernel32.VirtualProtectEx(
                self.handle,
                ctypes.c_void_p(address),
                size,
                protection,
                ctypes.byref(old),
            )
        )

    def readptr(self, address):
        raw = self.readbytes(address, 8)
        if len(raw) < 8:
            return 0
        return int.from_bytes(raw, "little")

    def readint(self, address):
        raw = self.readbytes(address, 4)
        if len(raw) < 4:
            return 0
        return int.from_bytes(raw, "little", signed=True)

    def readuint8(self, address):
        raw = self.readbytes(address, 1)
        if len(raw) < 1:
            return 0
        return raw[0]

    def readstring(self, address):
        if not address:
            return ""
        length = self.readptr(address + _STRING_LENGTH_OFFSET)
        if not length or length > stringcap:
            return ""
        body = address
        if length >= 16:
            body = self.readptr(address)
            if not body:
                return ""
        raw = self.readbytes(body, length)
        if len(raw) < length:
            return ""
        return raw.decode("utf-8", "replace")

    def alloc(self, size, protection=pagereadwrite):
        if not self.handle or size <= 0:
            return 0
        return kernel32.VirtualAllocEx(
            self.handle, None, size, memcommit | memreserve, protection
        ) or 0

    def free(self, address):
        if not self.handle or not address:
            return False
        return bool(kernel32.VirtualFreeEx(self.handle, ctypes.c_void_p(address), 0, memrelease))

    def writeptr(self, address, value):
        return self.writebytes(address, int(value).to_bytes(8, "little"))

    def writeint(self, address, value):
        return self.writebytes(address, int(value & 0xFFFFFFFF).to_bytes(4, "little"))

    def writeuint8(self, address, value):
        return self.writebytes(address, bytes([value & 0xFF]))
