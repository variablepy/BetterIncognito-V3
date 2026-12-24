import os
import sys
import json
import time

import win32api
import pygetwindow as gw
import pyautogui
import webview

basedir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if basedir not in sys.path:
    sys.path.insert(0, basedir)

from src.sploit import sploit
from ui.mainHTML import content as html_ui
from ui.consoleHTML import content as console_ui
from ui.manager import EventManager

scripts_path = os.path.join(basedir, "scripts")
bindir = os.path.join(basedir, "bin")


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
            if not ok:
                self.SendNotification(str(detail), "BetterIncognito V3")
            return json.dumps({'success': bool(ok), 'message': "" if ok else str(detail)})
        except Exception as problem:
            self.SendNotification(str(problem), "BetterIncognito V3")
            return json.dumps({'success': False, 'message': str(problem)})

    def InitInject(self):
        try:
            ok, detail = self.engine.inject(show=False)
        except Exception as problem:
            return json.dumps({'success': False, 'message': str(problem)})
        if not ok:
            return json.dumps({'success': False, 'message': str(detail)})
        runner = self.engine.runner
        if runner is None or not runner.holderaddr():
            return json.dumps({'success': False, 'message': "Attach failed: listener not found"})
        return json.dumps({'success': True, 'message': "Successfully attached!"})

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

    def SaveAllScripts(self, files_list):
        os.makedirs(scripts_path, exist_ok=True)
        for file in files_list:
            file_name = file['fileName']
            content = file['content']
            if not file_name.endswith('.lua'):
                file_name += '.lua'
            file_path = os.path.join(scripts_path, file_name)
            with open(file_path, 'w') as f:
                f.write(content)

    def SaveTabs(self, tabsData):
        os.makedirs(bindir, exist_ok=True)
        with open(os.path.join(bindir, 'save.json'), 'w', encoding="utf-8") as file:
            file.write(tabsData)

    def LoadTabs(self):
        path = os.path.join(bindir, 'save.json')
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
            file.write('print("BETTER INCOGNITO V3 ON TOP!!")')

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
                'BetterIncognito V3 Console',
                html=console_ui,
                height=400, width=700,
                background_color='#242424',
                on_top=True, frameless=True,
                easy_drag=False, zoomable=False
            )

    def messageHandler(self, data):
        if getattr(BetterIncognitoInterface, 'console_window', None):
            BetterIncognitoInterface.console_window.evaluate_js(f'printMessage(...{json.dumps(data["args"])})')

    def SendNotification(self, data, title="BetterIncognito V3"):
        if self._attached_window is not None:
            self._attached_window.evaluate_js(f"showNotification('{data}', '{title}');")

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
        if arg == 'enable':
            self._attached_window.on_top = True
        elif arg == 'disable':
            self._attached_window.on_top = False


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
        EventManager.subscribe("notification", lambda data: self.interface_api.SendNotification(data))

    def start(self):
        webview.start(debug=False)
