import ctypes
import os
import threading
import time


class DirectoryWatcher:
    def __init__(self, roots, on_change, on_error, debounce=0.1):
        self.roots = dict(roots)
        self.on_change = on_change
        self.on_error = on_error
        self.debounce = debounce
        self._lock = threading.Lock()
        self._thread = None
        self._stop = None
        self._handles = []
        self._kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self._kernel.CreateEventW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_wchar_p]
        self._kernel.CreateEventW.restype = ctypes.c_void_p
        self._kernel.SetEvent.argtypes = [ctypes.c_void_p]
        self._kernel.SetEvent.restype = ctypes.c_int
        self._kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        self._kernel.CloseHandle.restype = ctypes.c_int
        self._kernel.FindFirstChangeNotificationW.argtypes = [ctypes.c_wchar_p, ctypes.c_int, ctypes.c_uint]
        self._kernel.FindFirstChangeNotificationW.restype = ctypes.c_void_p
        self._kernel.FindNextChangeNotification.argtypes = [ctypes.c_void_p]
        self._kernel.FindNextChangeNotification.restype = ctypes.c_int
        self._kernel.FindCloseChangeNotification.argtypes = [ctypes.c_void_p]
        self._kernel.FindCloseChangeNotification.restype = ctypes.c_int
        self._kernel.WaitForMultipleObjects.argtypes = [ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p), ctypes.c_int, ctypes.c_uint]
        self._kernel.WaitForMultipleObjects.restype = ctypes.c_uint

    def start(self):
        with self._lock:
            if self._thread is not None:
                return
            self._stop = self._kernel.CreateEventW(None, True, False, None)
            if not self._stop:
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                for root, path in self.roots.items():
                    os.makedirs(path, exist_ok=True)
                    handle = self._kernel.FindFirstChangeNotificationW(os.path.abspath(path), True, 0x5F)
                    if handle in (None, ctypes.c_void_p(-1).value):
                        raise ctypes.WinError(ctypes.get_last_error())
                    self._handles.append((root, handle))
                self._thread = threading.Thread(target=self._run, name="ui-files", daemon=True)
                self._thread.start()
            except Exception:
                self._release()
                self._thread = None
                raise

    def _release(self):
        for _, handle in self._handles:
            self._kernel.FindCloseChangeNotification(handle)
        self._handles.clear()
        if self._stop is not None:
            self._kernel.CloseHandle(self._stop)
            self._stop = None

    def _run(self):
        handles = (ctypes.c_void_p * (len(self._handles) + 1))(self._stop, *(handle for _, handle in self._handles))
        pending = set()
        deadline = None
        try:
            while True:
                timeout = 0xFFFFFFFF if deadline is None else max(0, int((deadline - time.monotonic()) * 1000))
                result = self._kernel.WaitForMultipleObjects(len(handles), handles, False, timeout)
                if result == 0:
                    break
                if result == 0xFFFFFFFF:
                    raise ctypes.WinError(ctypes.get_last_error())
                if result == 0x102:
                    changed = pending
                    pending = set()
                    deadline = None
                    for root in sorted(changed):
                        self.on_change(root)
                elif 1 <= result < len(handles):
                    root, handle = self._handles[result - 1]
                    if not self._kernel.FindNextChangeNotification(handle):
                        raise ctypes.WinError(ctypes.get_last_error())
                    pending.add(root)
                    if deadline is None:
                        deadline = time.monotonic() + self.debounce
                    if time.monotonic() >= deadline:
                        changed = pending
                        pending = set()
                        deadline = None
                        for root in sorted(changed):
                            self.on_change(root)
                else:
                    raise OSError(f"Unexpected directory wait result: {result:#x}")
        except Exception as error:
            self.on_error(error)
        finally:
            with self._lock:
                self._release()
                self._thread = None

    def stop(self):
        with self._lock:
            thread = self._thread
            if self._stop is not None:
                self._kernel.SetEvent(self._stop)
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2)
