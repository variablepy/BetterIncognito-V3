import os
import sys

COMPILE_DLL_NAME = "compile.dll"

_BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
_LOCAL_APPDATA = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
_APP_DATA_DIR = os.path.join(_LOCAL_APPDATA, "betterincognito")
_SCRIPTS_DIR = os.path.join(_APP_DATA_DIR, "scripts")
_WORKSPACE_DIR = os.path.join(_APP_DATA_DIR, "workspace")
_COMPILE_PATH = os.path.join(_BASE_DIR, COMPILE_DLL_NAME)


def backenddir():
    return _BASE_DIR


def localappdata():
    return _LOCAL_APPDATA


def appdatadir():
    return _APP_DATA_DIR


def scriptsdir():
    return _SCRIPTS_DIR


def workspacedir():
    return _WORKSPACE_DIR


def compilepath():
    return _COMPILE_PATH