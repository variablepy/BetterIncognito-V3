import struct
import time

LUA_TNIL = 0
LUA_TUSERDATA = 8
LUA_TTHREAD = 9
SCRIPT_CLASSES = ("LocalScript", "ModuleScript", "Script", "CoreScript")
_MIN_PTR = 0x10000
_MAX_PTR = 0x7FFFFFFFFFFF


def _valid_ptr(addr):
    return _MIN_PTR <= addr <= _MAX_PTR


def decrypt_lua_state(mem, script_context_addr, offs, state_off=None):
    if not mem or not script_context_addr:
        return 0
    enc_off = state_off if state_off is not None else offs.get("ScriptContext.EncryptedState")
    if not enc_off:
        return 0
    enc = script_context_addr + enc_off
    raw = mem.readbytes(enc, 8)
    if len(raw) < 8:
        return 0
    low_enc, high_enc = struct.unpack("<II", raw)
    key = enc & 0xFFFFFFFF
    low = key ^ low_enc
    high = key ^ high_enc
    state = (high << 32) | low
    return state if _valid_ptr(state) else 0


def find_script_context(root):
    if root is None or not root.addr:
        return None
    for child in root.children():
        name = child.name()
        if name and name.replace(" ", "").lower() == "scriptcontext":
            return child
    return None


def vm_state(mem, root, offs, core=False):
    sc = find_script_context(root)
    if sc is None or not sc.addr:
        return None
    state_off = offs.get("ScriptContext.CoreEncryptedState" if core else "ScriptContext.EncryptedState")
    lua_state = decrypt_lua_state(mem, sc.addr, offs, state_off)
    if not _valid_ptr(lua_state):
        return None
    global_state = mem.readptr(lua_state + offs.get("LuaState.Global", 0x20))
    if not _valid_ptr(global_state):
        return None
    mainthread = mem.readptr(global_state + offs.get("GlobalState.MainThread", 0x1E8))
    raw_white = mem.readbytes(global_state + offs.get("GlobalState.CurrentWhite", 0x12), 1)
    currentwhite = raw_white[0] if raw_white else 0
    return {
        "lua_state": lua_state,
        "global": global_state,
        "mainthread": mainthread if _valid_ptr(mainthread) else lua_state,
        "currentwhite": currentwhite,
    }


def is_module_loaded(mem, instance_addr, offs, mainthread, any_vm=False):
    if not mem or not _valid_ptr(instance_addr) or not _valid_ptr(mainthread):
        return False
    state_base = offs.get("ModuleScript.ModuleVmStates", 0x130)
    result_off = offs.get("ModuleScript.State", 0x138) - state_base
    others_rel = offs.get("ModuleScript.Others", 0x160) - state_base
    raw = mem.readbytes(instance_addr + state_base, 0x38)
    if len(raw) < 0x38:
        return False
    vm = struct.unpack_from("<Q", raw, 0)[0]
    result = raw[result_off] if 0 <= result_off < len(raw) else 0
    others = struct.unpack_from("<Q", raw, others_rel)[0]
    primary_vm = vm & ~7
    if primary_vm == mainthread or (any_vm and primary_vm):
        if result == 3:
            return True
        if not any_vm:
            return False
    map_base = others & ~7
    if not _valid_ptr(map_base):
        return False
    head_off = offs.get("ModuleStateMap.Head", 0x8)
    count_off = offs.get("ModuleStateMap.Count", 0x10)
    states = mem.readbytes(map_base, max(head_off + 8, count_off + 8))
    if len(states) < count_off + 8:
        return False
    head = struct.unpack_from("<Q", states, head_off)[0]
    count = struct.unpack_from("<Q", states, count_off)[0]
    if not _valid_ptr(head) or count > 4096:
        return False
    node_next_off = offs.get("ModuleStateMap.NodeNext", 0x0)
    node_vm_off = offs.get("ModuleStateMap.NodeVm", 0x10)
    node_status_off = offs.get("ModuleStateMap.NodeStatus", 0x18)
    node_len = node_status_off + 1
    head_node = mem.readbytes(head, node_len)
    if len(head_node) < node_len:
        return False
    current = struct.unpack_from("<Q", head_node, node_next_off)[0]
    for _ in range(int(count)):
        if current == head:
            break
        if not _valid_ptr(current):
            return False
        node = mem.readbytes(current, node_len)
        if len(node) < node_len:
            return False
        node_vm = struct.unpack_from("<Q", node, node_vm_off)[0]
        if node_vm == mainthread or (any_vm and node_vm):
            if node[node_status_off] == 3:
                return True
            if not any_vm:
                return False
        current = struct.unpack_from("<Q", node, node_next_off)[0]
    return False


