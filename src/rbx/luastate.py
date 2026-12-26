import struct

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
