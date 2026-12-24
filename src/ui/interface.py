import os
import sys
import json
import ctypes
import threading
from collections import deque

import webview

basedir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if basedir not in sys.path:
    sys.path.insert(0, basedir)

from src.sploit import sploit
from src.update import paths
from src.ui.mainHTML import content as html_ui
from src.ui.consoleHTML import content as console_ui
from src.ui.manager import EventManager

scripts_path = paths.scriptsdir()
workspace_path = paths.workspacedir()
save_path = os.path.join(paths.appdatadir(), "save.json")
bindir = os.path.join(basedir, "bin")


def workspace_target(file_name):
    text = str(file_name or "").replace("\\", "/").strip()
    if not text or text.startswith("/") or text.startswith("~"):
        raise ValueError("invalid workspace file path")
    parts = []
    for piece in text.split("/"):
        if not piece or piece == ".":
            continue
        if piece == ".." or ":" in piece:
            raise ValueError("invalid workspace file path")
        parts.append(piece)
    if not parts:
        raise ValueError("invalid workspace file path")
    root = os.path.realpath(workspace_path)
    target = os.path.realpath(os.path.join(root, *parts))
    try:
        inside = os.path.normcase(os.path.commonpath([root, target])) == os.path.normcase(root)
    except ValueError:
        inside = False
    if not inside:
        raise ValueError("invalid workspace file path")
    return target