def _iter_gc_objects(mem, global_state, offs, max_pages=4096):
    list_next_off = offs.get("LuaPage.ListNext", 0x8)
    page_size_off = offs.get("LuaPage.PageSize", 0x20)
    block_size_off = offs.get("LuaPage.BlockSize", 0x24)
    free_next_off = offs.get("LuaPage.FreeNext", 0x30)
    busy_off = offs.get("LuaPage.BusyBlocks", 0x34)
    flags_off = offs.get("LuaPage.Flags", 0x38)
    data_off = offs.get("LuaPage.Data", 0x40)

    for page_off in (
        offs.get("GlobalState.AllGcPages", 0x1B8),
        offs.get("GlobalState.AllGcPagesCage", 0x4B0),
    ):
        if not page_off:
            continue
        page = mem.readptr(global_state + page_off)
        visited = set()
        while _valid_ptr(page) and page not in visited and len(visited) < max_pages:
            visited.add(page)
            header = mem.readbytes(page, data_off)
            if len(header) < data_off:
                break
            next_page = struct.unpack_from("<Q", header, list_next_off)[0]
            page_size = struct.unpack_from("<i", header, page_size_off)[0]
            block_size = struct.unpack_from("<i", header, block_size_off)[0]
            free_next = struct.unpack_from("<i", header, free_next_off)[0]
            busy_blocks = struct.unpack_from("<i", header, busy_off)[0]
            flags = struct.unpack_from("<i", header, flags_off)[0]
            if busy_blocks > 0 and block_size >= 8 and page_size > data_off and page_size <= 0x1000000:
                block_count = (page_size - data_off) // block_size
                if flags == 1:
                    data = mem.readptr(page + data_off)
                else:
                    data = page + data_off
                if _valid_ptr(data) and block_count > 0:
                    length = block_count * block_size
                    if length <= 0x800000:
                        region = mem.readbytes(data, length)
                        start = free_next + block_size
                        if start < 0:
                            start = 0
                        if start < len(region):
                            end = len(region) - 8
                            for offset in range(start, end + 1, block_size):
                                if region[offset] == LUA_TNIL:
                                    continue
                                yield data + offset, region, offset
            page = next_page


def _read_weak_ptr(mem, userdata_addr, offs):
    if not _valid_ptr(userdata_addr):
        return 0
    script_off = offs.get("RobloxExtraSpace.Script", 0x90)
    raw = mem.readbytes(userdata_addr + script_off, 16)
    if len(raw) < 16:
        return 0
    target, control = struct.unpack("<QQ", raw)
    if not _valid_ptr(target) or not _valid_ptr(control):
        return 0
    counts = mem.readbytes(control + 0x8, 8)
    if len(counts) < 8:
        return 0
    uses, _weaks = struct.unpack("<ii", counts)
    if uses <= 0:
        return 0
    return target


def _is_dead(global_info, marked):
    other = (global_info.get("currentwhite", 0) ^ 3) & 3
    return (marked & 0x0B) == other


class _BufferMissing(Exception):
    pass


