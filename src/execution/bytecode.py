import ctypes
import os
import re
import threading

from ..update import paths

marker = bytes.fromhex("527a104a5b3209e0")

mutableglobals = (
    b"Game\x00Workspace\x00game\x00plugin\x00script\x00shared\x00workspace\x00_G\x00_ENV\x00"
)
vectorlib = b"Vector3"
vectorctor = b"new"
vectortype = b"Vector3"

library = None
error = ""
_state = threading.local()

def seterror(message, wrapped=False, source=None):
    global error
    error = message
    _state.error = message
    _state.wrapped = wrapped
    _state.source = source

def dllpath():
    return paths.compilepath()

def loadlibrary():
    global library, error
    if library is not None:
        return library
    target = dllpath()
    if not os.path.isfile(target):
        error = "compile.dll is missing from " + paths.backenddir()
        return None
    try:
        library = ctypes.CDLL(target)
    except OSError as problem:
        error = str(problem)
        return None
    library.ezcompile.restype = ctypes.c_int
    library.ezcompile.argtypes = [
        ctypes.c_char_p,
        ctypes.c_uint,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_char_p,
        ctypes.c_char_p,
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_char_p),
        ctypes.POINTER(ctypes.c_uint),
    ]
    library.ezfree.argtypes = [ctypes.c_char_p]
    library.ezfree.restype = None
    library.ezsign.restype = ctypes.c_int
    library.ezsign.argtypes = [
        ctypes.c_char_p,
        ctypes.c_uint,
        ctypes.POINTER(ctypes.c_char_p),
        ctypes.POINTER(ctypes.c_uint),
    ]
    try:
        library.ezlasterror.restype = ctypes.c_char_p
        library.ezlasterror.argtypes = []
    except AttributeError:
        pass
    return library

def readlasterror(active):
    try:
        message = active.ezlasterror()
    except Exception:
        return ""
    if not message:
        return ""
    if isinstance(message, bytes):
        message = message.decode("utf-8", "replace")
    return message.replace("\x00", "").strip()

def compile(source, debuglevel=0, optimizationlevel=1):
    global error
    active = loadlibrary()
    if active is None:
        return b""
    payload = source.encode("utf-8") if isinstance(source, str) else bytes(source)
    if payload.startswith(b"\xef\xbb\xbf"):
        payload = payload[3:]
    out = ctypes.c_char_p()
    length = ctypes.c_uint()
    status = active.ezcompile(
        payload,
        len(payload),
        debuglevel,
        optimizationlevel,
        mutableglobals,
        vectorlib,
        vectorctor,
        vectortype,
        ctypes.byref(out),
        ctypes.byref(length),
    )
    if status != 0 or not out:
        message = readlasterror(active)
        seterror(message or ("luau compilation failed with status " + str(status)))
        if out:
            active.ezfree(out)
        return b""
    blob = ctypes.string_at(out, length.value)
    active.ezfree(out)
    seterror("")
    return blob

def wrapheader(source):
    source = source.removeprefix("\ufeff")
    lines = source.splitlines(keepends=True)
    header = []
    index = 0
    for line in lines:
        stripped = line.lstrip()
        if stripped.strip() and not stripped.startswith("--!"):
            break
        header.append(line)
        index += 1
    return header, lines[index:]

def wrapsource(source):
    header, body = wrapheader(source)
    prefix = "".join(header)
    if prefix and not prefix.endswith(("\n", "\r")):
        prefix += "\n"
    return prefix + "return function(...)\n" + "".join(body) + "\nend"

def compilewrapped(source, debuglevel=0, optimizationlevel=1):
    raw = compile(wrapsource(source), debuglevel, optimizationlevel)
    if raw:
        return raw
    wrappererror = lasterror()
    fallback = compile(source, debuglevel, optimizationlevel)
    if not fallback:
        return b""
    seterror(wrappererror, True, source)
    return b""

def formaterror(chunkname="", fallback=""):
    source = getattr(_state, "source", None) if getattr(_state, "wrapped", False) else None
    return formatdiagnostic(lasterror(), chunkname, fallback, source)

def formatdiagnostic(message, chunkname="", fallback="", source=None):
    text = (message or "").replace("\x00", "").strip()
    if not text:
        text = "luau compilation failed"
    name = chunkname[1:] if chunkname.startswith("=") else chunkname
    if not name:
        name = fallback or ""
    match = re.match(r"^:(\d+):\s*(.*)$", text, re.S)
    if match:
        line = int(match.group(1))
        detail = match.group(2).strip()
        if source is not None:
            header, _ = wrapheader(source)
            if line > len(header):
                line -= 1
        if line < 1:
            line = 1
        if name:
            return f"{name}:{line}: {detail}"
        return f"{line}: {detail}"
    if name and not re.match(r"^[^:\s]+:\d+:", text):
        return f"{name}: {text}"
    return text

def sign(bytecodeblob):
    if not bytecodeblob:
        return b""
    active = loadlibrary()
    if active is None:
        return b""
    out = ctypes.c_char_p()
    length = ctypes.c_uint()
    status = active.ezsign(
        bytes(bytecodeblob),
        len(bytecodeblob),
        ctypes.byref(out),
        ctypes.byref(length),
    )
    if status != 0 or not out:
        seterror("signing failed with status " + str(status))
        return b""
    signed = ctypes.string_at(out, length.value)
    active.ezfree(out)
    seterror("")
    return signed

def buildblob(bytecodeblob):
    from . import opcode

    encoded, count, chunks = opcode.encodemodule(bytecodeblob)
    signed = sign(encoded)
    if not signed:
        return b""
    return marker + signed

def unpack(blob):
    if not blob or len(blob) < 8:
        return b""
    return blob[8:]

def lasterror():
    active = loadlibrary()
    if active is not None:
        message = readlasterror(active)
        if message:
            return message
    return getattr(_state, "error", "") or error or "luau compilation failed"


def verify_bytecode(raw):
    if not raw:
        return (False, lasterror())
    if raw[0] != 0x0E:
        return (False, "unexpected bytecode version")
    from . import opcode

    try:
        regions, version, typesversion = opcode.findcoderegions(raw)
    except ValueError as problem:
        return (False, str(problem))
    for codeoffset, sizecode in regions:
        sequence = opcode.walk(raw, codeoffset, sizecode, encoded=False)
        if not sequence:
            return (False, "empty function")
        if sequence[-1][0] + opcode.oplength(sequence[-1][2]) * 4 != codeoffset + sizecode * 4:
            return (False, "desynchronised walk")
        if sequence[-1][2] != 22:
            return (False, "function does not end in return")
    return (True, "")


def verify(source):
    return verify_bytecode(compile(source))
