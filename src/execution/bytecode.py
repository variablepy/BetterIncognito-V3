import importlib.machinery
import importlib.util
import os
import re
import sys
import threading


def _load_native():
    base = os.path.dirname(os.path.abspath(__file__))
    names = ["luau" + suffix for suffix in importlib.machinery.EXTENSION_SUFFIXES]
    names.extend(("luau.pyd", "luau.so"))
    seen = set()
    for name in names:
        if name in seen:
            continue
        seen.add(name)
        path = os.path.join(base, name)
        if not os.path.isfile(path):
            continue
        try:
            spec = importlib.util.spec_from_file_location("luau", path)
            if spec is None or spec.loader is None:
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception:
            continue
        sys.modules["luau"] = module
        return module
    try:
        import luau as module
    except Exception:
        return None
    return module


_native = _load_native()
if _native is None:
    raise ImportError("luau native extension is required but could not be loaded from " + os.path.dirname(os.path.abspath(__file__)))

marker = bytes.fromhex("527a104a5b3209e0")

diagnosticpattern = re.compile(r"^.*?\((\d+),(\d+)\):\s*(?:SyntaxError|CompileError):\s*(.*)$")
linemarkerpattern = re.compile(r"^:(\d+):\s*(.*)$", re.S)

library = None
error = ""
_state = threading.local()


def seterror(message, wrapped=False, source=None):
    global error
    error = message
    _state.error = message
    _state.wrapped = wrapped
    _state.source = source


def normalizecompilererror(message):
    text = (message or "").replace("\x00", "").strip()
    if not text:
        return ""
    output = []
    for line in text.splitlines():
        match = diagnosticpattern.match(line.strip())
        if match:
            output.append(":" + str(int(match.group(1))) + ": " + match.group(3).strip())
        else:
            output.append(line.rstrip())
    return "\n".join(output).strip()


def compile(source, debuglevel=0, optimizationlevel=1):
    payload = source.encode("utf-8") if isinstance(source, str) else bytes(source)
    if payload.startswith(b"\xef\xbb\xbf"):
        payload = payload[3:]
    try:
        raw = _native.compile(payload, optimization_level=optimizationlevel, debug_level=debuglevel)
    except Exception as problem:
        seterror(str(problem))
        return b""
    seterror("")
    return raw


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
    text = normalizecompilererror(message)
    if not text:
        text = "luau compilation failed"
    name = chunkname[1:] if chunkname.startswith("=") else chunkname
    if not name:
        name = fallback or ""
    match = linemarkerpattern.match(text)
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
    try:
        signed = _native.sign(bytes(bytecodeblob))
    except Exception as problem:
        seterror("signing failed: " + str(problem))
        return b""
    seterror("")
    return signed


def buildblob(bytecodeblob):
    try:
        blob = _native.buildblob(bytes(bytecodeblob))
    except Exception as problem:
        seterror("signing failed: " + str(problem))
        return b""
    seterror("")
    return blob


def unpack(blob):
    if not blob or len(blob) < 8:
        return b""
    return blob[8:]


def lasterror():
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
