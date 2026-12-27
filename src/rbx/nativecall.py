import ctypes
import ctypes.wintypes as wt
import re
import struct
import threading
import time

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
nt = ctypes.WinDLL("ntdll", use_last_error=True)


def proto(func, restype, *argtypes):
    func.restype = restype
    func.argtypes = argtypes


invalidhandle = ctypes.c_void_p(-1).value
process_dup_handle = 0x0040
th32csnapmodule = 0x00000018
duplicate_same_access = 0x00000002
object_type_information = 2
page_execute_read = 0x20
page_execute_readwrite = 0x40
record_size = 72
callback_offset = 56
code_offset = 80
min_cave = 288
max_caves = 96
max_slots = 48
quarantine_ms = 100
scan_chunk = 0x10000
done_offset = 32


class moduleentryw(ctypes.Structure):
    _fields_ = [
        ("dwSize", wt.DWORD), ("th32ModuleID", wt.DWORD), ("th32ProcessID", wt.DWORD),
        ("GlblcntUsage", wt.DWORD), ("ProccntUsage", wt.DWORD), ("modBaseAddr", ctypes.c_void_p),
        ("modBaseSize", wt.DWORD), ("hModule", wt.HMODULE), ("szModule", wt.WCHAR * 256),
        ("szExePath", wt.WCHAR * 260),
    ]


proto(k32.CloseHandle, wt.BOOL, wt.HANDLE)
proto(k32.OpenProcess, wt.HANDLE, wt.DWORD, wt.BOOL, wt.DWORD)
proto(k32.GetCurrentProcess, wt.HANDLE)
proto(k32.DuplicateHandle, wt.BOOL, wt.HANDLE, wt.HANDLE, wt.HANDLE, ctypes.POINTER(wt.HANDLE), wt.DWORD, wt.BOOL, wt.DWORD)
proto(k32.VirtualProtectEx, wt.BOOL, wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, ctypes.POINTER(wt.DWORD))
proto(k32.FlushInstructionCache, wt.BOOL, wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t)
proto(k32.GetTickCount64, ctypes.c_uint64)
proto(k32.CreateToolhelp32Snapshot, wt.HANDLE, wt.DWORD, wt.DWORD)
proto(k32.Module32FirstW, wt.BOOL, wt.HANDLE, ctypes.POINTER(moduleentryw))
proto(k32.Module32NextW, wt.BOOL, wt.HANDLE, ctypes.POINTER(moduleentryw))
proto(nt.NtQueryObject, ctypes.c_long, wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.ULONG, ctypes.POINTER(wt.ULONG))
proto(nt.ZwSetIoCompletion, ctypes.c_long, wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_size_t)


class _pool:
    def __init__(self, pid, handle):
        self.pid, self.handle, self.completion = pid, handle, 0
        self.slots, self.cells, self.caves = [], [], []
        self.caves_scanned = False


_lock = threading.Lock()
_pool_state = None


def _ptr(value):
    if value is None:
        return 0
    if isinstance(value, int):
        return value
    return int(getattr(value, "value", 0) or 0)


def _pack64(value):
    return struct.pack("<Q", int(value) & 0xFFFFFFFFFFFFFFFF)


def _get_pool(mem):
    global _pool_state
    pid = int(getattr(mem, "pid", 0) or 0)
    handle = _ptr(getattr(mem, "handle", 0))
    if _pool_state is None or _pool_state.pid != pid or _pool_state.handle != handle:
        if _pool_state is not None and _pool_state.completion:
            k32.CloseHandle(_pool_state.completion)
        _pool_state = _pool(pid, handle)
    return _pool_state


def _find_completion(mem):
    source = k32.OpenProcess(process_dup_handle, False, int(getattr(mem, "pid", 0) or 0))
    if not source:
        return 0
    buf = ctypes.create_string_buffer(10000)
    buf_address = ctypes.addressof(buf)
    current = k32.GetCurrentProcess()
    try:
        for value in range(4, 8192, 4):
            duplicate = wt.HANDLE()
            if not k32.DuplicateHandle(source, value, current, ctypes.byref(duplicate), 0, False, duplicate_same_access):
                continue
            handle = duplicate.value or 0
            length = wt.ULONG()
            if nt.NtQueryObject(handle, object_type_information, buf, len(buf), ctypes.byref(length)) >= 0:
                raw = buf.raw
                name_length = int.from_bytes(raw[:2], "little")
                name_pointer = struct.unpack_from("<Q", raw, 8)[0]
                offset = name_pointer - buf_address
                if name_length >= 2 and 0 <= offset <= len(raw) - name_length and raw[offset:offset + name_length].decode("utf-16le", "ignore") == "IoCompletion":
                    return handle
            k32.CloseHandle(handle)
    finally:
        k32.CloseHandle(source)
    return 0


