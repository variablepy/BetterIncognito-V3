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
max_cells = 64
quarantine_ms = 100
done_offset = 32
slot_bytes = 4096
handle_scan_limit = 0x10000
max_completion_handles = 8

proto(k32.CloseHandle, wt.BOOL, wt.HANDLE)
proto(k32.OpenProcess, wt.HANDLE, wt.DWORD, wt.BOOL, wt.DWORD)
proto(k32.GetCurrentProcess, wt.HANDLE)
proto(k32.DuplicateHandle, wt.BOOL, wt.HANDLE, wt.HANDLE, wt.HANDLE, ctypes.POINTER(wt.HANDLE), wt.DWORD, wt.BOOL, wt.DWORD)
proto(k32.FlushInstructionCache, wt.BOOL, wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t)
proto(k32.GetTickCount64, ctypes.c_uint64)
proto(nt.NtQueryObject, ctypes.c_long, wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.ULONG, ctypes.POINTER(wt.ULONG))
proto(nt.ZwSetIoCompletion, ctypes.c_long, wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_size_t)


class _pool:
    def __init__(self, mem, pid, handle, base):
        self.mem = mem
        self.pid, self.handle, self.base = pid, handle, base
        self.completion = 0
        self.completions = []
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


def _close_completions(state):
    if state.completion:
        k32.CloseHandle(state.completion)
        state.completion = 0
    while state.completions:
        k32.CloseHandle(state.completions.pop())


def _same_process_cleanup(state, mem):
    if state.pid != int(getattr(mem, "pid", 0) or 0):
        return
    if not mem.valid() or not _ptr(getattr(mem, "handle", 0)):
        return
    now = k32.GetTickCount64()
    for slot in state.slots:
        if slot["state"] == "idle" and now - slot["freed_at"] >= quarantine_ms:
            mem.free(slot["address"])
    for address, freed_at in state.cells:
        if now - freed_at >= quarantine_ms:
            mem.free(address)


def _get_pool(mem):
    global _pool_state
    pid = int(getattr(mem, "pid", 0) or 0)
    handle = _ptr(getattr(mem, "handle", 0))
    base = int(getattr(mem, "base", 0) or 0)
    if _pool_state is not None and (
        _pool_state.mem is not mem
        or _pool_state.pid != pid
        or _pool_state.handle != handle
        or _pool_state.base != base
    ):
        _same_process_cleanup(_pool_state, mem)
        _close_completions(_pool_state)
        _pool_state = None
    if _pool_state is None:
        _pool_state = _pool(mem, pid, handle, base)
    return _pool_state


def _is_completion_handle(handle):
    handle = _ptr(handle)
    if not handle:
        return False
    buf = ctypes.create_string_buffer(2048)
    length = wt.ULONG(0)
    status = nt.NtQueryObject(
        handle,
        object_type_information,
        buf,
        len(buf),
        ctypes.byref(length),
    )
    if status < 0:
        return False
    raw = buf.raw
    name_length = int.from_bytes(raw[:2], "little")
    name_pointer = struct.unpack_from("<Q", raw, 8)[0]
    offset = name_pointer - ctypes.addressof(buf)
    if name_length < 2 or offset < 0 or offset > len(raw) - name_length:
        return False
    name = raw[offset:offset + name_length].decode("utf-16le", "ignore")
    return name == "IoCompletion"


def _find_completions(mem):
    pid = int(getattr(mem, "pid", 0) or 0)
    if pid <= 0:
        return []
    source = k32.OpenProcess(process_dup_handle, False, pid)
    if not source:
        return []
    current = k32.GetCurrentProcess()
    found = []
    try:
        for value in range(4, handle_scan_limit, 4):
            duplicate = wt.HANDLE()
            if not k32.DuplicateHandle(
                source,
                value,
                current,
                ctypes.byref(duplicate),
                0,
                False,
                duplicate_same_access,
            ):
                continue
            handle = _ptr(duplicate)
            if not handle:
                continue
            if _is_completion_handle(handle):
                found.append(handle)
                if len(found) >= max_completion_handles:
                    break
            else:
                k32.CloseHandle(handle)
    except BaseException:
        for handle in found:
            k32.CloseHandle(handle)
        raise
    finally:
        k32.CloseHandle(source)
    return found


def _acquire_completion(mem, state, refresh):
    while state.completions:
        handle = state.completions.pop(0)
        if _is_completion_handle(handle):
            return handle
        k32.CloseHandle(handle)
    if not refresh:
        return 0
    handles = _find_completions(mem)
    if not handles:
        return 0
    state.completions.extend(handles[1:])
    return handles[0]


def _ensure_completion(mem, state):
    if state.completion and not _is_completion_handle(state.completion):
        k32.CloseHandle(state.completion)
        state.completion = 0
    if not state.completion:
        state.completion = _acquire_completion(mem, state, True)
    return state.completion


