import struct
import time

LUA_TNIL = 0
LUA_TUSERDATA = 8
LUA_TTHREAD = 9
SCRIPT_CLASSES = ("LocalScript", "ModuleScript", "Script", "CoreScript")
_MIN_PTR = 0x10000
_MAX_PTR = 0x7FFFFFFFFFFF
_GC_BUSY_TIMEOUT = 30.0


def _valid_ptr(addr):
    return _MIN_PTR <= addr <= _MAX_PTR


def decrypt_lua_state(mem, script_context_addr, offs, state_off=None):
    if not mem or not script_context_addr:
        return 0
    enc_off = state_off if state_off is not None else offs.ScriptContext.EncryptedState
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
    state_off = offs.ScriptContext.CoreEncryptedState if core else offs.ScriptContext.EncryptedState
    lua_state = decrypt_lua_state(mem, sc.addr, offs, state_off)
    if not _valid_ptr(lua_state):
        return None
    global_state = mem.readptr(lua_state + offs.LuaState.Global)
    if not _valid_ptr(global_state):
        return None
    mainthread = mem.readptr(global_state + offs.GlobalState.MainThread)
    raw_color = mem.readbytes(global_state + offs.GlobalState.GcState, 2)
    gcstate = raw_color[0] if len(raw_color) >= 1 else 0
    currentwhite = raw_color[1] if len(raw_color) >= 2 else 0
    return {
        "lua_state": lua_state,
        "global": global_state,
        "mainthread": mainthread if _valid_ptr(mainthread) else lua_state,
        "gcstate": gcstate,
        "currentwhite": currentwhite,
    }


