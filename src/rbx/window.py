import ctypes
import ctypes.wintypes as wt

user32 = ctypes.WinDLL("user32", use_last_error=True)

inputkeyboard = 1
keyeventfkeyup = 0x0002
keyeventfscancode = 0x0008
escapecode = 0x01
tabcode = 0x0F

enumproc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

class mouseinput(ctypes.Structure):
    _fields_ = [
        ("dx", wt.LONG),
        ("dy", wt.LONG),
        ("mousedata", wt.DWORD),
        ("dwflags", wt.DWORD),
        ("time", wt.DWORD),
        ("dwextrainfo", ctypes.c_void_p),
    ]

class keyboardinput(ctypes.Structure):
    _fields_ = [
        ("wvk", wt.WORD),
        ("wscan", wt.WORD),
        ("dwflags", wt.DWORD),
        ("time", wt.DWORD),
        ("dwextrainfo", ctypes.c_void_p),
    ]

class hardwareinput(ctypes.Structure):
    _fields_ = [
        ("umsg", wt.DWORD),
        ("wparaml", wt.WORD),
        ("wparamh", wt.WORD),
    ]

class inputunion(ctypes.Union):
    _fields_ = [
        ("mi", mouseinput),
        ("ki", keyboardinput),
        ("hi", hardwareinput),
    ]

class inputrecord(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("data", inputunion)]

user32.EnumWindows.argtypes = [enumproc, wt.LPARAM]
user32.EnumWindows.restype = wt.BOOL
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.IsWindowVisible.argtypes = [wt.HWND]
user32.IsWindowVisible.restype = wt.BOOL
user32.GetForegroundWindow.restype = wt.HWND
user32.SetForegroundWindow.argtypes = [wt.HWND]
user32.SetForegroundWindow.restype = wt.BOOL
user32.BringWindowToTop.argtypes = [wt.HWND]
user32.BringWindowToTop.restype = wt.BOOL
user32.AttachThreadInput.argtypes = [wt.DWORD, wt.DWORD, wt.BOOL]
user32.AttachThreadInput.restype = wt.BOOL
user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(inputrecord), ctypes.c_int]
user32.SendInput.restype = wt.UINT

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.GetCurrentThreadId.restype = wt.DWORD

def findwindow(pid):
    result = [None]

    def visitor(handle, parameter):
        owner = wt.DWORD(0)
        user32.GetWindowThreadProcessId(handle, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(handle):
            result[0] = handle
            return False
        return True

    callback = enumproc(visitor)
    user32.EnumWindows(callback, 0)
    return result[0]

def getforegroundwindow():
    return user32.GetForegroundWindow()

def foreground(handle):
    if not handle:
        return False
    if user32.GetForegroundWindow() == handle:
        return True
    current = user32.GetForegroundWindow()
    ownerthread = wt.DWORD(0)
    if current:
        user32.GetWindowThreadProcessId(current, ctypes.byref(ownerthread))
    thisthread = kernel32.GetCurrentThreadId()
    if ownerthread.value and ownerthread.value != thisthread:
        user32.AttachThreadInput(thisthread, ownerthread.value, True)
        try:
            user32.BringWindowToTop(handle)
            user32.SetForegroundWindow(handle)
        finally:
            user32.AttachThreadInput(thisthread, ownerthread.value, False)
    else:
        user32.BringWindowToTop(handle)
        user32.SetForegroundWindow(handle)
    return user32.GetForegroundWindow() == handle


def _press_scancode(scancode):
    down = inputrecord()
    down.type = inputkeyboard
    down.data.ki.wvk = 0
    down.data.ki.wscan = scancode
    down.data.ki.dwflags = keyeventfscancode
    up = inputrecord()
    up.type = inputkeyboard
    up.data.ki.wvk = 0
    up.data.ki.wscan = scancode
    up.data.ki.dwflags = keyeventfscancode | keyeventfkeyup
    sequence = (inputrecord * 2)(down, up)
    return user32.SendInput(2, sequence, ctypes.sizeof(inputrecord)) == 2


def pressescape():
    return _press_scancode(escapecode)


def presstab():
    return _press_scancode(tabcode)