def _write_barrier(mem, offs, global_state, table_addr, marked_off, gcstate=1):
    if gcstate == 3 or gcstate == 4:
        return True
    raw = mem.readbytes(table_addr + marked_off, 1)
    if len(raw) < 1 or not (raw[0] & 0x04):
        return True
    gray_off = offs.get("GlobalState.GrayAgain", 0x28)
    gclist_off = offs.get("LuaTable.GcList", 0x18)
    head = mem.readptr(global_state + gray_off)
    if not mem.writeptr(table_addr + gclist_off, head):
        return False
    if not mem.writeptr(global_state + gray_off, table_addr):
        return False
    return mem.writeuint8(table_addr + marked_off, raw[0] & 0xFB)


def _collect_root_priority(mem, offs, threads, currentwhite, buffer_addr):
    stack_off = offs.get("LuaState.Stack", 0x38)
    top_off = offs.get("LuaState.Top", 0x18)
    stack_last_off = offs.get("LuaState.StackLast", 0x28)
    tt_off = offs.get("TValue.Type", 0xC)
    header_len = max(stack_off + 8, top_off + 8, stack_last_off + 8)
    other = (currentwhite ^ 3) & 3
    result = {}
    visited = set()
    total_bytes = 0
    for thread in threads:
        if thread in visited or len(visited) >= 8192:
            continue
        visited.add(thread)
        raw = mem.readbytes(thread, header_len)
        if len(raw) < header_len:
            continue
        stack = struct.unpack_from("<Q", raw, stack_off)[0]
        top = struct.unpack_from("<Q", raw, top_off)[0]
        stack_last = struct.unpack_from("<Q", raw, stack_last_off)[0]
        if not (_valid_ptr(stack) and _valid_ptr(top)):
            continue
        if top <= stack or (stack_last >= stack and top > stack_last):
            continue
        size = top - stack
        if size > 0x100000:
            continue
        if total_bytes + size > 64 << 20:
            break
        total_bytes += size
        size -= size % 16
        region = mem.readbytes(stack, size)
        refs = {}
        contains_buffer = False
        for position in range(0, len(region) - 15, 16):
            tag = struct.unpack_from("<i", region, position + tt_off)[0]
            if tag < 6 or tag > 8:
                continue
            address = struct.unpack_from("<Q", region, position)[0]
            if not _valid_ptr(address):
                continue
            if address == buffer_addr and tag == 6:
                contains_buffer = True
            if address in refs:
                continue
            head = mem.readbytes(address, 3)
            if len(head) < 3 or head[0] != tag:
                continue
            if (head[2] & 0x0B) == other:
                continue
            refs[address] = tag
        if contains_buffer:
            return refs
        for address, tag in refs.items():
            if address not in result:
                result[address] = tag
    return result