def is_module_loaded(mem, instance_addr, offs, mainthread, any_vm=False):
    if not mem or not _valid_ptr(instance_addr) or not _valid_ptr(mainthread):
        return False
    state_base = offs.ModuleScript.ModuleVmStates
    result_off = offs.ModuleScript.State - state_base
    others_rel = offs.ModuleScript.Others - state_base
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
    head_off = offs.ModuleStateMap.Head
    count_off = offs.ModuleStateMap.Count
    states = mem.readbytes(map_base, max(head_off + 8, count_off + 8))
    if len(states) < count_off + 8:
        return False
    head = struct.unpack_from("<Q", states, head_off)[0]
    count = struct.unpack_from("<Q", states, count_off)[0]
    if not _valid_ptr(head) or count > 4096:
        return False
    node_next_off = offs.ModuleStateNode.Next
    node_vm_off = offs.ModuleStateNode.Vm
    node_status_off = offs.ModuleStateNode.Status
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
    list_next_off = offs.LuaPage.ListNext
    page_size_off = offs.LuaPage.PageSize
    block_size_off = offs.LuaPage.BlockSize
    free_next_off = offs.LuaPage.FreeNext
    busy_off = offs.LuaPage.BusyBlocks
    flags_off = offs.LuaPage.Flags
    data_off = offs.LuaPage.Data

    for page_off in (
        offs.GlobalState.AllGcPages,
        offs.GlobalState.AllGcPagesCage,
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
    script_off = offs.RobloxExtraSpace.Script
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


def _dead_bits(currentwhite, gcstate=-1):
    white = currentwhite & 3
    if gcstate == 3:
        return white
    return white ^ 3


def _is_dead(global_info, marked):
    other = _dead_bits(
        global_info.get("currentwhite", 0), global_info.get("gcstate", -1)
    )
    return (marked & 0x0B) == other


class _BufferMissing(Exception):
    pass


def _write_barrier(mem, offs, global_state, table_addr, marked_off, gcstate=1):
    raw = mem.readbytes(table_addr + marked_off, 1)
    if len(raw) < 1 or not (raw[0] & 0x04):
        return True
    gray_off = offs.GlobalState.GrayAgain
    gclist_off = offs.LuaTable.GcList
    head = mem.readptr(global_state + gray_off)
    if not mem.writeptr(table_addr + gclist_off, head):
        return False
    if not mem.writeptr(global_state + gray_off, table_addr):
        return False
    return mem.writeuint8(table_addr + marked_off, raw[0] & 0xFB)


def _collect_root_priority(mem, offs, threads, currentwhite, buffer_addr, gcstate=1):
    stack_off = offs.LuaState.Stack
    top_off = offs.LuaState.Top
    stack_last_off = offs.LuaState.StackLast
    tt_off = offs.TValue.Type
    header_len = max(stack_off + 8, top_off + 8, stack_last_off + 8)
    other = _dead_bits(currentwhite, gcstate)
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


def _collect_gc_pages(mem, global_state, offs, currentwhite, include_tables, capacity, marker, gcstate=1, root_protos=None):
    list_next_off = offs.LuaPage.ListNext
    page_size_off = offs.LuaPage.PageSize
    block_size_off = offs.LuaPage.BlockSize
    free_next_off = offs.LuaPage.FreeNext
    busy_off = offs.LuaPage.BusyBlocks
    flags_off = offs.LuaPage.Flags
    data_off = offs.LuaPage.Data
    size_off = offs.LuaTable.SizeArray
    array_off = offs.LuaTable.Array
    marked_off = offs.LuaObject.Marked
    marker_bits = struct.unpack("<Q", struct.pack("<d", float(marker)))[0]
    other = _dead_bits(currentwhite, gcstate)
    limit = capacity
    functions = []
    tables = []
    userdatas = []
    seen = set()
    buffer_addr = 0
    buffer_array = 0
    threads = []
    root_upvalues = []
    root_closures = 0
    max_pages = 16384
    header_len = data_off + 8
    class_count = offs.GlobalState.GcSizeClasses
    closure_is_c = offs.Closure.IsC
    closure_nups = offs.Closure.NuPvalues
    closure_proto = offs.Closure.Proto
    closure_uprefs = offs.Closure.UpRefs

    def scan_page(page):
        nonlocal buffer_addr, buffer_array, root_closures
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
                if (
                    root_protos is not None
                    and root_closures < 0x10000
                    and block_size >= closure_proto + 8
                    and offset + closure_proto + 8 <= region_len
                    and region[offset + closure_is_c] == 0
                ):
                    proto = struct.unpack_from("<Q", region, offset + closure_proto)[0]
                    if proto in root_protos:
                        root_closures += 1
                        nups = region[offset + closure_nups]
                        if (
                            nups <= 0x40
                            and closure_uprefs + nups * 16 <= block_size
                            and offset + closure_uprefs + nups * 16 <= region_len
                            and len(root_upvalues) < 0x20000
                        ):
                            for index in range(nups):
                                slot = offset + closure_uprefs + index * 16
                                raw = region[slot:slot + 16]
                                payload, slot_tag = _tvalue_parts(raw)
                                if slot_tag == LUA_TUPVAL and _valid_ptr(payload):
                                    root_upvalues.append(payload)
                if len(functions) < limit:
                    functions.append(addr)
            elif tag == 8:
                if len(userdatas) < limit:
                    userdatas.append(addr)

    free_cursors = []
    for free_off in (
        offs.GlobalState.FreeGcPages,
        offs.GlobalState.FreeGcPagesCage,
    ):
        if not free_off or class_count <= 0:
            continue
        heads = mem.readbytes(global_state + free_off, class_count * 8)
        for index in range(len(heads) // 8):
            candidate = struct.unpack_from("<Q", heads, index * 8)[0]
            if _valid_ptr(candidate):
                free_cursors.append(candidate)
    page_next_off = offs.LuaPage.Next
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
        offs.GlobalState.AllGcPages,
        offs.GlobalState.AllGcPagesCage,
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
        mem, offs, threads, currentwhite, buffer_addr, gcstate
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

    root_tables = set()
    if root_protos is not None:
        seen_upvals = set()
        for upvalue in root_upvalues:
            if upvalue in seen_upvals:
                continue
            seen_upvals.add(upvalue)
            head = mem.readbytes(upvalue, 1)
            if len(head) < 1 or head[0] != LUA_TUPVAL:
                continue
            target = mem.readptr(upvalue + offs.UpVal.Value)
            if not _valid_ptr(target):
                continue
            raw = mem.readbytes(target, 16)
            payload, tag = _tvalue_parts(raw)
            if tag == LUA_TTABLE and _valid_ptr(payload):
                root_tables.add(payload)
        safety = _Safety(mem, offs, root_protos, root_tables)
        functions = [
            address for address in functions if safety.closure_collectible(address)
        ]
        if include_tables:
            tables = [
                address for address in tables if not safety.table_unsafe(address)
            ]
        userdatas = [
            address for address in userdatas if not safety.userdata_unsafe(address)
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


def _pause_gc(mem, global_state, offs, context="getgc"):
    threshold_off = offs.GlobalState.GcThreshold
    disabled_off = offs.GlobalState.GcDisabled
    white_off = offs.GlobalState.CurrentWhite
    header_len = max(threshold_off + 8, white_off + 1)
    raw = mem.readbytes(global_state, header_len)
    if len(raw) < header_len:
        raise ValueError(context + ": the GC state is unreadable")
    saved_threshold = struct.unpack_from("<Q", raw, threshold_off)[0]
    saved_disabled = raw[disabled_off]
    if not mem.writebytes(global_state + disabled_off, b"\x01"):
        raise ValueError(context + ": the GC could not be paused")
    if not mem.writebytes(global_state + threshold_off, b"\xff" * 8):
        mem.writebytes(global_state + disabled_off, bytes([saved_disabled]))
        raise ValueError(context + ": the GC could not be paused")
    return saved_threshold, saved_disabled


def _gc_atomic_active(mem, global_state, offs, context):
    raw = mem.readbytes(global_state + offs.GlobalState.GcStartTimestamp, 16)
    if len(raw) < 16:
        raise ValueError(context + ": the GC state is unreadable")
    start, atomic_start = struct.unpack("<dd", raw)
    if start != start or atomic_start != atomic_start:
        return True
    return atomic_start > 0.0 and atomic_start > start


def _wait_gc_pause(mem, global_state, offs, context="getgc"):
    disabled_off = offs.GlobalState.GcDisabled
    threshold_off = offs.GlobalState.GcThreshold
    state_off = offs.GlobalState.GcState
    deadline = time.monotonic() + _GC_BUSY_TIMEOUT
    while True:
        raw = mem.readbytes(global_state + state_off, 2)
        if len(raw) < 2:
            raise ValueError(context + ": the GC state is unreadable")
        if raw[0] != 3:
            break
        if not _gc_atomic_active(mem, global_state, offs, context):
            time.sleep(0.002)
            raw = mem.readbytes(global_state + state_off, 2)
            if len(raw) < 2:
                raise ValueError(context + ": the GC state is unreadable")
            if raw[0] != 3 or not _gc_atomic_active(
                mem, global_state, offs, context
            ):
                break
        if time.monotonic() >= deadline:
            raise ValueError(context + ": the GC is busy")
        time.sleep(0.001)
    if not mem.writebytes(global_state + disabled_off, b"\x01"):
        raise ValueError(context + ": the GC could not be paused")
    if not mem.writebytes(global_state + threshold_off, b"\xff" * 8):
        raise ValueError(context + ": the GC could not be paused")
    raw = mem.readbytes(global_state + state_off, 2)
    if len(raw) < 2:
        raise ValueError(context + ": the GC state is unreadable")
    return raw[0], raw[1]


def _restore_gc(mem, global_state, offs, saved_threshold, saved_disabled, context="getgc"):
    threshold_off = offs.GlobalState.GcThreshold
    total_off = offs.GlobalState.TotalBytes
    disabled_off = offs.GlobalState.GcDisabled
    raw_total = mem.readbytes(global_state + total_off, 8)
    total = struct.unpack("<Q", raw_total)[0] if len(raw_total) >= 8 else 0
    headroom = total + (1 << 20)
    if headroom > 0xFFFFFFFFFFFFFFFF:
        headroom = 0xFFFFFFFFFFFFFFFF
    threshold = saved_threshold if saved_threshold > headroom else headroom
    error = ""
    if not mem.writebytes(global_state + threshold_off, struct.pack("<Q", threshold)):
        error = context + ": the GC threshold could not be restored"
    if not mem.writebytes(global_state + disabled_off, bytes([saved_disabled])):
        error = error or (context + ": the GC state could not be restored")
    return error


def _collect_state(mem, root, offs, core, include_tables, capacity, marker, root_proto=None):
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return None
    global_state = info["global"]
    state_off = offs.GlobalState.GcState
    saved_threshold, saved_disabled = _pause_gc(mem, global_state, offs)
    restore_error = ""
    count = 0
    try:
        root_protos = None
        if root_proto is not None:
            root_protos = _proto_tree(mem, offs, root_proto, "getgc")
        for attempt in range(2):
            gcstate, white = _wait_gc_pause(
                mem, global_state, offs, "getgc"
            )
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
                    root_protos,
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


def collect_gc_objects(mem, root, offs, include_tables, capacity, marker, root_proto=None):
    if not mem or not root or not getattr(root, "addr", 0):
        raise ValueError("getgc: the executor is not attached")
    available = False
    for core in (True, False):
        try:
            result = _collect_state(
                mem, root, offs, core, include_tables, capacity, marker, root_proto
            )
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
    global_off = offs.LuaState.Global
    userdata_off = offs.LuaState.Userdata
    marked_off = offs.LuaObject.Marked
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
    len_off = offs.Udata.Length
    data_off = offs.Udata.Data
    global_off = offs.LuaState.Global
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


LUA_TBOOLEAN = 1
LUA_TNUMBER = 3
LUA_TSTRING = 5
LUA_TTABLE = 6
LUA_TFUNCTION = 7
LUA_TTHREAD = 9
LUA_TBUFFER = 10
LUA_TCLASS = 11
LUA_TOBJECT = 12
LUA_TDEADKEY = 13
LUA_TPROTO = 14
LUA_TUPVAL = 15
LUA_TAG_COUNT = 13


def _tvalue_parts(raw):
    if len(raw) < 16:
        return 0, -1
    payload = struct.unpack_from("<Q", raw, 0)[0]
    tag = struct.unpack_from("<i", raw, 12)[0]
    return payload, tag


def _constant_value(raw):
    if len(raw) < 16:
        return b"\x00" * 16
    _payload, tag = _tvalue_parts(raw)
    if (
        tag == LUA_TTABLE
        or tag == LUA_TFUNCTION
        or tag == LUA_TOBJECT
        or tag >= LUA_TDEADKEY
    ):
        return b"\x00" * 16
    return raw


def _debug_vms(mem, root, offs):
    result = []
    seen = set()
    for core in (True, False):
        try:
            info = vm_state(mem, root, offs, core=core)
        except Exception:
            info = None
        if info is None:
            continue
        key = info.get("global")
        if not key or key in seen:
            continue
        seen.add(key)
        result.append(info)
    return result


def _scan_markers(mem, info, offs, wanted, found, capacities):
    global_state = info["global"]
    list_next_off = offs.LuaPage.ListNext
    page_size_off = offs.LuaPage.PageSize
    block_size_off = offs.LuaPage.BlockSize
    free_next_off = offs.LuaPage.FreeNext
    busy_off = offs.LuaPage.BusyBlocks
    flags_off = offs.LuaPage.Flags
    data_off = offs.LuaPage.Data
    size_off = offs.LuaTable.SizeArray
    array_off = offs.LuaTable.Array
    marked_off = offs.LuaObject.Marked
    table_size = offs.LuaTable.Size
    class_count = offs.GlobalState.GcSizeClasses
    other = _dead_bits(
        info.get("currentwhite", 0), info.get("gcstate", -1)
    )
    seen = set()
    max_pages = 16384
    header_len = data_off + 8

    def remaining():
        return len(found) < len(wanted)

    def scan_page(page):
        if not _valid_ptr(page) or page in seen or len(seen) >= max_pages or not remaining():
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
        if block_size != table_size or busy_blocks <= 0:
            return
        if page_size < 0x100 or page_size > 0x1000000 or table_size > page_size - data_off:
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
        if start >= finish or finish > 0x1000000:
            return
        if flags == 1:
            data = struct.unpack_from("<Q", header, data_off)[0]
        else:
            data = page + data_off
        if not _valid_ptr(data):
            return
        region = mem.readbytes(data, finish)
        region_len = len(region)
        if region_len <= start + 3:
            return
        for offset in range(start, finish, block_size):
            if not remaining():
                break
            if offset + table_size > region_len:
                break
            if region[offset] != LUA_TTABLE:
                continue
            if (region[offset + marked_off] & 0x0B) == other:
                continue
            size = struct.unpack_from("<i", region, offset + size_off)[0]
            if size not in capacities:
                continue
            array = struct.unpack_from("<Q", region, offset + array_off)[0]
            if not _valid_ptr(array):
                continue
            head = mem.readbytes(array, 16)
            if len(head) < 16:
                continue
            marker = wanted.get(head[:8])
            if marker is None or marker in found:
                continue
            if struct.unpack_from("<i", head, 12)[0] != LUA_TNUMBER:
                continue
            found[marker] = {
                "table": data + offset,
                "array": array,
                "size": size,
                "vm": info,
            }

    free_cursors = []
    for free_off in (
        offs.GlobalState.FreeGcPages,
        offs.GlobalState.FreeGcPagesCage,
    ):
        if not free_off or class_count <= 0:
            continue
        heads = mem.readbytes(global_state + free_off, class_count * 8)
        for index in range(len(heads) // 8):
            candidate = struct.unpack_from("<Q", heads, index * 8)[0]
            if _valid_ptr(candidate):
                free_cursors.append(candidate)
    page_next_off = offs.LuaPage.Next
    for _ in range(4):
        if not remaining():
            break
        following = []
        for page in free_cursors:
            if not remaining() or len(seen) >= max_pages:
                break
            nxt = mem.readptr(page + page_next_off) if _valid_ptr(page) else 0
            scan_page(page)
            if _valid_ptr(nxt) and nxt not in seen:
                following.append(nxt)
        if not remaining() or len(seen) >= max_pages:
            break
        free_cursors = following
    for root_off in (
        offs.GlobalState.AllGcPages,
        offs.GlobalState.AllGcPagesCage,
    ):
        if not root_off or not remaining() or len(seen) >= max_pages:
            continue
        page = mem.readptr(global_state + root_off)
        traversed = set()
        while _valid_ptr(page) and page not in traversed and len(seen) < max_pages and remaining():
            traversed.add(page)
            nxt = mem.readptr(page + list_next_off)
            scan_page(page)
            page = nxt


class _DebugGc:
    def __init__(self, mem, global_state, offs):
        self.mem = mem
        self.global_state = global_state
        self.offs = offs
        self.gcstate = 0
        self.currentwhite = 0
        self.saved_threshold = 0
        self.saved_disabled = 0
        self.paused = False

    def pause(self):
        self.saved_threshold, self.saved_disabled = _pause_gc(
            self.mem, self.global_state, self.offs, "debug"
        )
        self.paused = True
        try:
            self.gcstate, self.currentwhite = _wait_gc_pause(
                self.mem, self.global_state, self.offs, "debug"
            )
        except BaseException:
            self.restore()
            raise

    def restore(self):
        if not self.paused:
            return ""
        self.paused = False
        return _restore_gc(
            self.mem,
            self.global_state,
            self.offs,
            self.saved_threshold,
            self.saved_disabled,
            "debug",
        )


def _debug_markers(body, count):
    token = body.get("token", "")
    if not isinstance(token, str):
        raise ValueError("debug: invalid channel token")
    compact = token.replace("-", "")
    if len(compact) != 32:
        raise ValueError("debug: invalid channel token")
    markers = []
    try:
        for index in range(count):
            markers.append(int(compact[index * 8:(index + 1) * 8], 16))
    except ValueError:
        raise ValueError("debug: invalid channel token") from None
    if len(set(markers)) != count:
        raise ValueError("debug: invalid channel token")
    capacities = body.get("capacities")
    if not isinstance(capacities, list) or len(capacities) != count:
        raise ValueError("debug: invalid channel capacities")
    caps = []
    for value in capacities:
        if isinstance(value, bool):
            raise ValueError("debug: invalid channel capacities")
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        if not isinstance(value, int) or value < 1 or value > 0x100000:
            raise ValueError("debug: invalid channel capacities")
        caps.append(value)
    return markers, caps


def _debug_run(mem, root, offs, body, count, callback):
    if not isinstance(body, dict):
        raise ValueError("debug: invalid request")
    markers, caps = _debug_markers(body, count)
    vms = _debug_vms(mem, root, offs)
    if not vms:
        raise ValueError("debug: the Lua state is unavailable")
    guards = []
    failure = None
    try:
        for info in vms:
            guard = _DebugGc(mem, info["global"], offs)
            guard.pause()
            info["currentwhite"] = guard.currentwhite
            info["gcstate"] = guard.gcstate
            guards.append(guard)
        wanted = {}
        for marker in markers:
            wanted[struct.pack("<d", float(marker))] = marker
        found = {}
        capacity_set = set(caps)
        for info in vms:
            if len(found) == len(markers):
                break
            _scan_markers(mem, info, offs, wanted, found, capacity_set)
        if len(found) != len(markers):
            raise ValueError("debug: the channel was not found")
        channels = [found[marker] for marker in markers]
        vm = channels[0]["vm"]
        for channel in channels[1:]:
            if channel["vm"]["global"] != vm["global"]:
                raise ValueError("debug: the channels are in different Lua states")
        guard = next(
            guard
            for guard, info in zip(guards, vms)
            if info["global"] == vm["global"]
        )
        result = callback(channels, vm, guard)
    except BaseException as problem:
        failure = problem
        raise
    finally:
        problem = ""
        for guard in reversed(guards):
            text = guard.restore()
            if text and not problem:
                problem = text
        if problem and failure is None:
            raise ValueError(problem)
    return result


def _channel_read(mem, channel, slot=2):
    raw = mem.readbytes(channel["array"] + (slot - 1) * 16, 16)
    if len(raw) < 16:
        raise ValueError("debug: the channel value could not be read")
    return raw


def _channel_write(mem, offs, guard, channel, raw, slot=2):
    address = channel["array"] + (slot - 1) * 16
    if not mem.writebytes(address, raw):
        raise ValueError("debug: the channel value could not be written")
    marked_off = offs.LuaObject.Marked
    if not _write_barrier(
        mem, offs, guard.global_state, channel["table"], marked_off, guard.gcstate
    ):
        raise ValueError("debug: the channel barrier failed")


def _gray_container(mem, offs, guard, addr):
    if not _valid_ptr(addr):
        return True
    head = mem.readbytes(addr, 3)
    if len(head) < 3:
        return False
    tt = head[0]
    if tt == LUA_TTABLE:
        gclist_off = offs.LuaTable.GcList
    elif tt in (LUA_TFUNCTION, 11, 12):
        gclist_off = offs.Closure.GcList
    elif tt == LUA_TTHREAD:
        gclist_off = offs.LuaState.GcList
    elif tt == LUA_TPROTO:
        gclist_off = offs.Proto.GcList
    else:
        return True
    marked = head[2]
    if not (marked & 0x04):
        return True
    gray_off = offs.GlobalState.GrayAgain
    old = mem.readptr(guard.global_state + gray_off)
    if not mem.writeptr(addr + gclist_off, old):
        return False
    if not mem.writeptr(guard.global_state + gray_off, addr):
        return False
    return mem.writeuint8(addr + 2, marked & 0xFB)


def _barrier_upvalue(mem, offs, guard, closure_addr, container):
    if container == 0:
        return True
    if container > 0:
        head = mem.readbytes(container + 2, 1)
        if len(head) < 1:
            return False
        if not (head[0] & 0x03):
            newmark = (head[0] & 0xF8) | (guard.currentwhite & 0x03)
            if not mem.writeuint8(container + 2, newmark):
                return False
    return _gray_container(mem, offs, guard, closure_addr)


def _closure_fields(mem, offs, closure_addr):
    is_c = mem.readbytes(closure_addr + offs.Closure.IsC, 1)
    count = mem.readbytes(closure_addr + offs.Closure.NuPvalues, 1)
    if len(is_c) < 1 or len(count) < 1:
        raise ValueError("debug: the closure could not be read")
    return is_c[0] != 0, count[0]


def _closure_proto(mem, offs, closure_addr):
    is_c, _count = _closure_fields(mem, offs, closure_addr)
    if is_c:
        raise ValueError("debug: C closures carry no prototype")
    proto = mem.readptr(closure_addr + offs.Closure.Proto)
    if not _valid_ptr(proto):
        raise ValueError("debug: the closure has no prototype")
    return proto


def _proto_constants(mem, offs, proto):
    base = mem.readptr(proto + offs.Proto.Constants)
    raw = mem.readbytes(proto + offs.Proto.SizeK, 4)
    if len(raw) < 4:
        raise ValueError("debug: the prototype constants could not be read")
    count = struct.unpack("<i", raw)[0]
    if count < 0 or count > 0x100000 or (count > 0 and not _valid_ptr(base)):
        raise ValueError("debug: the prototype constants could not be read")
    return base, count


def _proto_children(mem, offs, proto):
    raw = mem.readbytes(proto + offs.Proto.SizeChildren, 4)
    if len(raw) < 4:
        raise ValueError("debug.getproto: the nested prototypes could not be read")
    count = struct.unpack("<i", raw)[0]
    if count < 0 or count > 0x10000:
        raise ValueError("debug.getproto: the nested prototypes could not be read")
    children = mem.readptr(proto + offs.Proto.Children)
    if count > 0 and not _valid_ptr(children):
        raise ValueError("debug.getproto: the nested prototypes could not be read")
    return children, count


def _parse_root_value(body, context="debug"):
    if not isinstance(body, dict):
        return None
    if "root" not in body or body.get("root") is None:
        return None
    value = body.get("root")
    if isinstance(value, bool):
        raise ValueError(context + ": internal root is unavailable")
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if not isinstance(value, int) or not _valid_ptr(value):
        raise ValueError(context + ": internal root is unavailable")
    return value


def _proto_tree(mem, offs, root, context="debug"):
    if not _valid_ptr(root):
        raise ValueError(context + ": internal root is unavailable")
    state = (getattr(mem, "pid", 0), getattr(mem, "base", 0), root)
    cached = getattr(mem, "_proto_tree_cache", None)
    if cached is not None and cached[0] == state:
        head = mem.readbytes(root, 1)
        if len(head) == 1 and head[0] == LUA_TPROTO:
            return cached[1]
    seen = set()
    pending = [root]
    while pending:
        proto = pending.pop()
        if proto in seen:
            continue
        if len(seen) >= 0x20000:
            raise ValueError(context + ": too many internal prototypes")
        head = mem.readbytes(proto, 1)
        if len(head) < 1 or head[0] != LUA_TPROTO:
            raise ValueError(context + ": internal root is unavailable")
        seen.add(proto)
        try:
            children, count = _proto_children(mem, offs, proto)
        except ValueError:
            raise ValueError(context + ": internal root is unavailable") from None
        for position in range(count):
            child = mem.readptr(children + position * 8)
            if not _valid_ptr(child):
                raise ValueError(context + ": internal root is unavailable")
            pending.append(child)
    try:
        mem._proto_tree_cache = (state, seen)
    except Exception:
        pass
    return seen


class _Safety:
    def __init__(self, mem, offs, root_protos, internal_tables=None):
        self.mem = mem
        self.offs = offs
        self.root_protos = root_protos
        self.internal_tables = internal_tables if internal_tables is not None else set()
        self.cache = {}
        self.max_visited = 0x10000
        self.max_cells = 0x400000

    def closure_internal(self, address):
        if not _valid_ptr(address):
            return True
        head = self.mem.readbytes(address, 1)
        if len(head) < 1 or head[0] != LUA_TFUNCTION:
            return False
        is_c = self.mem.readbytes(
            address + self.offs.Closure.IsC, 1
        )
        if len(is_c) < 1:
            return True
        if is_c[0] != 0:
            return False
        proto = self.mem.readptr(address + self.offs.Closure.Proto)
        if not _valid_ptr(proto):
            return True
        return proto in self.root_protos

    def shell_internal(self, address):
        if not _valid_ptr(address):
            return True
        head = self.mem.readbytes(address, 1)
        if len(head) < 1 or head[0] != LUA_TFUNCTION:
            return True
        is_c = self.mem.readbytes(
            address + self.offs.Closure.IsC, 1
        )
        if len(is_c) < 1 or is_c[0] != 0:
            return True
        proto = self.mem.readptr(address + self.offs.Closure.Proto)
        if proto == 0:
            return False
        if not _valid_ptr(proto):
            return True
        proto_head = self.mem.readbytes(proto, 1)
        if len(proto_head) < 1 or proto_head[0] != LUA_TPROTO:
            return True
        return proto in self.root_protos

    def closure_collectible(self, address):
        if not _valid_ptr(address):
            return False
        head = self.mem.readbytes(address, 1)
        if len(head) < 1 or head[0] != LUA_TFUNCTION:
            return False
        is_c = self.mem.readbytes(
            address + self.offs.Closure.IsC, 1
        )
        if len(is_c) < 1 or is_c[0] != 0:
            return False
        proto = self.mem.readptr(address + self.offs.Closure.Proto)
        if not _valid_ptr(proto):
            return False
        return proto not in self.root_protos

    def userdata_unsafe(self, address):
        if not _valid_ptr(address):
            return True
        head = self.mem.readbytes(address, 1)
        if len(head) < 1 or head[0] != LUA_TUSERDATA:
            return True
        meta, _scheme = _userdata_metatable(self.mem, self.offs, address, "getgc")
        if not meta:
            return False
        return self.table_unsafe(meta)

    def proto_internal(self, proto):
        return proto in self.root_protos

    def value_unsafe(self, raw):
        if len(raw) < 16:
            return True
        payload, tag = _tvalue_parts(raw)
        if tag == LUA_TTABLE:
            return self.table_unsafe(payload)
        if tag == LUA_TFUNCTION:
            return self.closure_internal(payload)
        if tag == LUA_TCLASS or tag == LUA_TOBJECT or tag >= LUA_TDEADKEY:
            return True
        return False

    def filter_tvalue(self, raw):
        if self.value_unsafe(raw):
            return b"\x00" * 16
        return raw

    def table_unsafe(self, address):
        if address in self.internal_tables:
            self.cache[address] = True
            return True
        cached = self.cache.get(address)
        if cached is not None:
            return cached
        if not _valid_ptr(address):
            return True
        mem = self.mem
        offs = self.offs
        size_off = offs.LuaTable.SizeArray
        lsize_off = offs.LuaTable.LSizeNode
        meta_off = offs.LuaTable.Metatable
        node_off = offs.LuaTable.Node
        array_off = offs.LuaTable.Array
        table_size = offs.LuaTable.Size
        pending = [address]
        visited = set()
        cells = 0
        unsafe = False

        def check_raw(raw):
            if len(raw) < 16:
                return True
            payload, tag = _tvalue_parts(raw)
            if tag == LUA_TTABLE:
                if payload in self.internal_tables:
                    return True
                if payload in self.cache:
                    return self.cache[payload]
                pending.append(payload)
                return False
            if tag == LUA_TFUNCTION:
                return self.closure_internal(payload)
            if tag == LUA_TCLASS or tag == LUA_TOBJECT or tag >= LUA_TDEADKEY:
                return True
            return False

        def check_key(key):
            key_tag = key[12] & 0x0F
            if key_tag == 0 or key_tag == LUA_TDEADKEY:
                return False
            if key_tag == LUA_TTABLE:
                payload = struct.unpack_from("<Q", key, 0)[0]
                if payload in self.internal_tables:
                    return True
                if payload in self.cache:
                    return self.cache[payload]
                pending.append(payload)
                return False
            if key_tag == LUA_TFUNCTION:
                payload = struct.unpack_from("<Q", key, 0)[0]
                return self.closure_internal(payload)
            if key_tag == LUA_TCLASS or key_tag == LUA_TOBJECT or key_tag >= LUA_TDEADKEY:
                return True
            return False

        while pending and not unsafe:
            current = pending.pop()
            if current in visited:
                continue
            if current in self.internal_tables:
                self.cache[current] = True
                unsafe = True
                break
            if current in self.cache:
                if self.cache[current]:
                    unsafe = True
                continue
            if len(visited) >= self.max_visited:
                unsafe = True
                break
            header = mem.readbytes(current, table_size)
            if len(header) < table_size or header[0] != LUA_TTABLE:
                unsafe = True
                break
            visited.add(current)
            meta = struct.unpack_from("<Q", header, meta_off)[0]
            if meta:
                meta_head = mem.readbytes(meta, 1)
                if len(meta_head) < 1 or meta_head[0] != LUA_TTABLE:
                    unsafe = True
                    break
                if meta in self.internal_tables:
                    unsafe = True
                    break
                if meta in self.cache:
                    if self.cache[meta]:
                        unsafe = True
                        break
                else:
                    pending.append(meta)
            size_array = struct.unpack_from("<i", header, size_off)[0]
            if size_array < 0 or size_array > 0x100000:
                unsafe = True
                break
            cells += size_array
            if cells > self.max_cells:
                unsafe = True
                break
            if size_array > 0:
                array = struct.unpack_from("<Q", header, array_off)[0]
                if not _valid_ptr(array):
                    unsafe = True
                    break
                blob = mem.readbytes(array, size_array * 16)
                if len(blob) < size_array * 16:
                    unsafe = True
                    break
                for position in range(0, len(blob), 16):
                    if check_raw(blob[position:position + 16]):
                        unsafe = True
                        break
                if unsafe:
                    break
            lsizenode = header[lsize_off]
            if lsizenode > 20:
                unsafe = True
                break
            if lsizenode > 0:
                node_count = 1 << lsizenode
                node_ptr = struct.unpack_from("<Q", header, node_off)[0]
                if not _valid_ptr(node_ptr):
                    unsafe = True
                    break
                cells += node_count
                if cells > self.max_cells:
                    unsafe = True
                    break
                nodes = mem.readbytes(node_ptr, node_count * 32)
                if len(nodes) < node_count * 32:
                    unsafe = True
                    break
                for position in range(0, len(nodes), 32):
                    if check_raw(nodes[position:position + 16]):
                        unsafe = True
                        break
                    key = nodes[position + 16:position + 32]
                    if check_key(key):
                        unsafe = True
                        break
                if unsafe:
                    break
        if not unsafe:
            for current in visited:
                self.cache[current] = False
        self.cache[address] = unsafe
        return unsafe


def _debug_safety(mem, offs, body, context="debug", internal_tables=None):
    root = _parse_root_value(body, context)
    if root is None:
        return None
    return _Safety(
        mem, offs, _proto_tree(mem, offs, root, context), internal_tables
    )


_MASK64 = 0xFFFFFFFFFFFFFFFF
_PROTO_META_SLOTS = 9


def _number_tvalue(value):
    return struct.pack("<d", float(value)) + b"\x00" * 4 + struct.pack("<i", LUA_TNUMBER)


def _string_tvalue(pointer):
    if not pointer:
        return b"\x00" * 16
    return struct.pack("<Q", pointer) + b"\x00" * 4 + struct.pack("<i", LUA_TSTRING)


def _decode_pointer(mem, addr, offset, scheme):
    stored = mem.readptr(addr + offset)
    field = addr + offset
    if scheme == "sub":
        value = (stored - field) & _MASK64
    elif scheme == "rsub":
        value = (field - stored) & _MASK64
    elif scheme == "xor":
        value = (stored ^ field) & _MASK64
    else:
        value = (stored + field) & _MASK64
    return value if _valid_ptr(value) else 0


def _string_pointer(mem, offs, pointer):
    if not _valid_ptr(pointer):
        return 0
    data_off = offs.TString.Data
    head = mem.readbytes(pointer, data_off)
    if len(head) < data_off or head[0] != LUA_TSTRING:
        return 0
    length = struct.unpack_from("<I", head, offs.TString.Length)[0]
    if length > 0x100000:
        return 0
    return pointer


def _proto_codehash(mem, offs, proto, sizecode):
    value = 2166136261
    if sizecode > 0:
        if sizecode > 0x100000:
            raise ValueError("debug: invalid prototype code size")
        code = mem.readptr(proto + offs.Proto.Code)
        if not _valid_ptr(code):
            raise ValueError("debug: the prototype code could not be read")
        blob = mem.readbytes(code, sizecode * 4)
        if len(blob) < sizecode * 4:
            raise ValueError("debug: the prototype code could not be read")
        for byte in blob:
            value ^= byte
            value = (value * 16777619) & 0xFFFFFFFF
    return value if value <= 0x7FFFFFFF else value - 0x100000000


def _proto_meta(mem, offs, proto):
    if not _valid_ptr(proto):
        raise ValueError("debug: prototype is no longer available")
    header_end = offs.Proto.SizeChildren + 4
    if header_end < 0xB8:
        header_end = 0xB8
    header = mem.readbytes(proto, header_end)
    if len(header) < header_end or header[0] != LUA_TPROTO:
        raise ValueError("debug: prototype is no longer available")
    linedefined = struct.unpack_from("<i", header, offs.Proto.LineDefined)[0]
    sizecode = struct.unpack_from("<i", header, offs.Proto.SizeCode)[0]
    childcount = struct.unpack_from("<i", header, offs.Proto.SizeChildren)[0]
    if sizecode < 0 or childcount < 0 or childcount > 0x10000:
        raise ValueError("debug: the prototype could not be read")
    debugname = _decode_pointer(mem, proto, offs.Proto.DebugName, "add")
    source = _decode_pointer(mem, proto, offs.Proto.Source, "xor")
    return {
        "addr": proto,
        "name_ptr": _string_pointer(mem, offs, debugname),
        "source_ptr": _string_pointer(mem, offs, source),
        "linedefined": linedefined,
        "numparams": header[offs.Proto.NumParams],
        "is_vararg": header[offs.Proto.IsVararg],
        "nups": header[offs.Proto.Nups],
        "codehash": _proto_codehash(mem, offs, proto, sizecode),
        "childcount": childcount,
    }


def _meta_tvalues(meta):
    return (
        _number_tvalue(meta["addr"])
        + _string_tvalue(meta["name_ptr"])
        + _string_tvalue(meta["source_ptr"])
        + _number_tvalue(meta["linedefined"])
        + _number_tvalue(meta["numparams"])
        + _number_tvalue(meta["is_vararg"])
        + _number_tvalue(meta["nups"])
        + _number_tvalue(meta["codehash"])
        + _number_tvalue(meta["childcount"])
    )


def _write_meta_channel(mem, offs, guard, channel, metas):
    needed = 1 + len(metas) * _PROTO_META_SLOTS
    size_raw = mem.readbytes(channel["table"] + offs.LuaTable.SizeArray, 4)
    if len(size_raw) < 4:
        raise ValueError("debug: the metadata buffer could not be read")
    capacity = struct.unpack("<i", size_raw)[0]
    array = channel["array"]
    if not _valid_ptr(array) or capacity < needed or capacity <= 1:
        raise ValueError("debug: the metadata buffer could not be read")
    if not metas:
        return
    data = b"".join(_meta_tvalues(meta) for meta in metas)
    if not mem.writebytes(array + 16, data):
        raise ValueError("debug: the metadata could not be copied")
    marked_off = offs.LuaObject.Marked
    if not _write_barrier(
        mem, offs, guard.global_state, channel["table"], marked_off, guard.gcstate
    ):
        raise ValueError("debug: the metadata could not be copied")


def _requested_proto(mem, offs, body):
    if "proto" not in body or body.get("proto") is None:
        return None
    value = body.get("proto")
    if isinstance(value, bool):
        raise ValueError("debug: prototype is no longer available")
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if not isinstance(value, int) or not _valid_ptr(value):
        raise ValueError("debug: prototype is no longer available")
    head = mem.readbytes(value, 1)
    if len(head) < 1 or head[0] != LUA_TPROTO:
        raise ValueError("debug: prototype is no longer available")
    return value


def _target_proto(mem, offs, channels, body, context):
    proto = _requested_proto(mem, offs, body)
    if proto is not None:
        return proto
    raw = _channel_read(mem, channels[0])
    payload, tag = _tvalue_parts(raw)
    if tag != LUA_TFUNCTION or not _valid_ptr(payload):
        raise ValueError(context + ": function expected")
    return _closure_proto(mem, offs, payload)


def _upvalue_target(mem, offs, slot_addr):
    raw = mem.readbytes(slot_addr, 16)
    if len(raw) < 16:
        raise ValueError("debug: the upvalue could not be read")
    payload, tag = _tvalue_parts(raw)
    if tag < LUA_TPROTO or not _valid_ptr(payload):
        return slot_addr, -1
    object_tag = mem.readbytes(payload, 1)
    if len(object_tag) < 1 or object_tag[0] != tag:
        return slot_addr, -1
    target = mem.readptr(payload + offs.UpVal.Value)
    if not _valid_ptr(target):
        return 0, 0
    own = payload + offs.UpVal.OwnValue
    return target, payload if target == own else 0


def _debug_index(body, message):
    value = body.get("index")
    if isinstance(value, bool):
        raise ValueError(message)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    raise ValueError(message)


def debug_nups(mem, root, offs, body):
    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "debug")
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug: function expected")
        if safety is not None and safety.closure_internal(payload):
            return "0"
        _is_c, count = _closure_fields(mem, offs, payload)
        return str(count)

    return _debug_run(mem, root, offs, body, 1, run)


def debug_upvalue(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in ("get", "set"):
        raise ValueError("debug: invalid upvalue request")
    context = "debug.getupvalue" if mode == "get" else "debug.setupvalue"
    index = _debug_index(body, "debug: invalid upvalue index")
    checked = body.get("checked") is True

    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, context)
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug.getupvalue: function expected")
        closure_addr = payload
        if safety is not None and safety.closure_internal(closure_addr):
            if checked:
                return "2"
            if mode == "set":
                raise ValueError("debug.setupvalue: internal function is protected")
            return "0"
        is_c, count = _closure_fields(mem, offs, closure_addr)
        if index < 1 or index > count:
            return "2" if checked else "0"
        base_off = (
            offs.Closure.CUpvalues
            if is_c
            else offs.Closure.UpRefs
        )
        slot = closure_addr + base_off + (index - 1) * 16
        target, container = _upvalue_target(mem, offs, slot)
        if target == 0:
            return "0"
        if mode == "get":
            value = mem.readbytes(target, 16)
            if len(value) < 16:
                raise ValueError("debug.getupvalue: the value could not be read")
            if safety is not None:
                value = safety.filter_tvalue(value)
            _channel_write(mem, offs, guard, channels[1], value)
            return "1"
        source = _channel_read(mem, channels[1])
        if not mem.writebytes(target, source):
            raise ValueError("debug.setupvalue: the value could not be written")
        if not _barrier_upvalue(mem, offs, guard, closure_addr, container):
            raise ValueError("debug.setupvalue: the value could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def debug_upvalues(mem, root, offs, body):
    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "debug.getupvalues")
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug.getupvalues: function expected")
        if safety is not None and safety.closure_internal(payload):
            return "0"
        is_c, count = _closure_fields(mem, offs, payload)
        if is_c:
            raise ValueError("debug.getupvalues: C closures are not supported")
        if count <= 0:
            return "0"
        buffer_addr = channels[1]["table"]
        array = channels[1]["array"]
        size_raw = mem.readbytes(buffer_addr + offs.LuaTable.SizeArray, 4)
        if len(size_raw) < 4:
            raise ValueError("debug.getupvalues: the buffer has no array part")
        capacity = struct.unpack("<i", size_raw)[0]
        if not _valid_ptr(array) or capacity <= 1:
            raise ValueError("debug.getupvalues: the buffer has no array part")
        limit = capacity - 1
        if limit > count:
            limit = count
        values = []
        slot = payload + offs.Closure.UpRefs
        for index in range(limit):
            target, _container = _upvalue_target(mem, offs, slot + index * 16)
            if target == 0:
                break
            value = mem.readbytes(target, 16)
            if len(value) < 16:
                raise ValueError("debug.getupvalues: the value could not be read")
            if safety is not None:
                value = safety.filter_tvalue(value)
            values.append(value)
        written = len(values)
        if written > 0:
            if not mem.writebytes(array + 16, b"".join(values)):
                raise ValueError("debug.getupvalues: the values could not be copied")
            marked_off = offs.LuaObject.Marked
            if not _write_barrier(
                mem, offs, guard.global_state, buffer_addr, marked_off, guard.gcstate
            ):
                raise ValueError("debug.getupvalues: the values could not be copied")
        return str(written)

    return _debug_run(mem, root, offs, body, 2, run)


def debug_constants(mem, root, offs, body):
    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "debug.getconstants")
        raw = _channel_read(mem, channels[0])
        proto = _requested_proto(mem, offs, body)
        if proto is None:
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TFUNCTION or not _valid_ptr(payload):
                raise ValueError("debug.getconstants: function expected")
            proto = _closure_proto(mem, offs, payload)
        if safety is not None and safety.proto_internal(proto):
            raise ValueError("debug.getconstants: internal prototype is protected")
        base, count = _proto_constants(mem, offs, proto)
        buffer_addr = channels[1]["table"]
        array = channels[1]["array"]
        size_raw = mem.readbytes(buffer_addr + offs.LuaTable.SizeArray, 4)
        if len(size_raw) < 4:
            raise ValueError("debug.getconstants: the buffer has no array part")
        capacity = struct.unpack("<i", size_raw)[0]
        if not _valid_ptr(array) or capacity <= 1:
            raise ValueError("debug.getconstants: the buffer has no array part")
        limit = capacity - 1
        if limit > 256:
            limit = 256
        written = count if count < limit else limit
        if written > 0:
            blob = mem.readbytes(base, written * 16)
            if len(blob) < written * 16:
                raise ValueError("debug.getconstants: the constants could not be copied")
            filtered = b"".join(
                _constant_value(blob[position * 16:(position + 1) * 16])
                for position in range(written)
            )
            if not mem.writebytes(array + 16, filtered):
                raise ValueError("debug.getconstants: the constants could not be copied")
            marked_off = offs.LuaObject.Marked
            if not _write_barrier(
                mem, offs, guard.global_state, buffer_addr, marked_off, guard.gcstate
            ):
                raise ValueError("debug.getconstants: the constants could not be copied")
        return str(written)

    return _debug_run(mem, root, offs, body, 2, run)


def debug_constant(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in ("get", "set"):
        raise ValueError("debug: invalid constant request")
    context = "debug.getconstant" if mode == "get" else "debug.setconstant"
    index = _debug_index(body, "debug.getconstant: invalid index")

    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, context)
        raw = _channel_read(mem, channels[0])
        proto = _requested_proto(mem, offs, body)
        if proto is None:
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TFUNCTION or not _valid_ptr(payload):
                raise ValueError("debug.getconstant: function expected")
            proto = _closure_proto(mem, offs, payload)
        if safety is not None and safety.proto_internal(proto):
            raise ValueError(context + ": internal prototype is protected")
        base, count = _proto_constants(mem, offs, proto)
        if index < 1 or index > count:
            if mode == "get":
                raise ValueError("debug.getconstant: index out of range")
            raise ValueError("debug.setconstant: index out of range")
        slot = base + (index - 1) * 16
        if mode == "get":
            value = mem.readbytes(slot, 16)
            if len(value) < 16:
                raise ValueError("debug.getconstant: the constant could not be read")
            _channel_write(mem, offs, guard, channels[1], _constant_value(value))
            return "1"
        old = mem.readbytes(slot, 16)
        if len(old) < 16:
            raise ValueError("debug.setconstant: the constant could not be read")
        source = _channel_read(mem, channels[1])
        _old_payload, old_tag = _tvalue_parts(old)
        _new_payload, new_tag = _tvalue_parts(source)
        if (
            old_tag != new_tag
            or old_tag == LUA_TFUNCTION
            or old_tag == LUA_TTABLE
        ):
            raise ValueError("debug.setconstant: constant type must match")
        if not mem.writebytes(slot, source):
            raise ValueError("debug.setconstant: the constant could not be written")
        if not _gray_container(mem, offs, guard, proto):
            raise ValueError("debug.setconstant: the constant could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def _collect_active_closures(mem, global_state, offs, proto, currentwhite, limit=256, gcstate=1):
    is_c_off = offs.Closure.IsC
    preload_off = offs.Closure.Preload
    proto_off = offs.Closure.Proto
    marked_off = offs.LuaObject.Marked
    other = _dead_bits(currentwhite, gcstate)
    result = []
    for address, region, offset in _iter_gc_objects(mem, global_state, offs, 16384):
        if len(result) >= limit:
            break
        if offset + proto_off + 8 > len(region):
            continue
        if region[offset] != LUA_TFUNCTION:
            continue
        if (region[offset + marked_off] & 0x0B) == other:
            continue
        if region[offset + preload_off] != 0 or region[offset + is_c_off] != 0:
            continue
        if struct.unpack_from("<Q", region, offset + proto_off)[0] == proto:
            result.append(address)
    return result


def _write_functions_channel(mem, offs, guard, channel, addresses):
    buffer_addr = channel["table"]
    array = channel["array"]
    raw = mem.readbytes(buffer_addr + offs.LuaTable.SizeArray, 4)
    if len(raw) < 4:
        raise ValueError("debug.getproto: the result buffer could not be read")
    capacity = struct.unpack("<i", raw)[0]
    if not _valid_ptr(array) or capacity <= 1:
        raise ValueError("debug.getproto: the result buffer has no array part")
    limit = len(addresses)
    if limit > capacity - 1:
        limit = capacity - 1
    if limit > 256:
        limit = 256
    if limit <= 0:
        return 0
    payload = b"".join(
        struct.pack("<Q", address) + b"\x00" * 4 + struct.pack("<i", LUA_TFUNCTION)
        for address in addresses[:limit]
    )
    if not mem.writebytes(array + 16, payload):
        raise ValueError("debug.getproto: the active prototypes could not be copied")
    marked_off = offs.LuaObject.Marked
    if not _write_barrier(
        mem, offs, guard.global_state, buffer_addr, marked_off, guard.gcstate
    ):
        raise ValueError("debug.getproto: the active prototypes could not be copied")
    return limit


def debug_proto(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in (
        "proto_count",
        "proto_list",
        "proto_inactive",
        "proto_meta",
        "proto_one",
        "proto_active",
    ):
        raise ValueError("debug.getproto: unknown request " + str(mode))
    index = 0
    if mode in ("proto_one", "proto_inactive", "proto_active"):
        index = _debug_index(body, "debug.getproto: the prototype index is out of range")
    channel_count = 1 if mode == "proto_count" else 2

    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "debug.getproto")
        proto = _target_proto(mem, offs, channels, body, "debug.getproto")
        if safety is not None and safety.proto_internal(proto):
            raise ValueError("debug.getproto: internal prototype is protected")
        children, count = _proto_children(mem, offs, proto)
        if mode == "proto_count":
            return str(count)

        def child_at(position):
            child = mem.readptr(children + position * 8)
            if not _valid_ptr(child):
                raise ValueError("debug.getproto: the prototype could not be read")
            if safety is not None and safety.proto_internal(child):
                raise ValueError("debug.getproto: internal prototype is protected")
            return child

        if mode == "proto_meta":
            _write_meta_channel(
                mem, offs, guard, channels[1], [_proto_meta(mem, offs, proto)]
            )
            return "1"

        if mode == "proto_inactive":
            if index < 1 or index > count:
                raise ValueError("debug.getproto: no prototype at index " + str(index))
            _write_meta_channel(
                mem,
                offs,
                guard,
                channels[1],
                [_proto_meta(mem, offs, child_at(index - 1))],
            )
            return "1"

        if mode == "proto_active":
            if index < 1 or index > count:
                raise ValueError("debug.getproto: no prototype at index " + str(index))
            target = child_at(index - 1)
            addresses = _collect_active_closures(
                mem,
                guard.global_state,
                offs,
                target,
                guard.currentwhite,
                gcstate=guard.gcstate,
            )
            if safety is not None:
                addresses = [
                    address
                    for address in addresses
                    if safety.closure_collectible(address)
                ]
            found = _write_functions_channel(mem, offs, guard, channels[1], addresses)
            if found == 0 and body.get("child") is True:
                _write_meta_channel(
                    mem, offs, guard, channels[1], [_proto_meta(mem, offs, target)]
                )
            return str(found)

        if mode == "proto_list":
            metas = []
            for position in range(count):
                metas.append(_proto_meta(mem, offs, child_at(position)))
            _write_meta_channel(mem, offs, guard, channels[1], metas)
            return str(count)

        def attach(child, shell):
            if not _valid_ptr(shell):
                raise ValueError("debug.getproto: the shell is gone")
            required = mem.readbytes(child + offs.Proto.Nups, 1)
            carried = mem.readbytes(shell + offs.Closure.NuPvalues, 1)
            if len(required) < 1 or len(carried) < 1:
                raise ValueError("debug.getproto: the prototype could not be read")
            if required[0] > carried[0]:
                raise ValueError("debug.getproto: the prototype reads more upvalues than the shell carries")
            stack_need = mem.readbytes(child + offs.Proto.MaxStackSize, 1)
            shell_stack = mem.readbytes(shell + offs.Closure.StackSize, 1)
            if len(stack_need) < 1 or len(shell_stack) < 1:
                raise ValueError("debug.getproto: the prototype could not be read")
            if stack_need[0] > shell_stack[0]:
                if not mem.writeuint8(shell + offs.Closure.StackSize, stack_need[0]):
                    raise ValueError("debug.getproto: the prototype could not be attached")
            if not mem.writeptr(shell + offs.Closure.Proto, child):
                raise ValueError("debug.getproto: the prototype could not be attached")
            if not _gray_container(mem, offs, guard, shell):
                raise ValueError("debug.getproto: the prototype could not be attached")

        if index < 1 or index > count:
            raise ValueError("debug.getproto: no prototype at index " + str(index))
        shell_raw = _channel_read(mem, channels[1])
        shell_addr, shell_tag = _tvalue_parts(shell_raw)
        if shell_tag != LUA_TFUNCTION or not _valid_ptr(shell_addr):
            raise ValueError("debug.getproto: the shell is gone")
        if safety is not None and safety.shell_internal(shell_addr):
            raise ValueError("debug.getproto: the shell is protected")
        attach(child_at(index - 1), shell_addr)
        return "1"

    return _debug_run(mem, root, offs, body, channel_count, run)


def debug_source(mem, root, offs, body):
    source_off = offs.Proto.Source

    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "debug")
        raw = _channel_read(mem, channels[0], 2)
        name_raw = _channel_read(mem, channels[0], 3)
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug: function expected")
        name_ptr, name_tag = _tvalue_parts(name_raw)
        if name_tag != LUA_TSTRING or not _valid_ptr(name_ptr):
            raise ValueError("debug: chunk name expected")
        if not _string_pointer(mem, offs, name_ptr):
            raise ValueError("debug: chunk name expected")
        proto = _closure_proto(mem, offs, payload)
        if safety is not None and safety.proto_internal(proto):
            raise ValueError("debug: internal prototype is protected")
        pending = [proto]
        seen = set()
        ordered = []
        while pending:
            current = pending.pop()
            if current in seen:
                continue
            seen.add(current)
            if len(seen) > 0x10000:
                raise ValueError("debug: too many prototypes")
            head = mem.readbytes(current, 1)
            if len(head) < 1 or head[0] != LUA_TPROTO:
                raise ValueError("debug: the prototype could not be read")
            if safety is not None and safety.proto_internal(current):
                raise ValueError("debug: internal prototype is protected")
            ordered.append(current)
            try:
                children, count = _proto_children(mem, offs, current)
            except ValueError:
                raise ValueError("debug: the prototype could not be read") from None
            for position in range(count):
                child = mem.readptr(children + position * 8)
                if _valid_ptr(child):
                    pending.append(child)
        written = 0
        for current in ordered:
            stored = (name_ptr ^ (current + source_off)) & _MASK64
            if not mem.writeptr(current + source_off, stored):
                raise ValueError("debug: the prototype source could not be written")
            if not _gray_container(mem, offs, guard, current):
                raise ValueError("debug: the prototype source could not be written")
            written += 1
        return str(written)

    return _debug_run(mem, root, offs, body, 1, run)


def debug_setinfo(mem, root, offs, body):
    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "debug.setinfo")
        proto = _requested_proto(mem, offs, body)
        closure = 0
        is_c = False
        if proto is None:
            raw = _channel_read(mem, channels[0], 2)
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TFUNCTION or not _valid_ptr(payload):
                raise ValueError("debug.setinfo: function expected")
            closure = payload
            is_c, _count = _closure_fields(mem, offs, closure)
            if not is_c:
                proto = _closure_proto(mem, offs, closure)
        if safety is not None and proto is not None and safety.proto_internal(proto):
            raise ValueError("debug.setinfo: internal prototype is protected")
        want_name = body.get("name") is True
        want_source = body.get("source") is True
        name_ptr = 0
        source_ptr = 0
        if want_name:
            raw = _channel_read(mem, channels[0], 3)
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TSTRING or not _string_pointer(mem, offs, payload):
                raise ValueError("debug.setinfo: invalid type for 'name' (string expected)")
            name_ptr = payload
        if want_source:
            raw = _channel_read(mem, channels[0], 4)
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TSTRING or not _string_pointer(mem, offs, payload):
                raise ValueError("debug.setinfo: invalid type for 'source' (string expected)")
            source_ptr = payload
        linedefined = _debug_integer(
            body,
            "linedefined",
            "debug.setinfo: invalid type for 'linedefined' (number expected)",
            required=False,
        )
        if linedefined is not None and (
            linedefined < -0x80000000 or linedefined > 0x7FFFFFFF
        ):
            raise ValueError(
                "debug.setinfo: invalid type for 'linedefined' (number out of range)"
            )
        if is_c:
            if want_name:
                if not mem.writeptr(closure + offs.Closure.DebugName, name_ptr):
                    raise ValueError(
                        "debug.setinfo: the function name could not be written"
                    )
                if not _gray_container(mem, offs, guard, closure):
                    raise ValueError(
                        "debug.setinfo: the function name could not be written"
                    )
            return "0"
        if not _valid_ptr(proto):
            raise ValueError("debug.setinfo: function expected")
        head = mem.readbytes(proto, 1)
        if len(head) < 1 or head[0] != LUA_TPROTO:
            raise ValueError("debug.setinfo: the prototype is no longer available")
        if want_name:
            field = proto + offs.Proto.DebugName
            stored = (name_ptr - field) & _MASK64
            if not mem.writeptr(field, stored):
                raise ValueError("debug.setinfo: the function name could not be written")
        if want_source:
            field = proto + offs.Proto.Source
            stored = (source_ptr ^ field) & _MASK64
            if not mem.writeptr(field, stored):
                raise ValueError(
                    "debug.setinfo: the function source could not be written"
                )
        if linedefined is not None:
            if not mem.writeint(proto + offs.Proto.LineDefined, linedefined):
                raise ValueError("debug.setinfo: the function line could not be written")
        if want_name or want_source:
            if not _gray_container(mem, offs, guard, proto):
                raise ValueError("debug.setinfo: the function info could not be written")
        return str(proto)

    return _debug_run(mem, root, offs, body, 1, run)


_RAWMT_SCHEMES = ("sub", "plain", "xor", "rsub", "add")


def _raw_table_ptr(mem, addr):
    if not _valid_ptr(addr):
        return False
    raw = mem.readbytes(addr, 1)
    return len(raw) == 1 and raw[0] == LUA_TTABLE


def _raw_decode_metatable(stored, field, scheme):
    if scheme == "sub":
        return (stored - field) & _MASK64
    if scheme == "plain":
        return stored & _MASK64
    if scheme == "xor":
        return (stored ^ field) & _MASK64
    if scheme == "rsub":
        return (field - stored) & _MASK64
    return (stored + field) & _MASK64


def _raw_encode_metatable(value, field, scheme):
    if scheme == "sub":
        return (value + field) & _MASK64
    if scheme == "plain":
        return value & _MASK64
    if scheme == "xor":
        return (value ^ field) & _MASK64
    if scheme == "rsub":
        return (field - value) & _MASK64
    return (value - field) & _MASK64


def _userdata_metatable(mem, offs, addr, context):
    field = addr + offs.Udata.Metatable
    raw = mem.readbytes(field, 8)
    if len(raw) < 8:
        raise ValueError(context + ": the instance could not be read")
    stored = struct.unpack("<Q", raw)[0]
    for scheme in _RAWMT_SCHEMES:
        decoded = _raw_decode_metatable(stored, field, scheme)
        if _raw_table_ptr(mem, decoded):
            return decoded, scheme
    if stored == 0:
        return 0, "plain"
    if stored == (-field) & _MASK64:
        return 0, "add"
    return 0, "sub"


def _raw_get_metatable(mem, offs, guard, payload, tag):
    if tag == LUA_TTABLE:
        if not _raw_table_ptr(mem, payload):
            return 0
        metatable = mem.readptr(payload + offs.LuaTable.Metatable)
        return metatable if _raw_table_ptr(mem, metatable) else 0
    if tag == LUA_TUSERDATA:
        if not _valid_ptr(payload):
            return 0
        head = mem.readbytes(payload, 1)
        if len(head) < 1 or head[0] != LUA_TUSERDATA:
            return 0
        metatable, _scheme = _userdata_metatable(mem, offs, payload, "getrawmetatable")
        return metatable
    if tag == LUA_TOBJECT:
        if not _valid_ptr(payload):
            return 0
        head = mem.readbytes(payload, 1)
        if len(head) < 1 or head[0] != LUA_TOBJECT:
            return 0
        lclass = mem.readptr(payload + offs.LuaObject.LClass)
        if not _valid_ptr(lclass):
            return 0
        class_head = mem.readbytes(lclass, 1)
        if len(class_head) < 1 or class_head[0] != LUA_TCLASS:
            return 0
        metatable = mem.readptr(lclass + offs.LuauClass.InstanceMetatable)
        return metatable if _raw_table_ptr(mem, metatable) else 0
    if tag < 0 or tag >= LUA_TAG_COUNT:
        return 0
    metatable = mem.readptr(
        guard.global_state + offs.GlobalState.Mt + tag * 8
    )
    return metatable if _raw_table_ptr(mem, metatable) else 0


def _raw_metatable_barrier(mem, offs, guard, container, new_mt):
    if not _valid_ptr(container) or not _valid_ptr(new_mt):
        return True
    marked_off = offs.LuaObject.Marked
    container_raw = mem.readbytes(container + marked_off, 1)
    if len(container_raw) < 1:
        return False
    container_mark = container_raw[0]
    if not (container_mark & 0x04):
        return True
    metatable_raw = mem.readbytes(new_mt + marked_off, 1)
    if len(metatable_raw) < 1:
        return False
    metatable_mark = metatable_raw[0]
    if not (metatable_mark & 0x03):
        return True
    if guard.gcstate in (1, 2, 3):
        gray_off = offs.GlobalState.Gray
        gclist_off = offs.LuaTable.GcList
        head = mem.readptr(guard.global_state + gray_off)
        if not mem.writeptr(new_mt + gclist_off, head):
            return False
        if not mem.writeptr(guard.global_state + gray_off, new_mt):
            return False
        return mem.writeuint8(new_mt + marked_off, metatable_mark & 0xFC)
    return mem.writeuint8(
        container + marked_off,
        (container_mark & 0xF8) | (guard.currentwhite & 0x03),
    )


def rawmt_get(mem, root, offs, body):
    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "getrawmetatable")
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        metatable = _raw_get_metatable(mem, offs, guard, payload, tag)
        if not metatable:
            return "0"
        if safety is not None and safety.table_unsafe(metatable):
            raise ValueError("getrawmetatable: the metatable is protected")
        answer = (
            struct.pack("<Q", metatable)
            + b"\x00" * 4
            + struct.pack("<i", LUA_TTABLE)
        )
        _channel_write(mem, offs, guard, channels[1], answer)
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def rawmt_set(mem, root, offs, body):
    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, "setrawmetatable")
        target_raw = _channel_read(mem, channels[0])
        metatable_raw = _channel_read(mem, channels[1])
        target_payload, target_tag = _tvalue_parts(target_raw)
        metatable_payload, metatable_tag = _tvalue_parts(metatable_raw)
        if target_tag == LUA_TNIL:
            raise ValueError(
                "invalid argument #1 to 'setrawmetatable' (object must not be nil)"
            )
        if metatable_tag == LUA_TNIL:
            new_mt = 0
        elif metatable_tag == LUA_TTABLE:
            if not _raw_table_ptr(mem, metatable_payload):
                raise ValueError("table or nil expected")
            new_mt = metatable_payload
        else:
            raise ValueError("table or nil expected")
        if safety is not None and new_mt and safety.table_unsafe(new_mt):
            raise ValueError("setrawmetatable: the metatable is protected")
        if target_tag == LUA_TTABLE:
            head = mem.readbytes(target_payload, 1)
            if len(head) < 1 or head[0] != LUA_TTABLE:
                raise ValueError("setrawmetatable: the table could not be read")
            if safety is not None and safety.table_unsafe(target_payload):
                raise ValueError("setrawmetatable: the target is protected")
            if not mem.writeptr(
                target_payload + offs.LuaTable.Metatable, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            if new_mt and not _raw_metatable_barrier(
                mem, offs, guard, target_payload, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            return "1"
        if target_tag == LUA_TUSERDATA:
            if not _valid_ptr(target_payload):
                raise ValueError("setrawmetatable: the instance could not be read")
            head = mem.readbytes(target_payload, 1)
            if len(head) < 1 or head[0] != LUA_TUSERDATA:
                raise ValueError("setrawmetatable: the instance could not be read")
            old_meta, scheme = _userdata_metatable(
                mem, offs, target_payload, "setrawmetatable"
            )
            if safety is not None and old_meta and safety.table_unsafe(old_meta):
                raise ValueError("setrawmetatable: the instance is protected")
            field = target_payload + offs.Udata.Metatable
            stored = _raw_encode_metatable(new_mt, field, scheme)
            if not mem.writeptr(field, stored):
                raise ValueError("setrawmetatable: the metatable could not be written")
            if new_mt and not _raw_metatable_barrier(
                mem, offs, guard, target_payload, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            return "1"
        if target_tag == LUA_TOBJECT:
            if not _valid_ptr(target_payload):
                raise ValueError("setrawmetatable: the instance could not be read")
            head = mem.readbytes(target_payload, 1)
            if len(head) < 1 or head[0] != LUA_TOBJECT:
                raise ValueError("setrawmetatable: the instance could not be read")
            lclass = mem.readptr(target_payload + offs.LuaObject.LClass)
            if not _valid_ptr(lclass):
                raise ValueError("setrawmetatable: the instance could not be read")
            class_head = mem.readbytes(lclass, 1)
            if len(class_head) < 1 or class_head[0] != LUA_TCLASS:
                raise ValueError("setrawmetatable: the instance could not be read")
            if safety is not None:
                raise ValueError("setrawmetatable: the instance is protected")
            if not mem.writeptr(
                lclass + offs.LuauClass.InstanceMetatable, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            if new_mt and not _raw_metatable_barrier(
                mem, offs, guard, lclass, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            return "1"
        if target_tag < 0 or target_tag >= LUA_TAG_COUNT:
            raise ValueError("setrawmetatable: unsupported value type")
        if not mem.writeptr(
            guard.global_state
            + offs.GlobalState.Mt
            + target_tag * 8,
            new_mt,
        ):
            raise ValueError("setrawmetatable: the metatable could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def _debug_integer(body, key, message, required=True):
    if key not in body or body[key] is None:
        if required:
            raise ValueError(message)
        return None
    value = body[key]
    if isinstance(value, bool):
        raise ValueError(message)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    raise ValueError(message)


def _frame_function(mem, offs, frame):
    slot = mem.readptr(frame + offs.CallInfo.Func)
    if not _valid_ptr(slot):
        return 0, -1
    raw = mem.readbytes(slot, 16)
    if len(raw) < 16:
        return 0, -1
    return _tvalue_parts(raw)


def _is_lua_frame(mem, offs, frame):
    payload, tag = _frame_function(mem, offs, frame)
    if tag != LUA_TFUNCTION or not _valid_ptr(payload):
        return False
    raw = mem.readbytes(payload + offs.Closure.IsC, 1)
    return len(raw) == 1 and raw[0] == 0


def _resolve_stack_frame(mem, offs, state, running_state, wrapper, level, context):
    frame_size = offs.CallInfo.Size
    ci = mem.readptr(state + offs.LuaState.Ci)
    base_ci = mem.readptr(state + offs.LuaState.BaseCi)
    end_ci = mem.readptr(state + offs.LuaState.EndCi)
    if not _valid_ptr(ci):
        raise ValueError(context + ": the thread has no frame")
    if (
        not _valid_ptr(base_ci)
        or ci < base_ci
        or (ci - base_ci) % frame_size != 0
        or (_valid_ptr(end_ci) and ci > end_ci)
    ):
        raise ValueError(context + ": invalid stack frame bounds")
    depth = (ci - base_ci) // frame_size
    if state == running_state:
        if not _valid_ptr(wrapper):
            raise ValueError(context + ": the Lua stack frame could not be resolved")
        cursor = ci
        found = 0
        steps = 0
        while cursor >= base_ci and steps <= depth and steps < 0x10000:
            payload, tag = _frame_function(mem, offs, cursor)
            if tag == LUA_TFUNCTION and payload == wrapper:
                found = cursor
                break
            if cursor == base_ci:
                break
            cursor -= frame_size
            steps += 1
        if not found:
            raise ValueError(context + ": the Lua stack frame could not be resolved")
        wrapper_index = (found - base_ci) // frame_size
        if level < 1 or level > wrapper_index - 1:
            raise ValueError(context + ": invalid stack level")
        frame = found - level * frame_size
    else:
        if level < 0 or level > depth - 1:
            raise ValueError(context + ": invalid stack level")
        frame = ci - level * frame_size
    if not _is_lua_frame(mem, offs, frame):
        raise ValueError(context + ": Lua stack frame expected")
    base = mem.readptr(frame + offs.CallInfo.Base)
    top = mem.readptr(frame + offs.CallInfo.Top)
    stack = mem.readptr(state + offs.LuaState.Stack)
    stack_last = mem.readptr(state + offs.LuaState.StackLast)
    if (
        not _valid_ptr(base)
        or not _valid_ptr(top)
        or not _valid_ptr(stack)
        or not _valid_ptr(stack_last)
        or base < stack
        or top < base
        or top > stack_last
        or (top - base) % 16 != 0
    ):
        raise ValueError(context + ": invalid stack frame bounds")
    count = (top - base) // 16
    if count > 0x10000:
        raise ValueError(context + ": invalid stack frame bounds")
    return base, count, frame


def debug_stack(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in ("get", "set"):
        raise ValueError("debug.getstack: invalid stack index")
    context = "debug.getstack" if mode == "get" else "debug.setstack"
    level = _debug_integer(body, "level", context + ": invalid stack level")
    index = _debug_integer(body, "index", context + ": invalid stack index", required=False)
    if index is not None and index < 1:
        raise ValueError(context + ": invalid stack index")

    def run(channels, vm, guard):
        safety = _debug_safety(mem, offs, body, context)
        thread_raw = _channel_read(mem, channels[0], 2)
        wrapper_raw = _channel_read(mem, channels[0], 3)
        running_raw = _channel_read(mem, channels[0], 4)
        thread_payload, thread_tag = _tvalue_parts(thread_raw)
        wrapper_payload, wrapper_tag = _tvalue_parts(wrapper_raw)
        running_payload, running_tag = _tvalue_parts(running_raw)
        default_state = vm.get("mainthread", 0) or vm.get("lua_state", 0)
        if thread_tag == LUA_TTHREAD and _valid_ptr(thread_payload):
            state = thread_payload
        else:
            state = default_state
        if running_tag == LUA_TTHREAD and _valid_ptr(running_payload):
            running_state = running_payload
        else:
            running_state = default_state
        if not _valid_ptr(state):
            raise ValueError(context + ": the thread has no frame")
        thread_global = mem.readptr(state + offs.LuaState.Global)
        running_global = mem.readptr(running_state + offs.LuaState.Global)
        if (
            _valid_ptr(thread_global)
            and _valid_ptr(running_global)
            and thread_global != running_global
        ):
            raise ValueError(context + ": thread belongs to a different VM")
        wrapper = (
            wrapper_payload
            if wrapper_tag == LUA_TFUNCTION and _valid_ptr(wrapper_payload)
            else 0
        )
        base, count, frame = _resolve_stack_frame(
            mem, offs, state, running_state, wrapper, level, context
        )
        if safety is not None:
            frame_closure, frame_tag = _frame_function(mem, offs, frame)
            if (
                frame_tag != LUA_TFUNCTION
                or not _valid_ptr(frame_closure)
                or safety.closure_internal(frame_closure)
            ):
                raise ValueError(context + ": internal stack frame is protected")
        if mode == "get":
            if index is not None:
                if index > count:
                    raise ValueError("debug.getstack: invalid stack index")
                value = mem.readbytes(base + (index - 1) * 16, 16)
                if len(value) < 16:
                    raise ValueError("debug.getstack: the value could not be read")
                if safety is not None:
                    value = safety.filter_tvalue(value)
                _channel_write(mem, offs, guard, channels[1], value)
                return "1"
            capacity_raw = mem.readbytes(
                channels[1]["table"] + offs.LuaTable.SizeArray, 4
            )
            if len(capacity_raw) < 4:
                raise ValueError("debug.getstack: the buffer has no array part")
            capacity = struct.unpack("<i", capacity_raw)[0]
            array = channels[1]["array"]
            if not _valid_ptr(array) or capacity <= 1:
                raise ValueError("debug.getstack: the buffer has no array part")
            if count > capacity - 1:
                raise ValueError("debug.getstack: the stack frame is too large")
            if count > 0:
                blob = mem.readbytes(base, count * 16)
                if len(blob) < count * 16:
                    raise ValueError("debug.getstack: the stack could not be copied")
                if safety is not None:
                    blob = b"".join(
                        safety.filter_tvalue(blob[position:position + 16])
                        for position in range(0, count * 16, 16)
                    )
                if not mem.writebytes(array + 16, blob):
                    raise ValueError("debug.getstack: the stack could not be copied")
                marked_off = offs.LuaObject.Marked
                if not _write_barrier(
                    mem,
                    offs,
                    guard.global_state,
                    channels[1]["table"],
                    marked_off,
                    guard.gcstate,
                ):
                    raise ValueError("debug.getstack: the stack could not be copied")
            return str(count)
        if index is None:
            raise ValueError("debug.setstack: invalid stack index")
        if index > count:
            raise ValueError("debug.setstack: invalid stack index")
        slot = base + (index - 1) * 16
        frame_size = offs.CallInfo.Size
        ci = mem.readptr(state + offs.LuaState.Ci)
        base_ci = mem.readptr(state + offs.LuaState.BaseCi)
        if _valid_ptr(ci) and _valid_ptr(base_ci) and ci >= base_ci:
            active = base_ci + frame_size
            steps = 0
            while active <= ci and steps < 0x10000:
                func_slot = mem.readptr(active + offs.CallInfo.Func)
                if func_slot == slot:
                    raise ValueError(
                        "debug.setstack: cannot replace an active call frame function"
                    )
                active += frame_size
                steps += 1
        source = _channel_read(mem, channels[1])
        if not mem.writebytes(slot, source):
            raise ValueError("debug.setstack: the value could not be written")
        if not _gray_container(mem, offs, guard, state):
            raise ValueError("debug.setstack: the value could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)
