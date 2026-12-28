import hashlib
import os
import re
import subprocess
import tempfile
import threading

from ..update import native

max_source = 2000000
max_diagnostics = 200
diagnostic_pattern = re.compile(r"^.*?:(\d+):(\d+)-(\d+):\s*(?:\(W\d+\)\s*)?([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$")
identifier_pattern = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
fallback_pattern = re.compile(r"^:(\d+):\s*(.*)$", re.S)
reserved_names = frozenset("and break continue do else elseif end false for function if in local nil not or repeat return then true until while".split())
standard_globals = frozenset("""
_G _VERSION assert buffer bit32 coroutine debug error getfenv getmetatable gcinfo ipairs math newproxy next
os pairs pcall print rawequal rawget rawlen rawset require select setfenv setmetatable string table tonumber
tostring type typeof unpack utf8 vector xpcall
""".split())
# debug is overridden so executor additions (getupvalues, getconstants, getstack, ...) type-check as any.
overridden_globals = frozenset(("debug",))
# Roblox scripts default to nonstrict checking. Strict mode flags common dynamic
# patterns such as string.match captures (string?) flowing into string values.
# Scripts that want strict analysis can still opt in with a --!strict header.
luaurc_text = '{"languageMode": "nonstrict"}\n'
cache_lock = threading.Lock()


def _cache_file(prefix, text, suffix):
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:24]
    folder = os.path.join(tempfile.gettempdir(), "betterincognito-luau")
    path = os.path.join(folder, prefix + "-" + digest + suffix)
    if os.path.isfile(path):
        return path
    with cache_lock:
        if os.path.isfile(path):
            return path
        os.makedirs(folder, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=folder, prefix="." + prefix + "-", suffix=".tmp", delete=False) as handle:
                temp = handle.name
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp, path)
            temp = None
        finally:
            if temp is not None:
                try:
                    os.remove(temp)
                except OSError:
                    pass
    return path


def build_definitions(known_globals=None):
    entries = {}
    if isinstance(known_globals, (list, tuple)):
        for item in known_globals:
            if isinstance(item, dict):
                name = item.get("name")
                callable_name = bool(item.get("callable"))
            elif isinstance(item, str):
                name = item
                callable_name = False
            else:
                continue
            if not isinstance(name, str) or not identifier_pattern.match(name):
                continue
            if name in reserved_names:
                continue
            if name in standard_globals and name not in overridden_globals:
                continue
            entries[name] = entries.get(name, False) or callable_name
    lines = ["-- Generated from the editor autocomplete globals; do not edit."]
    for name in sorted(entries):
        if entries[name]:
            lines.append("declare function " + name + "(...: any): any")
        else:
            lines.append("declare " + name + ": any")
    return "\n".join(lines) + "\n"


def _parse_diagnostics(output):
    diagnostics = []
    for raw in output.splitlines():
        line = raw.rstrip("\r")
        match = diagnostic_pattern.match(line)
        if not match:
            if diagnostics and line.strip() and not line.startswith("["):
                diagnostics[-1]["message"] += "\n" + line.strip()
            continue
        if len(diagnostics) >= max_diagnostics:
            break
        code = match.group(4)
        message = match.group(5).strip()
        if code == "DeprecatedApi":
            continue
        if code == "TypeError" and message.startswith("Type inference failed to complete"):
            continue
        start_line = max(1, int(match.group(1)))
        start_column = max(1, int(match.group(2)))
        end_column = max(start_column, int(match.group(3))) + 1
        severity = "error" if code in ("SyntaxError", "TypeError", "UnknownRequire") or code.endswith("Error") else "warning"
        diagnostics.append({
            "line": start_line,
            "column": start_column,
            "endLine": start_line,
            "endColumn": end_column,
            "severity": severity,
            "code": code,
            "message": message,
        })
    return diagnostics


def _analyze_lsp(executable, source, known_globals, timeout):
    definitions_text = build_definitions(known_globals)
    definitions_path = _cache_file("definitions", definitions_text, ".d.luau")
    luaurc_path = _cache_file("luaurc", luaurc_text, ".luaurc")
    folder = tempfile.mkdtemp(prefix="bi-luau-")
    source_path = os.path.join(folder, "script.luau")
    try:
        with open(source_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(source)
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        # The roblox platform crashes luau-lsp 1.71.0 when debug is redeclared, and
        # Roblox globals are supplied by our definitions anyway.
        completed = subprocess.run(
            [
                executable,
                "analyze",
                "--platform=standard",
                "--flag",
                "LuauSolverV2=false",
                "--base-luaurc",
                luaurc_path,
                "--definitions",
                "@betterincognito=" + definitions_path,
                "--formatter=plain",
                source_path,
            ],
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            creationflags=flags,
        )
        if completed.returncode != 0:
            detail = completed.stderr.decode("utf-8", "replace").strip().splitlines()
            raise RuntimeError("luau-lsp exited with code %d%s" % (completed.returncode, (": " + detail[-1]) if detail else ""))
        return _parse_diagnostics(completed.stdout.decode("utf-8", "replace"))
    finally:
        try:
            os.remove(source_path)
        except OSError:
            pass
        try:
            os.rmdir(folder)
        except OSError:
            pass


def _fallback_diagnostics(source):
    from . import bytecode

    raw = bytecode.compile(source)
    if raw:
        return []
    message = bytecode.normalizecompilererror(bytecode.lasterror()) or "luau compilation failed"
    match = fallback_pattern.match(message)
    if match:
        start_line = max(1, int(match.group(1)))
        detail = match.group(2).strip() or "luau compilation failed"
    else:
        start_line = 1
        detail = message.strip() or "luau compilation failed"
    return [{
        "line": start_line,
        "column": 1,
        "endLine": start_line,
        "endColumn": 2,
        "severity": "error",
        "code": "SyntaxError",
        "message": detail,
    }]


def analyze(source, known_globals=None, timeout=10):
    if not isinstance(source, str):
        raise ValueError("Luau source must be a string")
    if len(source) > max_source:
        raise ValueError("script is too large to analyze")
    source = source.removeprefix("\ufeff")
    executable = native.luau_lsp_path()
    lsp_error = ""
    if native._valid_executable(executable):
        try:
            diagnostics = _analyze_lsp(executable, source, known_globals, timeout)
            return {"ok": True, "engine": "luau-lsp", "diagnostics": diagnostics}
        except Exception as problem:
            lsp_error = str(problem) or problem.__class__.__name__
    try:
        diagnostics = _fallback_diagnostics(source)
        result = {"ok": True, "engine": "luau-compile", "diagnostics": diagnostics}
        if lsp_error:
            result["fallback"] = lsp_error
        if native.luau_lsp_pending():
            result["pending"] = True
        return result
    except Exception as problem:
        return {"ok": False, "engine": "none", "diagnostics": [], "error": lsp_error or str(problem)}