class BetterIncognitoInterfaceAPI:
    MaxWidth = 800
    MaxHeight = 450
    ConsoleWindowHidden = False

    def __init__(self):
        self._attached_window = None
        self._workspace_lock = threading.RLock()
        self._console_lock = threading.Lock()
        self._console_messages = deque()
        self._console_timer = None
        self._console_ready = False
        self._closing = False
        self.engine = sploit()

    def ExecuteScript(self, content: str):
        try:
            ok, detail = self.engine.run(content, show=False)
        except Exception as problem:
            with self._workspace_lock:
                self._workspace_cache = {}
                self._workspace_last_json = None
            message = str(problem) or "Couldn't run your script. Restart Roblox and try again."
            self.Notify("error", message)
            return json.dumps({'success': False, 'message': message})
        with self._workspace_lock:
            self._workspace_cache = {}
            self._workspace_last_json = None
        if not ok:
            message = str(detail) or "Couldn't run your script."
            self.Notify("error", message)
            return json.dumps({'success': False, 'message': message})
        return json.dumps({'success': True, 'message': ""})

    def InitInject(self):
        try:
            ok, detail = self.engine.inject(show=False)
        except Exception as problem:
            message = str(problem) or "Couldn't attach to Roblox. Restart Roblox and try again."
            return json.dumps({'success': False, 'message': message})
        if not ok:
            message = str(detail) or "Couldn't attach to Roblox. Restart Roblox and try again."
            return json.dumps({'success': False, 'message': message})
        runner = self.engine.runner
        if runner is None or not runner.holderaddr():
            return json.dumps({'success': False, 'message': "The listener isn't running. Click Attach and try again."})
        return json.dumps({'success': True, 'message': "Attached to Roblox."})

    def GetStatus(self):
        runner = self.engine.runner
        attached = bool(runner is not None and runner.running and runner.usable() and runner.holderaddr())
        pid = 0
        if runner is not None and getattr(runner, "mem", None) is not None:
            pid = getattr(runner.mem, "pid", 0) or 0
        return json.dumps({'attached': attached, 'pid': int(pid)})

    def FetchAppVersion(self):
        return "3"

    def FetchIDEData(self):
        path = os.path.join(bindir, 'api-docs.json')
        if not os.path.isfile(path):
            return "{}"
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()

    def MinimizeWindow(self):
        self._attached_window.minimize()

    def CloseWindow(self):
        self.stopConsole()
        try:
            self.engine.stopbridge()
        except Exception:
            pass
        self._attached_window.destroy()
        if BetterIncognitoInterface.console_window is not None:
            BetterIncognitoInterface.console_window.destroy()

    def FetchStoredScripts(self):
        scripts = []
        if os.path.isdir(scripts_path):
            for directory in os.listdir(scripts_path):
                if directory.endswith(('.lua', '.luau', '.txt')):
                    filePath = os.path.join(scripts_path, directory)
                    with open(filePath, 'r', encoding='utf-8') as file:
                        scripts.append({'name': directory, 'content': file.read()})
        return json.dumps(scripts)

    def FetchWorkspaceFiles(self, known_signature=None):
        with self._workspace_lock:
            return self._fetchWorkspaceFiles(known_signature)

    def _fetchWorkspaceFiles(self, known_signature):
        cache = getattr(self, "_workspace_cache", None)
        if cache is None:
            cache = {}
        files = []
        seen = {}
        if os.path.isdir(workspace_path):
            for root, dirs, names in os.walk(workspace_path):
                dirs.sort()
                for name in sorted(names):
                    path = os.path.join(root, name)
                    relative = os.path.relpath(path, workspace_path).replace(os.sep, "/")
                    stat_key = None
                    try:
                        info = os.stat(path)
                        stat_key = (info.st_mtime_ns, info.st_ctime_ns, info.st_ino, info.st_size)
                    except OSError:
                        pass
                    cached = cache.get(path) if stat_key is not None else None
                    cacheable = True
                    if cached is not None and cached[0] == stat_key:
                        entry = cached[1]
                    else:
                        content = ""
                        binary = False
                        try:
                            if stat_key is not None and stat_key[3] > 2 * 1024 * 1024:
                                binary = True
                            else:
                                with open(path, 'rb') as file:
                                    content = file.read().decode('utf-8')
                                if '\x00' in content:
                                    content = ""
                                    binary = True
                        except UnicodeDecodeError:
                            content = ""
                            binary = True
                        except OSError:
                            content = ""
                            binary = True
                            cacheable = False
                        entry = {'name': relative, 'content': content, 'binary': binary}
                    if stat_key is not None and cacheable:
                        seen[path] = (stat_key, entry)
                    files.append(entry)
        files.sort(key=lambda item: item['name'].lower())
        self._workspace_cache = seen
        if files != getattr(self, "_workspace_entries", None):
            self._workspace_entries = files
            self._workspace_signature = getattr(self, "_workspace_signature", 0) + 1
            self._workspace_last_json = None
        signature = self._workspace_signature
        if known_signature == signature:
            return json.dumps({'signature': signature, 'files': None})
        if getattr(self, "_workspace_last_json", None) is None:
            self._workspace_last_json = json.dumps({'signature': signature, 'files': files})
        return self._workspace_last_json

    def SaveWorkspaceFile(self, file_name, content):
        with self._workspace_lock:
            target = workspace_target(file_name)
            parent = os.path.dirname(target)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(target, 'w', encoding='utf-8', newline='') as file:
                file.write(content)
            cache = getattr(self, "_workspace_cache", None)
            if cache is not None:
                cache.pop(target, None)

    def SaveAllScripts(self, files_list):
        os.makedirs(scripts_path, exist_ok=True)
        for file in files_list:
            file_name = str(file.get('fileName', '') or '')
            content = file.get('content', '')
            if not file_name:
                continue
            if file.get('root') == 'workspace':
                self.SaveWorkspaceFile(file_name, content)
                continue
            if not file_name.endswith('.lua') and not file_name.endswith('.luau'):
                file_name += '.lua'
            file_path = os.path.join(scripts_path, file_name)
            with open(file_path, 'w') as f:
                f.write(content)

    def SaveTabs(self, tabsData):
        os.makedirs(paths.appdatadir(), exist_ok=True)
        with open(save_path, 'w', encoding="utf-8") as file:
            file.write(tabsData)

    def LoadTabs(self):
        path = save_path
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding="utf-8") as file:
                    data_json = json.loads(file.read())
                    return json.dumps({'tabs': data_json, 'count': len(data_json)})
            else:
                return json.dumps({'tabs': [], 'count': 0})
        except json.JSONDecodeError:
            return json.dumps({'tabs': [], 'count': 0})

    def CreateScriptFile(self, file_name):
        os.makedirs(scripts_path, exist_ok=True)
        file_path = os.path.join(scripts_path, file_name)
        with open(file_path, 'w') as file:
            file.write('print("BetterIncognito-V3 On Top!")')

    def SaveScriptFile(self, file_name, content):
        if not file_name.endswith('.lua') and not file_name.endswith('.luau'):
            file_name += '.lua'
        os.makedirs(scripts_path, exist_ok=True)
        file_path = os.path.join(scripts_path, file_name)
        with open(file_path, 'w') as file:
            file.write(content)

    def ConsoleWindow(self):
        if getattr(BetterIncognitoInterface, 'console_window', None):
            if not self.ConsoleWindowHidden:
                BetterIncognitoInterface.console_window.hide()
                self.ConsoleWindowHidden = True
            else:
                BetterIncognitoInterface.console_window.show()
                self.ConsoleWindowHidden = False
        else:
            BetterIncognitoInterface.console_window = webview.create_window(
                'Console',
                html=console_ui,
                height=400, width=700,
                background_color='#242424',
                on_top=False, frameless=True,
                easy_drag=False, zoomable=False
            )
            BetterIncognitoInterface.console_window.events.loaded += self.consoleLoaded

    def messageHandler(self, data):
        if not getattr(BetterIncognitoInterface, 'console_window', None):
            return
        with self._console_lock:
            if self._closing:
                return
            self._console_messages.append(list(data["args"]))
            self._scheduleConsole()

    def consoleLoaded(self):
        with self._console_lock:
            self._console_ready = True
            self._scheduleConsole()

    def _scheduleConsole(self):
        if self._closing or not self._console_ready or self._console_timer is not None or not self._console_messages:
            return
        self._console_timer = threading.Timer(0.032, self._flushConsole)
        self._console_timer.daemon = True
        self._console_timer.start()

    def _flushConsole(self):
        with self._console_lock:
            if self._closing:
                self._console_timer = None
                return
            batch = [self._console_messages.popleft() for _ in range(min(256, len(self._console_messages)))]
        try:
            window = BetterIncognitoInterface.console_window
            if window is not None and batch:
                window.evaluate_js(f'printMessages({json.dumps(batch)})')
        finally:
            with self._console_lock:
                self._console_timer = None
                self._scheduleConsole()

    def stopConsole(self):
        with self._console_lock:
            self._closing = True
            if self._console_timer is not None:
                self._console_timer.cancel()
                self._console_timer = None
            self._console_messages.clear()

    def Notify(self, kind, message):
        if self._attached_window is not None:
            payload = json.dumps(str(kind or "info"))
            text = json.dumps(str(message or ""))
            self._attached_window.evaluate_js(f"notify({payload}, {text});")

    def startResize(self, corner):
        edges = {'left': 1, 'right': 2, 'top': 3, 'top-left': 4,
                 'top-right': 5, 'bottom': 6, 'bottom-left': 7, 'bottom-right': 8}
        if corner not in edges:
            raise ValueError("Invalid resize edge")
        window = self._attached_window
        if window is None or window.native is None:
            return
        from System import Action

        def begin_resize():
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            user32.ReleaseCapture.argtypes = []
            user32.ReleaseCapture.restype = ctypes.c_int
            user32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
            user32.PostMessageW.restype = ctypes.c_int
            user32.ReleaseCapture()
            hwnd = window.native.Handle.ToInt64()
            if not user32.PostMessageW(hwnd, 0x0112, 0xF000 + edges[corner], 0):
                raise ctypes.WinError(ctypes.get_last_error())

        window.native.Invoke(Action(begin_resize))

    def topMost(self, arg: str):
        hwnd = ctypes.windll.user32.FindWindowW(None, "BetterIncognito V3")
        if not hwnd:
            return
        insert_after = -1 if arg == 'enable' else -2
        ctypes.windll.user32.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
        ctypes.windll.user32.SetWindowPos(ctypes.c_void_p(hwnd), ctypes.c_void_p(insert_after), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)