def _queue_completion(mem, state, base):
    handle = _ensure_completion(mem, state)
    if not handle:
        return -1, "the target's IoCompletion handle is unavailable"
    last = 0
    while handle:
        status = nt.ZwSetIoCompletion(handle, ctypes.c_void_p(base), None, 0, 0)
        if status >= 0:
            return 0, ""
        last = int(status)
        if state.completion:
            k32.CloseHandle(state.completion)
            state.completion = 0
        handle = _acquire_completion(mem, state, False)
        state.completion = handle
    return last, "could not queue the native call stub (status 0x%08X)" % (
        last & 0xFFFFFFFF
    )


def _alloc_cell(mem, state, now):
    for index, (address, freed_at) in enumerate(state.cells):
        if now - freed_at >= quarantine_ms:
            state.cells.pop(index)
            return address
    return _ptr(mem.alloc(64))


def _release_cell(mem, state, address, now):
    if not address:
        return
    state.cells.append((address, now))
    if len(state.cells) > max_cells:
        old, _stamp = state.cells.pop(0)
        mem.free(old)


def _drop_slot(state, slot):
    try:
        state.slots.remove(slot)
    except ValueError:
        pass


def _discard_slot(mem, state, slot):
    _drop_slot(state, slot)
    mem.free(slot["address"])


def _select_slot(state, now):
    for slot in state.slots:
        if slot["state"] == "idle" and now - slot["freed_at"] >= quarantine_ms:
            return slot
    return None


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
    slot = _select_slot(state, now)
    if slot is None:
        if len(state.slots) >= max_slots:
            return 0, "all native call slots are busy"
        block = _ptr(mem.alloc(slot_bytes, page_readwrite))
        if not block:
            return 0, "could not allocate the native call stub"
        slot = {"address": block, "state": "idle", "freed_at": 0, "cell": 0}
        state.slots.append(slot)
    base = slot["address"]
    code_address = base + code_offset
    record = bytearray(total)
    struct.pack_into("<Q", record, callback_offset, code_address)
    record[code_offset:] = code
    record_bytes = bytes(record)
    if not mem.setprotect(base, slot_bytes, page_readwrite):
        _discard_slot(mem, state, slot)
        return 0, "could not prepare the native call stub"
    try:
        stored = bool(mem.writebytes(base, record_bytes))
    except BaseException:
        mem.setprotect(base, slot_bytes, page_execute_read)
        _discard_slot(mem, state, slot)
        raise
    protected = bool(mem.setprotect(base, slot_bytes, page_execute_read))
    if not stored:
        _discard_slot(mem, state, slot)
        return 0, "could not write the native call stub"
    if not protected:
        _discard_slot(mem, state, slot)
        return 0, "could not protect the native call stub"
    if mem.readbytes(base, total) != record_bytes:
        _discard_slot(mem, state, slot)
        return 0, "the native call stub could not be verified"
    if not k32.FlushInstructionCache(
        mem.handle, ctypes.c_void_p(base), ctypes.c_size_t(slot_bytes)
    ):
        _discard_slot(mem, state, slot)
        return 0, "could not flush the native call stub"
    status, detail = _queue_completion(mem, state, base)
    if status < 0:
        slot["state"] = "idle"
        slot["freed_at"] = k32.GetTickCount64()
        return 0, detail
    slot["state"] = "queued"
    return slot, ""


def _invoke(mem, target, mode, block, timeout):
    with _lock:
        if mem is None or not mem.valid() or not _ptr(getattr(mem, "handle", 0)):
            return (False, "roblox is not attached")
        state = _get_pool(mem)
        args = 0
        slot = None
        queued = False
        try:
            args = _alloc_cell(mem, state, k32.GetTickCount64())
            if not args:
                return (False, "could not allocate the native call data")
            data = bytes(block)
            if len(data) > done_offset:
                return (False, "the native call data is too large")
            done = args + done_offset
            if not mem.writebytes(args, data) or not mem.writebytes(
                done, b"\x00\x00\x00\x00"
            ):
                return (False, "could not write the native call data")
            if mem.readbytes(args, len(data)) != data or mem.readbytes(done, 4) != b"\x00\x00\x00\x00":
                return (False, "could not verify the native call data")
            slot, detail = _dispatch(mem, state, buildstub(target, mode, args, done))
            if not slot:
                return (False, detail or "could not queue the native call stub")
            slot["cell"] = args
            queued = True
            deadline = time.monotonic() + max(0.0, float(timeout)) / 1000.0
            answered = False
            while True:
                raw = mem.readbytes(done, 4)
                if len(raw) == 4 and int.from_bytes(raw, "little"):
                    answered = True
                    break
                if time.monotonic() >= deadline:
                    break
                time.sleep(0.001)
            if not answered:
                slot["state"] = "abandoned"
                return (False, "the native call did not finish")
            now = k32.GetTickCount64()
            slot["state"] = "idle"
            slot["freed_at"] = now
            slot["cell"] = 0
            cell = args
            args = 0
            _release_cell(mem, state, cell, now)
            return (True, "1")
        finally:
            if args:
                if queued:
                    if slot is not None:
                        slot["state"] = "abandoned"
                else:
                    _release_cell(mem, state, args, k32.GetTickCount64())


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
