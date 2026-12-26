import ctypes
import os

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
    return library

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
        error = "luau compilation failed with status " + str(status)
        return b""
    blob = ctypes.string_at(out, length.value)
    active.ezfree(out)
    error = ""
    return blob

def wrapsource(source):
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
    prefix = "".join(header)
    if prefix and not prefix.endswith(("\n", "\r")):
        prefix += "\n"
    return prefix + "return function(...)\n" + "".join(lines[index:]) + "\nend"

def sign(bytecodeblob):
    global error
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
        error = "signing failed with status " + str(status)
        return b""
    signed = ctypes.string_at(out, length.value)
    active.ezfree(out)
    error = ""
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
    if active is None:
        return error or "luau compilation failed"
    try:
        active.ezlasterror.restype = ctypes.c_char_p
        active.ezlasterror.argtypes = []
        message = active.ezlasterror()
        if message:
            text = message.decode("utf-8", "replace").strip()
            if text:
                return text
    except Exception:
        pass
    return error or "luau compilation failed"


def verify_bytecode(raw):
    if not raw:
        return (False, error or "compile failed")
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
