import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def gui_main():
    from ui.interface import BetterIncognitoInterface

    interface = BetterIncognitoInterface()
    interface.start()
    return 0


def console_main():
    from src import bridge
    from src.sploit import sploit

    windowtitle = "BetterIncognito V3 dev console"
    engine = sploit()
    attached = False

    green = "\x1b[92m"
    red = "\x1b[91m"
    cyan = "\x1b[96m"
    grey = "\x1b[90m"
    reset = "\x1b[0m"

    def good(text):
        print("[" + green + "+" + reset + "] " + text, flush=True)

    def bad(text):
        print("[" + red + "-" + reset + "] " + text, flush=True)

    def note(text):
        print("[" + cyan + "*" + reset + "] " + text, flush=True)

    def setwindowtitle():
        try:
            import ctypes

            ctypes.windll.kernel32.SetConsoleTitleW(windowtitle)
        except Exception:
            pass

    def clear():
        try:
            import ctypes
            import struct

            handle = ctypes.windll.kernel32.GetStdHandle(-11)
            buffer = ctypes.create_string_buffer(22)
            if ctypes.windll.kernel32.GetConsoleScreenBufferInfo(handle, buffer):
                size = struct.unpack("hhhhHhhhhhh", buffer.raw)
                total = size[7] * size[8]
                written = ctypes.c_ulong()
                ctypes.windll.kernel32.FillConsoleOutputCharacterA(handle, ord(" "), total, 0, ctypes.byref(written))
                ctypes.windll.kernel32.FillConsoleOutputAttribute(handle, 7, total, 0, ctypes.byref(written))
                ctypes.windll.kernel32.SetConsoleCursorPosition(handle, 0)
                return
        except Exception:
            pass
        os.system("cls")

    def doattach():
        nonlocal attached
        holder, problem = engine.connect()
        if holder is None:
            return (False, problem)
        try:
            root, offs, problem = engine.attachroot(holder)
            if root is None:
                return (False, problem)
            name = root.name()
            attached = True
            return (True, "attached to " + name)
        finally:
            holder.detach()

    def doinject():
        pid = engine.processpresent()
        if not pid:
            bad("roblox is not running")
            return (False, "")
        good("roblox found on pid " + str(pid))
        time.sleep(0.2)
        note("locating the data model")
        time.sleep(0.2)
        ok, detail = doattach()
        if not ok:
            bad("attach failed: " + str(detail))
            return (False, "")
        good(str(detail))
        time.sleep(0.2)
        note("preparing the carrier")
        time.sleep(0.2)
        ok, detail = engine.inject(show=False)
        if not ok:
            bad("inject failed: " + str(detail))
            return (False, "")
        good("environment injected")
        time.sleep(0.2)
        good("listener ready on port " + str(bridge.port))
        return (True, "")

    def doexecute(source):
        if not source.strip():
            return (False, "nothing to execute")
        if not attached:
            ok, problem = doattach()
            if not ok:
                return (False, problem)
        ok, detail = engine.run(source, show=False)
        if not ok:
            return (False, str(detail))
        return (True, "")

    def readfile(path):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as handle:
                return handle.read()
        except OSError:
            return None

    def runinput(text):
        stripped = text.strip()
        if not stripped:
            return True
        if os.path.isfile(stripped):
            source = readfile(stripped)
            if source is None:
                bad("cannot read " + stripped)
                return False
        else:
            source = text
        ok, detail = doexecute(source)
        if not ok:
            bad(detail)
        return ok

    def prompt():
        lines = []
        while True:
            try:
                label = grey + "> " + reset if not lines else grey + "  " + reset
                line = input(label)
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if lines:
                if not line.strip():
                    block = "\n".join(lines)
                    lines = []
                    clear()
                    runinput(block)
                    continue
                lines.append(line)
                continue
            candidate = line.strip()
            if not candidate:
                continue
            low = candidate.lower()
            if low in ("quit", "exit"):
                return
            if low == "inject":
                clear()
                doinject()
                continue
            if os.path.isfile(candidate) or low.endswith(".lua") or low.endswith(".luau"):
                clear()
                runinput(candidate)
                continue
            lines.append(line)

    setwindowtitle()
    clear()
    doinject()
    time.sleep(5)
    clear()
    try:
        prompt()
    finally:
        engine.stopbridge()
        note("stopped")
    return 0


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args and args[0].lower() in ("--console", "-c", "console", "cli", "--cli"):
        return console_main()
    return gui_main()


if __name__ == "__main__":
    sys.exit(main())