def _scan_caves(mem, state):
    if state.caves_scanned or not state.pid:
        return
    state.caves_scanned = True
    snapshot = k32.CreateToolhelp32Snapshot(th32csnapmodule, state.pid)
    if not snapshot or snapshot == invalidhandle:
        return
    entry = moduleentryw()
    entry.dwSize = ctypes.sizeof(entry)
    pattern = re.compile(rb"\x00+|\xcc+", re.DOTALL)
    try:
        more = k32.Module32FirstW(snapshot, ctypes.byref(entry))
        while more and len(state.caves) < max_caves:
            if entry.szExePath.lower().startswith("c:\\windows\\") and entry.modBaseAddr:
                base = _ptr(entry.modBaseAddr)
                dos = mem.readbytes(base, 0x40)
                if len(dos) == 0x40 and dos[:2] == b"MZ":
                    pe = struct.unpack_from("<I", dos, 0x3C)[0]
                    headers = mem.readbytes(base + pe, 0x108) if pe <= 0x4000 else b""
                    if len(headers) == 0x108 and headers[:4] == b"PE\x00\x00":
                        sections = struct.unpack_from("<H", headers, 6)[0]
                        optional = struct.unpack_from("<H", headers, 20)[0]
                        table = mem.readbytes(base + pe + 24 + optional, sections * 40) if 0 < sections <= 32 else b""
                        for index in range(sections):
                            if len(state.caves) >= max_caves:
                                break
                            if len(table) < (index + 1) * 40:
                                break
                            vsize, vaddr = struct.unpack_from("<II", table, index * 40 + 8)
                            chars = struct.unpack_from("<I", table, index * 40 + 36)[0]
                            if not (chars & 0x20000000) or (chars & 0x02000000) or not (min_cave <= vsize <= 0x10000000):
                                continue
                            start = base + vaddr
                            for offset in range(0, vsize, scan_chunk):
                                if len(state.caves) >= max_caves:
                                    break
                                chunk = mem.readbytes(start + offset, min(scan_chunk, vsize - offset))
                                if len(chunk) < min_cave:
                                    break
                                for match in pattern.finditer(chunk):
                                    run = match.end() - match.start()
                                    if run >= min_cave:
                                        state.caves.append([start + offset + match.start(), run])
            more = k32.Module32NextW(snapshot, ctypes.byref(entry))
    finally:
        k32.CloseHandle(snapshot)


def _take_cave(state, size):
    for cave in state.caves:
        if cave[1] < size:
            continue
        address = cave[0]
        cave[0] += size
        cave[1] -= size
        if cave[1] < min_cave:
            state.caves.remove(cave)
        return address, size
    return 0, 0


def _carve_slot(mem, state, size):
    _scan_caves(mem, state)
    return _take_cave(state, size)


def _alloc_cell(mem, state):
    if state.cells:
        return state.cells.pop()
    return _ptr(mem.alloc(64))


def _release_cell(state, address):
    if address:
        if len(state.cells) >= 128:
            state.cells.pop(0)
        state.cells.append(address)


def buildstub(target, mode="click", args=0, done=0):
    load = {
        "click": b"\x41\x8B\x43\x08\x66\x0F\x6E\xC8\x4D\x8B\x43\x10",
        "hover": b"\x49\x8B\x53\x08",
        "prompt": b"",
        "touch": b"\x49\x8B\x53\x08\x4D\x8B\x43\x10\x4D\x8B\x4B\x18",
    }[mode]
    stack = b"\x48\xC7\x44\x24\x20\x01\x00\x00\x00" if mode == "touch" else b""
    return b"".join((
        b"\x49\xBB", _pack64(args), b"\x49\x8B\x0B", load, b"\x48\xB8", _pack64(target),
        b"\x48\x83\xEC\x28", stack, b"\xFF\xD0\x48\x83\xC4\x28",
        b"\x49\xBB", _pack64(done),
        b"\x41\xC7\x03\x01\x00\x00\x00\xC3",
    ))