def _collect_gc_pages(mem, global_state, offs, currentwhite, include_tables, capacity, marker, gcstate=1):
    list_next_off = offs.get("LuaPage.ListNext", 0x8)
    page_size_off = offs.get("LuaPage.PageSize", 0x20)
    block_size_off = offs.get("LuaPage.BlockSize", 0x24)
    free_next_off = offs.get("LuaPage.FreeNext", 0x30)
    busy_off = offs.get("LuaPage.BusyBlocks", 0x34)
    flags_off = offs.get("LuaPage.Flags", 0x38)
    data_off = offs.get("LuaPage.Data", 0x40)
    size_off = offs.get("LuaTable.SizeArray", 0x8)
    array_off = offs.get("LuaTable.Array", 0x28)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    marker_bits = struct.unpack("<Q", struct.pack("<d", float(marker)))[0]
    other = (currentwhite ^ 3) & 3
    limit = capacity
    functions = []
    tables = []
    userdatas = []
    seen = set()
    buffer_addr = 0
    buffer_array = 0
    threads = []
    max_pages = 16384
    header_len = data_off + 8
    class_count = offs.get("GlobalState.GcSizeClasses", 40)

    def scan_page(page):
        nonlocal buffer_addr, buffer_array
        if not _valid_ptr(page) or page in seen or len(seen) >= max_pages:
            return
        seen.add(page)
        header = mem.readbytes(page, header_len)
        if len(header) < header_len:
            return
        page_size = struct.unpack_from("<i", header, page_size_off)[0]
        block_size = struct.unpack_from("<i", header, block_size_off)[0]
        free_next = struct.unpack_from("<i", header, free_next_off)[0]
        busy_blocks = struct.unpack_from("<i", header, busy_off)[0]
        flags = struct.unpack_from("<i", header, flags_off)[0]
        if (
            page_size < 0x100
            or page_size > 0x1000000
            or block_size < 16
            or block_size > 0x1000
            or block_size > page_size - data_off
        ):
            return
        blocks = (page_size - data_off) // block_size
        if blocks <= 0:
            return
        if free_next < -block_size or free_next > (blocks - 1) * block_size:
            return
        start = free_next + block_size
        if start < 0:
            start = 0
        finish = blocks * block_size
        if start >= finish or finish > 0x1000000 or busy_blocks <= 0:
            return
        if flags == 1:
            data = struct.unpack_from("<Q", header, data_off)[0]
        else:
            data = page + data_off
        if not _valid_ptr(data):
            return
        region = mem.readbytes(data, finish)
        region_len = len(region)
        if region_len <= start + 2:
            return
        for offset in range(start, finish, block_size):
            if offset + 3 > region_len:
                break
            tag = region[offset]
            addr = data + offset
            if tag == 9:
                if (
                    len(threads) < 8192
                    and (region[offset + marked_off] & 0x0B) != other
                ):
                    threads.append(addr)
                continue
            if tag < 6 or tag > 8:
                continue
            if tag == 6:
                is_buffer = False
                if (
                    not buffer_array
                    and offset + size_off + 4 <= region_len
                    and offset + array_off + 8 <= region_len
                ):
                    size = struct.unpack_from("<i", region, offset + size_off)[0]
                    if size == capacity:
                        array = struct.unpack_from("<Q", region, offset + array_off)[0]
                        if _valid_ptr(array):
                            head = mem.readbytes(array, 16)
                            if (
                                len(head) == 16
                                and struct.unpack_from("<Q", head, 0)[0] == marker_bits
                                and struct.unpack_from("<i", head, 12)[0] == 3
                            ):
                                buffer_addr = addr
                                buffer_array = array
                                is_buffer = True
                if is_buffer:
                    continue
                if (region[offset + marked_off] & 0x0B) == other:
                    continue
                if include_tables and len(tables) < limit:
                    tables.append(addr)
                continue
            if (region[offset + marked_off] & 0x0B) == other:
                continue
            if tag == 7:
                if len(functions) < limit:
                    functions.append(addr)
            elif tag == 8:
                if len(userdatas) < limit:
                    userdatas.append(addr)

    free_cursors = []
    for free_off in (
        offs.get("GlobalState.FreeGcPages", 0x78),
        offs.get("GlobalState.FreeGcPagesCage", 0x4C8),
    ):
        if not free_off or class_count <= 0:
            continue
        heads = mem.readbytes(global_state + free_off, class_count * 8)
        for index in range(len(heads) // 8):
            candidate = struct.unpack_from("<Q", heads, index * 8)[0]
            if _valid_ptr(candidate):
                free_cursors.append(candidate)
    page_next_off = offs.get("LuaPage.Next", 0x18)
    for _ in range(4):
        following = []
        for page in free_cursors:
            if len(seen) >= max_pages:
                break
            nxt = mem.readptr(page + page_next_off) if _valid_ptr(page) else 0
            scan_page(page)
            if _valid_ptr(nxt) and nxt not in seen:
                following.append(nxt)
        if len(seen) >= max_pages:
            break
        free_cursors = following
    for root_off in (
        offs.get("GlobalState.AllGcPages", 0x1B8),
        offs.get("GlobalState.AllGcPagesCage", 0x4B0),
    ):
        if not root_off or len(seen) >= max_pages:
            continue
        page = mem.readptr(global_state + root_off)
        traversed = set()
        while _valid_ptr(page) and page not in traversed and len(seen) < max_pages:
            traversed.add(page)
            nxt = mem.readptr(page + list_next_off)
            scan_page(page)
            page = nxt

    if not buffer_array:
        raise _BufferMissing()

    priority = _collect_root_priority(
        mem, offs, threads, currentwhite, buffer_addr
    )
    priority_functions = []
    priority_tables = []
    priority_userdatas = []
    priority_sets = {6: set(), 7: set(), 8: set()}
    for address, tag in priority.items():
        if address == buffer_addr:
            continue
        if tag == 7:
            priority_functions.append(address)
            priority_sets[7].add(address)
        elif tag == 6:
            if include_tables:
                priority_tables.append(address)
                priority_sets[6].add(address)
        elif tag == 8:
            priority_userdatas.append(address)
            priority_sets[8].add(address)
    if priority_functions:
        functions = priority_functions + [
            address for address in functions if address not in priority_sets[7]
        ]
    if priority_tables:
        tables = priority_tables + [
            address for address in tables if address not in priority_sets[6]
        ]
    if priority_userdatas:
        userdatas = priority_userdatas + [
            address for address in userdatas if address not in priority_sets[8]
        ]

    groups = []
    if include_tables:
        fn_quota = limit // 2
        table_quota = limit // 2
        primary_functions = functions[:fn_quota]
        primary_tables = tables[:table_quota]
        remaining = limit - len(primary_functions) - len(primary_tables)
        extra_functions = functions[fn_quota:fn_quota + remaining]
        remaining -= len(extra_functions)
        extra_tables = tables[table_quota:table_quota + remaining]
        remaining -= len(extra_tables)
        extra_userdatas = userdatas[:remaining]
        groups = (
            (primary_functions, 7),
            (primary_tables, 6),
            (extra_functions, 7),
            (extra_tables, 6),
            (extra_userdatas, 8),
        )
    else:
        fn_quota = limit * 3 // 4
        userdata_quota = limit // 4
        primary_functions = functions[:fn_quota]
        primary_userdatas = userdatas[:userdata_quota]
        remaining = limit - len(primary_functions) - len(primary_userdatas)
        extra_functions = functions[fn_quota:fn_quota + remaining]
        remaining -= len(extra_functions)
        extra_userdatas = userdatas[userdata_quota:userdata_quota + remaining]
        groups = (
            (primary_functions, 7),
            (primary_userdatas, 8),
            (extra_functions, 7),
            (extra_userdatas, 8),
        )

    count = sum(len(addrs) for addrs, _ in groups)
    if count <= 0:
        return 0
    payload = bytearray(count * 16)
    pack_into = struct.Struct("<QiI").pack_into
    position = 0
    for addrs, tag in groups:
        for addr in addrs:
            pack_into(payload, position, addr, 0, tag)
            position += 16
    if not mem.writebytes(buffer_array, payload):
        raise ValueError("getgc: the result buffer could not be written")
    if not _write_barrier(mem, offs, global_state, buffer_addr, marked_off, gcstate):
        raise ValueError("getgc: the result buffer barrier failed")
    return count


def _pause_gc(mem, global_state, offs):
    threshold_off = offs.get("GlobalState.GcThreshold", 0x0)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x10)
    white_off = offs.get("GlobalState.CurrentWhite", 0x12)
    header_len = max(threshold_off + 8, white_off + 1)
    raw = mem.readbytes(global_state, header_len)
    if len(raw) < header_len:
        raise ValueError("getgc: the GC state is unreadable")
    saved_threshold = struct.unpack_from("<Q", raw, threshold_off)[0]
    saved_disabled = raw[disabled_off]
    if not mem.writebytes(global_state + disabled_off, b"\x01"):
        raise ValueError("getgc: the GC could not be paused")
    if not mem.writebytes(global_state + threshold_off, b"\xff" * 8):
        mem.writebytes(global_state + disabled_off, bytes([saved_disabled]))
        raise ValueError("getgc: the GC could not be paused")
    return saved_threshold, saved_disabled


