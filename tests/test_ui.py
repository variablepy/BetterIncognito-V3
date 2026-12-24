import ast
from collections import deque
import json
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ui import interface


class UITests(unittest.TestCase):
    def setUp(self):
        self.api = interface.BetterIncognitoInterfaceAPI.__new__(interface.BetterIncognitoInterfaceAPI)
        self.api._workspace_lock = threading.RLock()
        self.api._console_lock = threading.Lock()
        self.api._console_messages = deque()
        self.api._console_timer = None
        self.api._console_ready = False
        self.api._closing = False

    def test_workspace_unchanged_and_updates(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(interface, "workspace_path", directory):
            self.api.SaveWorkspaceFile("folder/a.lua", "one")
            first = json.loads(self.api.FetchWorkspaceFiles())
            self.assertEqual(first["files"][0]["content"], "one")
            with patch("builtins.open", side_effect=AssertionError("Unchanged text reread")):
                unchanged = json.loads(self.api.FetchWorkspaceFiles(first["signature"]))
            self.assertIsNone(unchanged["files"])
            self.assertLess(len(json.dumps(unchanged)), len(json.dumps(first)))
            self.api.SaveWorkspaceFile("folder/a.lua", "two")
            changed = json.loads(self.api.FetchWorkspaceFiles(first["signature"]))
            self.assertGreater(changed["signature"], first["signature"])
            self.assertEqual(changed["files"][0]["content"], "two")
            path = Path(directory, "folder/a.lua")
            path.write_text("external update", encoding="utf-8")
            external = json.loads(self.api.FetchWorkspaceFiles(changed["signature"]))
            self.assertEqual(external["files"][0]["content"], "external update")
            path.unlink()
            deleted = json.loads(self.api.FetchWorkspaceFiles(external["signature"]))
            self.assertEqual(deleted["files"], [])
            self.assertEqual(self.api._workspace_cache, {})

    def test_workspace_binary_empty_and_path_guard(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(interface, "workspace_path", directory):
            Path(directory, "binary").write_bytes(bytes([0, 1, 2, 255]))
            Path(directory, "empty").write_bytes(b"")
            first = json.loads(self.api.FetchWorkspaceFiles())
            entries = {entry["name"]: entry for entry in first["files"]}
            self.assertTrue(entries["binary"]["binary"])
            self.assertFalse(entries["empty"]["binary"])
            self.assertEqual(entries["empty"]["content"], "")
            for name in ("../escape", "/absolute", "C:/absolute", "a/../../escape"):
                with self.assertRaises(ValueError):
                    self.api.SaveWorkspaceFile(name, "bad")

    def test_batch_save_routes_by_root(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = str(Path(directory, "workspace"))
            scripts = str(Path(directory, "scripts"))
            with patch.object(interface, "workspace_path", workspace), patch.object(interface, "scripts_path", scripts):
                self.api.SaveAllScripts([
                    {"fileName": "same", "content": "script", "root": "scripts"},
                    {"fileName": "same", "content": "workspace", "root": "workspace"},
                ])
                self.assertEqual(Path(scripts, "same.lua").read_text(), "script")
                self.assertEqual(Path(workspace, "same").read_text(), "workspace")

    def test_console_batches_and_shutdown(self):
        window = Mock()
        with patch.object(interface.BetterIncognitoInterface, "console_window", window), patch.object(interface.threading, "Timer") as timer:
            for number in range(600):
                self.api.messageHandler({"args": [str(number), "Enum.MessageType.MessageOutput"]})
            timer.assert_not_called()
            self.api.consoleLoaded()
            self.assertEqual(timer.call_count, 1)
            for _ in range(3):
                self.api._flushConsole()
            self.assertEqual(window.evaluate_js.call_count, 3)
            batches = [json.loads(call.args[0][len("printMessages("):-1]) for call in window.evaluate_js.call_args_list]
            self.assertEqual([len(batch) for batch in batches], [256, 256, 88])
            self.assertEqual([item[0] for batch in batches for item in batch], [str(i) for i in range(600)])
            self.api.messageHandler({"args": ["pending"]})
            self.api.stopConsole()
            self.assertFalse(self.api._console_messages)
            timer.return_value.cancel.assert_called_once()
            self.api.messageHandler({"args": ["after shutdown"]})
            self.assertFalse(self.api._console_messages)

    def test_native_resize_dispatch(self):
        native = Mock()
        native.Handle.ToInt64.return_value = 0x123456789
        native.Invoke.side_effect = lambda action: action()
        self.api._attached_window = SimpleNamespace(native=native)
        user32 = Mock()
        user32.PostMessageW.return_value = 1
        with patch.dict(sys.modules, {"System": SimpleNamespace(Action=lambda callback: callback)}), patch.object(interface.ctypes, "WinDLL", return_value=user32):
            edges = ("left", "right", "top", "top-left", "top-right", "bottom", "bottom-left", "bottom-right")
            for number, edge in enumerate(edges, 1):
                self.api.startResize(edge)
                user32.PostMessageW.assert_called_with(0x123456789, 0x0112, 0xF000 + number, 0)
            self.assertEqual(user32.ReleaseCapture.call_count, 8)
            with self.assertRaises(ValueError):
                self.api.startResize("invalid")

    def test_window_minimum_size(self):
        window = Mock()
        with patch.object(interface, "BetterIncognitoInterfaceAPI") as api_type, patch.object(interface.webview, "create_window", return_value=window) as create, patch.object(interface.EventManager, "subscribe"):
            api_type.return_value.MaxWidth = 800
            api_type.return_value.MaxHeight = 450
            interface.BetterIncognitoInterface()
            self.assertTrue(create.call_args.kwargs["resizable"])
            self.assertEqual(create.call_args.kwargs["min_size"], (800, 450))

    def test_python_syntax(self):
        root = Path(__file__).resolve().parents[1]
        for path in [root / "main.pyw", *(root / "src/ui").glob("*.py")]:
            compile(ast.parse(path.read_text(encoding="utf-8")), str(path), "exec")


if __name__ == "__main__":
    unittest.main()
