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
        "ModuleVmStates": 0x130,
        "MenuIsOpen": 0x135,
        "State": 0x138,
        "VmState": 0x138,
        "Others": 0x160,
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
        "ModuleList": 0xB30,
        "EncryptedState": 0x438,
        "CoreEncryptedState": 0x758,
        "LifecycleState": 0x1738,
    },
    "LuaState": {
        "Status": 0x03,
        "Userdata": 0x10,
        "Top": 0x18,
        "Global": 0x20,
        "Ci": 0x40,
        "BaseCi": 0x80,
        "Size": 0x88,
        "BlockSize": 0x90,
    },
    "GlobalState": {
        "CurrentWhite": 0x12,
        "AllGcPages": 0x1B8,
        "MainThread": 0x1E8,
        "AllGcPagesCage": 0x4B0,
    },
    "LuaPage": {
        "ListPrev": 0x0,
        "ListNext": 0x8,
        "Prev": 0x10,
        "Next": 0x18,
        "PageSize": 0x20,
        "BlockSize": 0x24,
        "FreeList": 0x28,
        "FreeNext": 0x30,
        "BusyBlocks": 0x34,
        "Flags": 0x38,
        "Data": 0x40,
    },
    "LuaObject": {
        "Type": 0x0,
        "Marked": 0x2,
    },
    "RobloxExtraSpace": {
        "Script": 0x90,
    },
    "ModuleStateMap": {
        "Head": 0x8,
        "Count": 0x10,
        "NodeSize": 0x18,
        "NodeNext": 0x0,
        "NodeVm": 0x10,
        "NodeStatus": 0x18,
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
