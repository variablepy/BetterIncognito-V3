import struct

LUA_TUSERDATA = 8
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


def _walk_page_list(mem, page, offs, seen_instances, results, max_pages=4096):
    list_next_off = offs.get("LuaPage.ListNext", 0x8)
    page_size_off = offs.get("LuaPage.PageSize", 0x20)
    block_size_off = offs.get("LuaPage.BlockSize", 0x24)
    busy_off = offs.get("LuaPage.BusyBlocks", 0x34)
    data_off = offs.get("LuaPage.Data", 0x40)

    udata_len_off = offs.get("Udata.Length", 0x4)
    udata_data_off = offs.get("Udata.Data", 0x10)

    visited_pages = set()
    while _valid_ptr(page) and page not in visited_pages and len(visited_pages) < max_pages:
        visited_pages.add(page)
        header = mem.readbytes(page, data_off)
        if len(header) < data_off:
            break

        next_page = struct.unpack_from("<Q", header, list_next_off)[0]
        page_size = struct.unpack_from("<i", header, page_size_off)[0]
        block_size = struct.unpack_from("<i", header, block_size_off)[0]
        busy_blocks = struct.unpack_from("<i", header, busy_off)[0]

        if busy_blocks > 0 and block_size >= 24 and page_size > data_off and page_size <= 0x100000:
            data_len = page_size - data_off
            buf = mem.readbytes(page + data_off, data_len)
            if len(buf) >= block_size:
                limit = len(buf) - block_size
                pos = 0
                while pos <= limit:
                    if buf[pos] == LUA_TUSERDATA:
                        length = struct.unpack_from("<i", buf, pos + udata_len_off)[0]
                        if length == 16:
                            inst_ptr, ctrl_ptr = struct.unpack_from("<QQ", buf, pos + udata_data_off)
                            if (
                                inst_ptr not in seen_instances
                                and _valid_ptr(inst_ptr)
                                and _valid_ptr(ctrl_ptr)
                            ):
                                weak = mem.readbytes(inst_ptr + 0x8, 16)
                                if len(weak) == 16:
                                    w_ptr, w_ctrl = struct.unpack("<QQ", weak)
                                    if w_ptr == inst_ptr and w_ctrl == ctrl_ptr:
                                        uses = mem.readint(ctrl_ptr + 0x8)
                                        if uses > 0:
                                            seen_instances.add(inst_ptr)
                                            results.append((inst_ptr, ctrl_ptr))
                    pos += block_size

        page = next_page


def walk_gc_instances(mem, root, offs, max_pages=4096):
    sc = find_script_context(root)
    if sc is None or not sc.addr:
        return []

    global_off = offs.get("LuaState.Global", 0x20)
    page_offs = (
        offs.get("GlobalState.AllGcPages", 0x1B8),
        offs.get("GlobalState.AllGcPagesCage", 0x4B0),
    )
    state_offs = (
        offs.get("ScriptContext.EncryptedState", 0x438),
        offs.get("ScriptContext.CoreEncryptedState", 0x758),
    )

    seen_globals = set()
    seen_instances = set()
    results = []

    for s_off in state_offs:
        if not s_off:
            continue
        lua_state = decrypt_lua_state(mem, sc.addr, offs, s_off)
        if not lua_state:
            continue
        global_state = mem.readptr(lua_state + global_off)
        if not _valid_ptr(global_state) or global_state in seen_globals:
            continue
        seen_globals.add(global_state)
        for p_off in page_offs:
            if not p_off:
                continue
            page = mem.readptr(global_state + p_off)
            if _valid_ptr(page):
                _walk_page_list(mem, page, offs, seen_instances, results, max_pages=max_pages)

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
