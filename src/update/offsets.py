CLIENT_VERSION = "version-52ce6b53b208434f"

OFFSETS = {
    "FakeDataModel": {
        "Pointer": 0x940D350,
        "RealDataModel": 0x1F8,
    },
    "TaskScheduler": {
        "Pointer": 0x939D9D8,
        "MaxFPS": 0xB0,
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
        "Primitive": 0x178,
        "PrimitiveWorld": 0x200,
        "ReportTouch": 0x155F570,
    },
    "ModuleScript": {
        "ByteCode": 0x120,
        "Flag": 0x130,
        "ModuleVmStates": 0x130,
        "MenuIsOpen": 0x135,
        "State": 0x138,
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
        "EncryptedState": 0x438,
        "CoreEncryptedState": 0x758,
    },
    "LuaState": {
        "Userdata": 0x10,
        "Top": 0x18,
        "Global": 0x20,
        "StackLast": 0x28,
        "Base": 0x30,
        "Stack": 0x38,
        "Ci": 0x40,
        "GcList": 0x60,
        "Namecall": 0x68,
        "Gt": 0x70,
        "EndCi": 0x78,
        "BaseCi": 0x80,
    },
    "CallInfo": {
        "Size": 0x30,
        "Base": 0x0,
        "Func": 0x8,
        "Top": 0x10,
        "Proto": 0x18,
        "SavedPc": 0x20,
        "NResults": 0x28,
        "Flags": 0x2C,
    },
    "Closure": {
        "StackSize": 0x3,
        "Preload": 0x4,
        "IsC": 0x5,
        "NuPvalues": 0x6,
        "GcList": 0x8,
        "Env": 0x10,
        "Proto": 0x18,
        "UpRefs": 0x20,
        "DebugName": 0x18,
        "Cont": 0x20,
        "CFunction": 0x28,
        "CUpvalues": 0x30,
    },
    "Proto": {
        "IsVararg": 0x3,
        "MaxStackSize": 0x4,
        "Nups": 0x5,
        "Flags": 0x6,
        "NumParams": 0x7,
        "Children": 0x18,
        "LineInfo": 0x20,
        "GcList": 0x38,
        "DebugName": 0x40,
        "Constants": 0x48,
        "Code": 0x50,
        "Source": 0x68,
        "LineDefined": 0xA0,
        "SizeK": 0xA4,
        "SizeCode": 0xB0,
        "SizeChildren": 0xB4,
        "SizeUpvalues": 0xB8,
    },
    "UpVal": {
        "Value": 0x8,
        "OwnValue": 0x10,
    },
    "TString": {
        "Length": 0x14,
        "Data": 0x18,
    },
    "TValue": {
        "Type": 0xC,
    },
    "GlobalState": {
        "GcThreshold": 0x0,
        "TotalBytes": 0x8,
        "GcDisabled": 0x10,
        "GcState": 0x11,
        "CurrentWhite": 0x12,
        "Gray": 0x18,
        "GrayAgain": 0x28,
        "FreeGcPages": 0x78,
        "GcSizeClasses": 40,
        "AllGcPages": 0x1B8,
        "MainThread": 0x1E8,
        "Mt": 0x338,
        "AllGcPagesCage": 0x4B0,
        "FreeGcPagesCage": 0x4C8,
        "Udatamt": 0x4848,
    },
    "LuaTable": {
        "Size": 0x30,
        "ReadOnly": 0x6,
        "SizeArray": 0x8,
        "Metatable": 0x10,
        "GcList": 0x18,
        "Node": 0x20,
        "Array": 0x28,
    },
    "LuaPage": {
        "ListNext": 0x8,
        "Next": 0x18,
        "PageSize": 0x20,
        "BlockSize": 0x24,
        "FreeNext": 0x30,
        "BusyBlocks": 0x34,
        "Flags": 0x38,
        "Data": 0x40,
    },
    "LuaObject": {
        "Marked": 0x2,
        "GcList": 0x8,
        "LClass": 0x10,
        "NumberOfMembers": 0x18,
        "Members": 0x20,
    },
    "LuauClass": {
        "GcList": 0x8,
        "Name": 0x10,
        "Id": 0x18,
        "Super": 0x20,
        "StaticMembers": 0x28,
        "PrivateStaticMembers": 0x30,
        "MembersToOffset": 0x38,
        "OffsetToMember": 0x40,
        "Metatable": 0x48,
        "InstanceMetatable": 0x50,
    },
    "RobloxExtraSpace": {
        "Script": 0x90,
    },
    "ModuleStateMap": {
        "Head": 0x8,
        "Count": 0x10,
        "NodeNext": 0x0,
        "NodeVm": 0x10,
        "NodeStatus": 0x18,
    },
    "Udata": {
        "Length": 0x4,
        "Metatable": 0x8,
        "Data": 0x10,
    },
    "Misc": {
        "Value": 0xA0,
        "StringLength": 0x10,
    },
    "ObjectValue": {
        "Value": 0xA0,
    },
    "ClickDetector": {
        "FireMouseClick": 0x4730E40,
        "FireRightMouseClick": 0x4730FE0,
        "FireMouseHoverEnter": 0x47323B0,
        "FireMouseHoverLeave": 0x4732550,
    },
    "ProximityPrompt": {
        "Fire": 0x3B5C370,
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
