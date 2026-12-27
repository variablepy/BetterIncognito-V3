import ctypes
import ctypes.wintypes as wt
import struct
import threading
import time

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
nt = ctypes.WinDLL("ntdll", use_last_error=True)


def proto(func, restype, *argtypes):
    func.restype = restype
    func.argtypes = argtypes


process_dup_handle = 0x0040
duplicate_same_access = 0x00000002
object_type_information = 2
page_readwrite = 0x04
page_execute_read = 0x20
callback_offset = 56
code_offset = 80
max_slots = 48
quarantine_ms = 100
done_offset = 32
slot_bytes = 4096

proto(k32.CloseHandle, wt.BOOL, wt.HANDLE)
proto(k32.OpenProcess, wt.HANDLE, wt.DWORD, wt.BOOL, wt.DWORD)
proto(k32.GetCurrentProcess, wt.HANDLE)
proto(k32.DuplicateHandle, wt.BOOL, wt.HANDLE, wt.HANDLE, wt.HANDLE, ctypes.POINTER(wt.HANDLE), wt.DWORD, wt.BOOL, wt.DWORD)
proto(k32.FlushInstructionCache, wt.BOOL, wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t)
proto(k32.GetTickCount64, ctypes.c_uint64)
proto(nt.NtQueryObject, ctypes.c_long, wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.ULONG, ctypes.POINTER(wt.ULONG))
proto(nt.ZwSetIoCompletion, ctypes.c_long, wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_size_t)


class _pool:
    def __init__(self, pid, handle):
        self.pid, self.handle, self.completion = pid, handle, 0
        self.slots, self.cells = [], []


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
    if total > slot_bytes:
        return 0, "the native call stub is too large"
    now = k32.GetTickCount64()
    slot = next((item for item in state.slots if not item["busy"] and now - item["freed_at"] >= quarantine_ms), None)
    if slot is None:
        if len(state.slots) >= max_slots:
            idle = [item for item in state.slots if not item["busy"]]
            if not idle:
                return 0, "all native call slots are busy"
            evicted = min(idle, key=lambda item: item["freed_at"])
            state.slots.remove(evicted)
            mem.free(evicted["address"])
        block = _ptr(mem.alloc(slot_bytes, page_readwrite))
        if not block:
            return 0, "could not allocate the native call stub"
        slot = {"address": block, "busy": False, "freed_at": 0}
        state.slots.append(slot)
    base = slot["address"]
    code_address = base + code_offset
    record = bytearray(total)
    struct.pack_into("<Q", record, callback_offset, code_address)
    record[code_offset:] = code
    if not mem.setprotect(base, slot_bytes, page_readwrite):
        return 0, "could not prepare the native call stub"
    try:
        stored = mem.writebytes(base, bytes(record))
    finally:
        protected = mem.setprotect(base, slot_bytes, page_execute_read)
    if not stored:
        return 0, "could not write the native call stub"
    if not protected:
        return 0, "could not protect the native call stub"
    k32.FlushInstructionCache(mem.handle, ctypes.c_void_p(base), ctypes.c_size_t(slot_bytes))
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
