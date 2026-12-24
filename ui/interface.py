import os
import sys
import json
import time
import ctypes

import win32api
import pygetwindow as gw
import pyautogui
import webview

basedir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if basedir not in sys.path:
    sys.path.insert(0, basedir)

from src.sploit import sploit
from src.update import paths
from ui.mainHTML import content as html_ui
from ui.consoleHTML import content as console_ui
from ui.manager import EventManager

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
        self.engine = sploit()

    def ExecuteScript(self, content: str):
        try:
            ok, detail = self.engine.run(content, show=False)
        except Exception as problem:
            self._workspace_cache = {}
            self._workspace_last_json = None
            message = str(problem) or "Couldn't run your script. Restart Roblox and try again."
            self.Notify("error", message)
            return json.dumps({'success': False, 'message': message})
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

    def FetchWorkspaceFiles(self):
        cache = getattr(self, "_workspace_cache", None)
        if cache is None:
            cache = {}
        last_json = getattr(self, "_workspace_last_json", None)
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
                        stat_key = (info.st_mtime_ns, info.st_size)
                    except OSError:
                        pass
                    cached = cache.get(path) if stat_key is not None else None
                    if cached is not None and cached[0] == stat_key:
                        entry = cached[1]
                    else:
                        content = ""
                        binary = False
                        try:
                            if stat_key is not None and stat_key[1] > 2 * 1024 * 1024:
                                binary = True
                            else:
                                with open(path, 'rb') as file:
                                    content = file.read().decode('utf-8')
                                if '\x00' in content:
                                    content = ""
                                    binary = True
                        except (OSError, UnicodeDecodeError):
                            content = ""
                            binary = True
                        entry = {'name': relative, 'content': content, 'binary': binary}
                    if stat_key is not None:
                        seen[path] = (stat_key, entry)
                    files.append(entry)
        files.sort(key=lambda item: item['name'].lower())
        self._workspace_cache = seen
        serialized = json.dumps(files)
        if serialized == last_json:
            return last_json
        self._workspace_last_json = serialized
        return serialized

    def SaveWorkspaceFile(self, file_name, content):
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

    def messageHandler(self, data):
        if getattr(BetterIncognitoInterface, 'console_window', None):
            BetterIncognitoInterface.console_window.evaluate_js(f'printMessage(...{json.dumps(data["args"])})')

    def Notify(self, kind, message):
        if self._attached_window is not None:
            payload = json.dumps(str(kind or "info"))
            text = json.dumps(str(message or ""))
            self._attached_window.evaluate_js(f"notify({payload}, {text});")

    def startResize(self, corner):
        LEFT_MOUSE_BUTTON = 0x01

        stateLeft = win32api.GetAsyncKeyState(LEFT_MOUSE_BUTTON)
        beforex, beforey = pyautogui.position()

        window = gw.getWindowsWithTitle('BetterIncognito V3')[0]
        winXbefore, winYbefore = window.left, window.top
        winWbefore, winHbefore = window.width, window.height

        cornerMovement = {
            'bottom-left': lambda bx, by, ax, ay: (bx - ax, ay - by),
            'top-left': lambda bx, by, ax, ay: (bx - ax, by - ay),
            'top-right': lambda bx, by, ax, ay: (ax - bx, ay - by),
            'bottom-right': lambda bx, by, ax, ay: (ax - bx, ay - by),
            'left': lambda bx, by, ax, ay: (bx - ax, 0),
            'right': lambda bx, by, ax, ay: (ax - bx, 0),
            'top': lambda bx, by, ax, ay: (0, by - ay),
            'bottom': lambda bx, by, ax, ay: (0, ay - by),
        }

        while True:
            currentState = win32api.GetAsyncKeyState(LEFT_MOUSE_BUTTON) & 0x8000
            if currentState != stateLeft:
                stateLeft = currentState
                if currentState == 0:
                    break

            afterx, aftery = pyautogui.position()

            totalx, totaly = cornerMovement[corner](beforex, beforey, afterx, aftery)
            newX, newY = winXbefore, winYbefore
            newWidth = winWbefore + totalx if corner not in ['top', 'bottom'] else winWbefore
            newHeight = winHbefore + totaly if corner not in ['left', 'right'] else winHbefore

            window.resizeTo(max(newWidth, self.MaxWidth), max(newHeight, self.MaxHeight))

            if (newWidth >= self.MaxWidth and newHeight >= self.MaxHeight):
                newX = winXbefore if 'right' in corner or corner in ['top', 'bottom'] else winXbefore - totalx
                newY = winYbefore if 'bottom' in corner or corner in ['left', 'right'] else winYbefore - totaly

                window.moveTo(newX, newY)

            beforex, beforey = afterx, aftery
            winXbefore, winYbefore = newX, newY
            winXbefore, winYbefore = newX, newY

            time.sleep(0.001)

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
            js_api=self.interface_api, resizable=True
        )
        self.interface_api._attached_window = self.main_window

        EventManager.subscribe('error_message', lambda data: self.interface_api.messageHandler(data))
        EventManager.subscribe("notification", lambda data: self.interface_api.Notify(data.get("type", "info"), data.get("message", "")))

    def start(self):
        webview.start(debug=False)