def _restore_gc(mem, global_state, offs, saved_threshold, saved_disabled):
    threshold_off = offs.get("GlobalState.GcThreshold", 0x0)
    total_off = offs.get("GlobalState.TotalBytes", 0x8)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x10)
    raw_total = mem.readbytes(global_state + total_off, 8)
    total = struct.unpack("<Q", raw_total)[0] if len(raw_total) >= 8 else 0
    headroom = total + (1 << 20)
    if headroom > 0xFFFFFFFFFFFFFFFF:
        headroom = 0xFFFFFFFFFFFFFFFF
    threshold = saved_threshold if saved_threshold > headroom else headroom
    error = ""
    if not mem.writebytes(global_state + threshold_off, struct.pack("<Q", threshold)):
        error = "getgc: the GC threshold could not be restored"
    if not mem.writebytes(global_state + disabled_off, bytes([saved_disabled])):
        error = error or "getgc: the GC state could not be restored"
    return error


def _collect_state(mem, root, offs, core, include_tables, capacity, marker):
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return None
    global_state = info["global"]
    state_off = offs.get("GlobalState.GcState", 0x11)
    white_off = offs.get("GlobalState.CurrentWhite", 0x12)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x10)
    threshold_off = offs.get("GlobalState.GcThreshold", 0x0)
    saved_threshold, saved_disabled = _pause_gc(mem, global_state, offs)
    restore_error = ""
    count = 0
    try:
        deadline = time.monotonic() + 2.0
        while True:
            raw_state = mem.readbytes(global_state + state_off, 1)
            if len(raw_state) < 1:
                raise ValueError("getgc: the GC state is unreadable")
            if raw_state[0] != 3:
                break
            if time.monotonic() >= deadline:
                raise ValueError("getgc: the GC is busy")
            time.sleep(0.001)
        mem.writebytes(global_state + disabled_off, b"\x01")
        mem.writebytes(global_state + threshold_off, b"\xff" * 8)
        for attempt in range(2):
            raw = mem.readbytes(global_state + disabled_off, white_off - disabled_off + 1)
            if len(raw) < white_off - disabled_off + 1:
                raise ValueError("getgc: the GC color is unreadable")
            gcstate = raw[state_off - disabled_off]
            white = raw[white_off - disabled_off]
            try:
                count = _collect_gc_pages(
                    mem,
                    global_state,
                    offs,
                    white,
                    include_tables,
                    capacity,
                    marker,
                    gcstate,
                )
            except _BufferMissing:
                if attempt == 1:
                    raise
                time.sleep(0.005)
                continue
            raw_after = mem.readbytes(global_state + state_off, 2)
            if (
                len(raw_after) == 2
                and raw_after[0] == gcstate
                and raw_after[1] == white
            ):
                break
            if attempt == 1:
                raise ValueError("getgc: the heap changed during collection")
    finally:
        restore_error = _restore_gc(
            mem, global_state, offs, saved_threshold, saved_disabled
        )
    if restore_error:
        raise ValueError(restore_error)
    return count


