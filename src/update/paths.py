import os

compiledllname = "compile.dll"


def backenddir():
    here = os.path.abspath(__file__)
    return os.path.dirname(os.path.dirname(os.path.dirname(here)))


def localappdata():
    root = os.environ.get("LOCALAPPDATA")
    if not root:
        root = os.path.join(os.path.expanduser("~"), "AppData", "Local")
    return root


def appdatadir():
    return os.path.join(localappdata(), "betterincognito")


def scriptsdir():
    return os.path.join(appdatadir(), "scripts")


def workspacedir():
    return os.path.join(appdatadir(), "workspace")


def compilepath():
    return os.path.join(backenddir(), compiledllname)