class BetterIncognitoInterface:
    main_window = None
    console_window = None
    interface_api: BetterIncognitoInterfaceAPI = None

    def __init__(self):
        self.interface_api = BetterIncognitoInterfaceAPI()
        self.main_window = webview.create_window(
            'BetterIncognito V3',
            html=html_ui,
            height=525, width=980,
            background_color='#242424',
            on_top=False, frameless=True,
            easy_drag=False, zoomable=False,
            js_api=self.interface_api, resizable=True,
            min_size=(self.interface_api.MaxWidth, self.interface_api.MaxHeight)
        )
        self.interface_api._attached_window = self.main_window
        self.main_window.events.closed += self.interface_api.stopConsole

        EventManager.subscribe('error_message', lambda data: self.interface_api.messageHandler(data))
        EventManager.subscribe("notification", lambda data: self.interface_api.Notify(data.get("type", "info"), data.get("message", "")))

    def start(self):
        set_app_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = [ctypes.c_wchar_p]
        set_app_id.restype = ctypes.c_long
        result = set_app_id("BetterIncognito.V3")
        if result < 0:
            raise OSError(f"Couldn't set the taskbar application ID: HRESULT {result & 0xffffffff:#010x}")
        webview.start(debug=False, icon=os.path.join(basedir, "src", "ui", "assets", "icon.ico"))