def _dispatch(mem, state, code):
    total = code_offset + len(code)
    padded = (total + 63) & ~63
    now = k32.GetTickCount64()
    slot = next((item for item in state.slots if not item["busy"] and item["room"] >= padded and now - item["freed_at"] >= quarantine_ms), None)
    if slot is None:
        if len(state.slots) >= max_slots:
            idle = [item for item in state.slots if not item["busy"]]
            if not idle:
                return 0, "all native call slots are busy"
            state.slots.remove(min(idle, key=lambda item: item["freed_at"]))
        carved, room = _carve_slot(mem, state, padded)
        if not carved:
            return 0, "no native call stub cave is available"
        slot = {"address": carved, "room": room, "busy": False, "freed_at": 0}
        state.slots.append(slot)
    base = slot["address"]
    code_address = base + code_offset
    record = bytearray(total)
    struct.pack_into("<Q", record, callback_offset, code_address)
    record[code_offset:] = code
    old = wt.DWORD()
    if not k32.VirtualProtectEx(mem.handle, ctypes.c_void_p(base), padded, page_execute_readwrite, ctypes.byref(old)):
        return 0, "could not prepare the native call stub"
    try:
        stored = mem.writebytes(base, bytes(record))
    finally:
        ignored = wt.DWORD()
        k32.VirtualProtectEx(mem.handle, ctypes.c_void_p(base), padded, page_execute_read, ctypes.byref(ignored))
    if not stored:
        return 0, "could not write the native call stub"
    k32.FlushInstructionCache(mem.handle, ctypes.c_void_p(code_address), ctypes.c_size_t(len(code)))
    if not state.completion:
        state.completion = _find_completion(mem)
    if not state.completion:
        return 0, "the target's IoCompletion handle is unavailable"
    slot["busy"] = True
    status = nt.ZwSetIoCompletion(state.completion, ctypes.c_void_p(base), None, 0, 0)
    if status < 0:
        slot["busy"] = False
        slot["freed_at"] = k32.GetTickCount64()
        return 0, "could not queue the native call stub (status 0x%08X)" % (int(status) & 0xFFFFFFFF)
    return slot, ""


def _invoke(mem, target, mode, block, timeout):
    with _lock:
        state = _get_pool(mem)
        args = 0
        queued = False
        try:
            args = _alloc_cell(mem, state)
            if not args:
                return (False, "could not allocate the native call data")
            done = args + done_offset
            if not mem.writebytes(args, block) or not mem.writebytes(done, b"\x00\x00\x00\x00"):
                return (False, "could not write the native call data")
            slot, detail = _dispatch(mem, state, buildstub(target, mode, args, done))
            if not slot:
                return (False, detail or "could not queue the native call stub")
            queued = True
            deadline = time.monotonic() + max(0.0, float(timeout)) / 1000.0
            answered = False
            while time.monotonic() < deadline:
                raw = mem.readbytes(done, 4)
                if len(raw) != 4:
                    break
                if int.from_bytes(raw, "little"):
                    answered = True
                    break
                time.sleep(0.001)
            if not answered:
                return (False, "the native call did not finish")
            slot["busy"] = False
            slot["freed_at"] = k32.GetTickCount64()
            _release_cell(state, args)
            return (True, "1")
        finally:
            if not queued:
                _release_cell(state, args)


def callclick(mem, target, detector, distance, player, hover=False, timeout=10000):
    if mem is None or not mem.valid() or not _ptr(getattr(mem, "handle", 0)):
        return (False, "roblox is not attached")
    if not target or not detector or not player:
        return (False, "native call arguments are unavailable")
    if hover:
        return _invoke(mem, target, "hover", struct.pack("<QQ", int(detector), int(player)), timeout)
    bits = struct.unpack("<I", struct.pack("<f", ctypes.c_float(distance).value))[0]
    return _invoke(mem, target, "click", struct.pack("<QQQ", int(detector), bits, int(player)), timeout)


def callproximityprompt(mem, target, prompt, timeout=10000):
    if mem is None or not mem.valid() or not _ptr(getattr(mem, "handle", 0)):
        return (False, "roblox is not attached")
    if not target or not prompt:
        return (False, "native call arguments are unavailable")
    return _invoke(mem, target, "prompt", struct.pack("<Q", int(prompt)), timeout)


def calltouch(mem, target, world, first, second, state, timeout=10000):
    if mem is None or not mem.valid() or not _ptr(getattr(mem, "handle", 0)):
        return (False, "roblox is not attached")
    if not target or not world or not first or not second:
        return (False, "native call arguments are unavailable")
    block = struct.pack("<QQQQ", int(world), int(first), int(second), int(state))
    return _invoke(mem, target, "touch", block, timeout)
