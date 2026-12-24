import json
import os
import urllib.request

hostbase = "https://getvexor.fyi"
robloxrelative = ("Roblox", "Versions")


def robloxversionsdir():
    local = os.environ.get("LOCALAPPDATA", "")
    if not local:
        return ""
    return os.path.join(local, *robloxrelative)


def detectinstalledversion():
    root = robloxversionsdir()
    if not root or not os.path.isdir(root):
        return ""
    best = ""
    beststamp = 0.0
    for folder in os.listdir(root):
        if not folder.startswith("version-"):
            continue
        exe = os.path.join(root, folder, "RobloxPlayerBeta.exe")
        if not os.path.isfile(exe):
            continue
        stamp = os.path.getmtime(exe)
        if stamp > beststamp:
            beststamp = stamp
            best = folder
    return best


def fetchoffsetjson(version):
    url = hostbase + "/offsets.json"
    if version:
        url = hostbase + "/" + version + "/offsets.json"
    request = urllib.request.Request(url, headers={"User-Agent": "BetterIncognito/3.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


def parseoffsetjson(payload):
    table = {}
    if not isinstance(payload, dict):
        return table
    groups = payload.get("Offsets")
    if isinstance(groups, dict):
        for name, group in groups.items():
            if isinstance(group, dict):
                table[name] = dict(group)
    table["clientversion"] = payload.get("Roblox Version", "")
    return table


def loadtable(version=""):
    target = version or detectinstalledversion()
    table = {}
    if target:
        try:
            table = parseoffsetjson(fetchoffsetjson(target))
        except Exception:
            table = {}
    if not table:
        try:
            table = parseoffsetjson(fetchoffsetjson(""))
        except Exception:
            table = {}
    if not table:
        return {}
    table["clientversion"] = table.get("clientversion") or target
    return table


class offsets:
    def __init__(self, table=None):
        self.table = table if isinstance(table, dict) else loadtable()

    def get(self, path, default=0):
        slot = self.table
        for part in path.split("."):
            if not isinstance(slot, dict):
                return default
            if part not in slot:
                return default
            slot = slot[part]
        if isinstance(slot, bool):
            return slot
        if isinstance(slot, int):
            return slot
        return default


state = {}


def getoffsets():
    cached = state.get("current")
    if cached is None:
        cached = offsets(loadtable())
        state["current"] = cached
    return cached