def collect_gc_objects(mem, root, offs, include_tables, capacity, marker):
    if not mem or not root or not getattr(root, "addr", 0):
        raise ValueError("getgc: the executor is not attached")
    available = False
    for core in (True, False):
        try:
            result = _collect_state(mem, root, offs, core, include_tables, capacity, marker)
        except _BufferMissing:
            available = True
            continue
        if result is None:
            continue
        available = True
        return result
    if not available:
        raise ValueError("getgc: the Lua state is unavailable")
    raise ValueError("getgc: the result buffer was not found")


def walk_running_scripts(mem, root, offs, include_core=False, max_pages=4096):
    if not mem or root is None or not getattr(root, "addr", 0):
        return []
    vms = []
    seen_globals = set()
    main_info = vm_state(mem, root, offs, core=False)
    if main_info is not None and main_info["global"] not in seen_globals:
        seen_globals.add(main_info["global"])
        vms.append(main_info)
    if include_core:
        core_info = vm_state(mem, root, offs, core=True)
        if core_info is not None and core_info["global"] not in seen_globals:
            seen_globals.add(core_info["global"])
            vms.append(core_info)

    seen_scripts = set()
    addresses = []
    global_off = offs.get("LuaState.Global", 0x20)
    userdata_off = offs.get("LuaState.Userdata", 0x10)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    for info in vms:
        global_state = info["global"]
        for obj_addr, region, offset in _iter_gc_objects(mem, global_state, offs, max_pages=max_pages):
            if offset + 0x28 > len(region):
                continue
            if region[offset] != LUA_TTHREAD:
                continue
            if _is_dead(info, region[offset + marked_off]):
                continue
            thread_global = struct.unpack_from("<Q", region, offset + global_off)[0]
            if thread_global != global_state:
                continue
            userdata = struct.unpack_from("<Q", region, offset + userdata_off)[0]
            script = _read_weak_ptr(mem, userdata, offs)
            if not script or script in seen_scripts:
                continue
            if not _valid_ptr(obj_addr):
                continue
            seen_scripts.add(script)
            addresses.append(script)

    valid = []
    for addr in addresses:
        try:
            kind = _classname(mem, offs, addr)
        except Exception:
            continue
        if kind in SCRIPT_CLASSES:
            valid.append(addr)
    return valid


