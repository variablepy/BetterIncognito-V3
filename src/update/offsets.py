CLIENT_VERSION = "version-52ce6b53b208434f"

OFFSETS = {
    "FakeDataModel": {
        "Pointer": 0x940D350,
        "RealDataModel": 0x1F8,
    },
    "VisualEngine": {
        "Pointer": 0x8E87878,
        "FakeDataModel": 0xAF0,
    },
    "DataModel": {
        "Workspace": 0x168,
        "PlaceId": 0x1A8,
        "GameLoaded": 0x5E8,
    },
    "Instance": {
        "ClassDescriptor": 0x18,
        "ClassName": 0x8,
        "ChildrenStart": 0x70,
        "ChildrenStride": 0x10,
        "Name": 0x68,
        "Parent": 0x60,
    },
    "ModuleScript": {
        "ByteCode": 0x120,
        "Flag": 0x130,
        "MenuIsOpen": 0x135,
        "State": 0x138,
    },
    "LocalScript": {
        "ByteCode": 0x178,
        "AltByteCode": 0x128,
    },
    "ByteCode": {
        "Digest": 0x00,
        "Buffer": 0x18,
        "Length": 0x28,
        "Capacity": 0x30,
        "Size": 0x40,
    },
    "Input": {
        "Trigger": 0x08,
    },
    "ScriptContext": {
        "RequireBypass": 0xA30,
        "EncryptedState": 0x438,
        "CoreEncryptedState": 0x758,
    },
    "LuaState": {
        "Global": 0x20,
    },
    "GlobalState": {
        "AllGcPages": 0x1B8,
        "AllGcPagesCage": 0x4B0,
    },
    "LuaPage": {
        "ListNext": 0x8,
        "Next": 0x18,
        "PageSize": 0x20,
        "BlockSize": 0x24,
        "BusyBlocks": 0x34,
        "Data": 0x40,
    },
    "Udata": {
        "TT": 0x0,
        "Tag": 0x3,
        "Length": 0x4,
        "Data": 0x10,
    },
    "Misc": {
        "Value": 0xA0,
        "StringLength": 0x10,
    },
    "ObjectValue": {
        "Value": 0xA0,
    },
}


class offsets:
    def __init__(self, table=None):
        self.table = table if isinstance(table, dict) else OFFSETS

    def get(self, path, default=0):
        slot = self.table
        for part in path.split("."):
            if not isinstance(slot, dict) or part not in slot:
                return default
            slot = slot[part]
        return slot if isinstance(slot, (bool, int)) else default


_cached = offsets()


def getoffsets():
    return _cached
