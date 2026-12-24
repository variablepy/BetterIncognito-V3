import os

compiledllname = "compile.dll"


def backenddir():
    here = os.path.abspath(__file__)
    return os.path.dirname(os.path.dirname(os.path.dirname(here)))


def workspacedir():
    return os.path.join(backenddir(), "workspace")


def compilepath():
    return os.path.join(backenddir(), compiledllname)