def _classname(mem, offs, addr):
    from .instance import instance

    return instance(mem, offs, addr).classname()


def walk_gc_instances(mem, root, offs, max_pages=4096):
    if not mem or root is None or not getattr(root, "addr", 0):
        return []
    info = vm_state(mem, root, offs, core=False)
    if info is None:
        return []
    len_off = offs.get("Udata.Length", 0x4)
    data_off = offs.get("Udata.Data", 0x10)
    global_off = offs.get("LuaState.Global", 0x20)
    seen = set()
    results = []
    for obj_addr, region, offset in _iter_gc_objects(mem, info["global"], offs, max_pages=max_pages):
        if offset + data_off + 16 > len(region):
            continue
        if region[offset] != LUA_TUSERDATA:
            continue
        if struct.unpack_from("<i", region, offset + len_off)[0] != 16:
            continue
        inst_ptr, ctrl_ptr = struct.unpack_from("<QQ", region, offset + data_off)
        if inst_ptr in seen or not _valid_ptr(inst_ptr) or not _valid_ptr(ctrl_ptr):
            continue
        weak = mem.readbytes(inst_ptr + 0x8, 16)
        if len(weak) < 16:
            continue
        w_ptr, w_ctrl = struct.unpack("<QQ", weak)
        if w_ptr != inst_ptr or w_ctrl != ctrl_ptr:
            continue
        uses = mem.readint(ctrl_ptr + 0x8)
        if uses > 0:
            seen.add(inst_ptr)
            results.append((inst_ptr, ctrl_ptr))
    return results


def find_object_value_offset(mem, ov_addr, target_addr):
    if not mem or not ov_addr or not target_addr:
        return 0
    buf = mem.readbytes(ov_addr + 0x80, 0x100)
    if len(buf) < 16:
        return 0
    for off in range(0, len(buf) - 15, 8):
        ptr, ctrl = struct.unpack_from("<QQ", buf, off)
        if ptr == target_addr and _valid_ptr(ctrl):
            return 0x80 + off
    return 0


def write_object_value(mem, ov_addr, value_off, inst_ptr, ctrl_ptr):
    if not mem or not ov_addr or not value_off:
        return False
    counts = mem.readbytes(ctrl_ptr + 0x8, 8)
    if len(counts) < 8:
        return False
    uses, weaks = struct.unpack("<ii", counts)
    if uses <= 0 or weaks <= 0:
        return False
    if not mem.writeint(ctrl_ptr + 0xC, weaks + 1):
        return False
    return mem.writebytes(ov_addr + value_off, struct.pack("<QQ", inst_ptr, ctrl_ptr))
