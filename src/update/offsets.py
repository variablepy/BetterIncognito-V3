from dataclasses import dataclass, fields
from typing import ClassVar

CLIENT_VERSION = "version-dad5a61e875c45b3"
JOB_TYPE_NAME = "WaitingHybridScriptsJob"
JOB_STEP_PROLOGUE = bytes.fromhex("488bc44889581048897018")

_layouts = {}

def layout(cls):
    result = dataclass(frozen=True, slots=True)(cls)
    _layouts[result.__name__] = result
    return result

@dataclass(frozen=True, slots=True)
class GCHeader:
    Type: int = 0x0
    MemCat: int = 0x1
    Marked: int = 0x2

@layout
class FakeDataModel:
    Pointer: int = 0x940F410
    RealDataModel: int = 0x1F8

@layout
class TaskScheduler:
    Pointer: int = 0x939FA88
    MaxFPS: int = 0xB0
    Jobs: int = 0xC8
    JobTypeName: int = 0x18
    JobScriptContext: int = 0x1C0
    JobStepIndex: int = 8

@layout
class VisualEngine:
    Pointer: int = 0x8E898F8
    FakeDataModel: int = 0xAF0

@layout
class DataModel:
    Workspace: int = 0x168
    PlaceId: int = 0x1A8
    GameLoaded: int = 0x5E8

@layout
class Instance:
    ClassDescriptor: int = 0x18
    ClassName: int = 0x8
    ChildrenStart: int = 0x70
    ChildrenStride: int = 0x10
    Name: int = 0x68
    Parent: int = 0x60
    Primitive: int = 0x178
    PrimitiveWorld: int = 0x200
    ReportTouch: int = 0x155F5D0

@layout
class ModuleScript:
    ByteCode: int = 0x120
    Flag: int = 0x130
    ModuleVmStates: int = 0x130
    MenuIsOpen: int = 0x135
    State: int = 0x138
    Others: int = 0x160

@layout
class LocalScript:
    AltByteCode: int = 0x128
    ByteCode: int = 0x178

@layout
class ByteCode:
    Digest: int = 0x00
    Buffer: int = 0x18
    Length: int = 0x28
    Capacity: int = 0x30
    Size: ClassVar[int] = 0x40

@layout
class Input:
    Trigger: int = 0x08

@layout
class ScriptContext:
    EncryptedState: int = 0x438
    CoreEncryptedState: int = 0x758
    RequireBypass: int = 0xB58

@layout
class LuaState(GCHeader):
    Status: int = 0x03
    ActiveMemCat: int = 0x04
    SingleStep: int = 0x05
    IsActive: int = 0x06
    OpenUpVal: int = 0x08
    Userdata: int = 0x10
    Top: int = 0x18
    Global: int = 0x20
    StackLast: int = 0x28
    Base: int = 0x30
    Stack: int = 0x38
    Ci: int = 0x40
    StackSize: int = 0x48
    SizeCi: int = 0x4C
    Finalizers: int = 0x50
    NCalls: int = 0x58
    BaseCCalls: int = 0x5A
    CachedSlot: int = 0x5C
    GcList: int = 0x60
    Namecall: int = 0x68
    Gt: int = 0x70
    EndCi: int = 0x78
    BaseCi: int = 0x80
    Size: ClassVar[int] = 0x88

@layout
class CallInfo:
    Base: int = 0x00
    Func: int = 0x08
    Top: int = 0x10
    Proto: int = 0x18
    SavedPc: int = 0x20
    NResults: int = 0x28
    Flags: int = 0x2C
    Size: ClassVar[int] = 0x30

@layout
class Closure(GCHeader):
    StackSize: int = 0x3
    Preload: int = 0x4
    IsC: int = 0x5
    NuPvalues: int = 0x6
    GcList: int = 0x8
    Env: int = 0x10
    Proto: int = 0x18
    DebugName: int = 0x18
    UpRefs: int = 0x20
    Cont: int = 0x20
    CFunction: int = 0x28
    CUpvalues: int = 0x30
    Size: ClassVar[int] = 0x40

@layout
class Proto(GCHeader):
    IsVararg: int = 0x3
    MaxStackSize: int = 0x4
    Nups: int = 0x5
    Flags: int = 0x6
    NumParams: int = 0x7
    ExecData: int = 0x8
    ExecTarget: int = 0x10
    Children: int = 0x18
    LineInfo: int = 0x20
    ExecCount: int = 0x28
    AbsLineInfo: int = 0x30
    GcList: int = 0x38
    DebugName: int = 0x40
    Constants: int = 0x48
    Code: int = 0x50
    CodeEntry: int = 0x58
    ExecFlags: int = 0x60
    Source: int = 0x68
    UserData: int = 0x70
    LocVars: int = 0x78
    TypeInfo: int = 0x80
    UpValues: int = 0x88
    DebugInsn: int = 0x90
    SizeTypeInfo: int = 0x98
    SizeLocVars: int = 0x9C
    LineDefined: int = 0xA0
    SizeK: int = 0xA4
    SizeLineInfo: int = 0xA8
    BytecodeId: int = 0xAC
    SizeCode: int = 0xB0
    SizeChildren: int = 0xB4
    SizeUpvalues: int = 0xB8
    LineGapLog2: int = 0xBC
    FeedbackVec: int = 0xC0
    FeedbackVecSize: int = 0xC8
    FunId: int = 0xCC
    Optimized: int = 0xD0
    Deoptimized: int = 0xD8
    Cost: int = 0xE0
    SharedCode: int = 0xE8
    NewMember: int = 0xE8
    LazyChunk: int = 0xE8
    Size: ClassVar[int] = 0xF0

@layout
class UpVal(GCHeader):
    MarkedOpen: int = 0x3
    Value: int = 0x8
    OwnValue: int = 0x10
    Prev: int = 0x10
    Next: int = 0x18
    ThreadNext: int = 0x20

@layout
class TString(GCHeader):
    AtomFlag: int = 0x4
    Atom: int = 0x6
    Next: int = 0x8
    Hash: int = 0x10
    Length: int = 0x14
    Data: int = 0x18
    Size: ClassVar[int] = 0x20

@layout
class TValue:
    Value: int = 0x0
    Extra: int = 0x8
    Type: int = 0xC
    Size: ClassVar[int] = 0x10

@layout
class GlobalState:
    GcThreshold: int = 0x0000
    TotalBytes: int = 0x0008
    GcDisabled: int = 0x0010
    GcState: int = 0x0011
    CurrentWhite: int = 0x0012
    Gray: int = 0x0018
    Weak: int = 0x0020
    GrayAgain: int = 0x0028
    FreAlloc: int = 0x0030
    Ud: int = 0x0038
    Strt: int = 0x0040
    GcGoal: int = 0x0060
    GcStepMul: int = 0x0064
    GcStepSize: int = 0x0068
    SweepGcPage: int = 0x0070
    FreeGcPages: int = 0x0078
    AllGcPages: int = 0x01B8
    UvHead: int = 0x01C0
    MainThread: int = 0x01E8
    AllPages: int = 0x01F0
    FreePages: int = 0x01F8
    Mt: int = 0x0338
    TmName: int = 0x03A0
    TtName: int = 0x0448
    AllGcPagesCage: int = 0x04B0
    CageUd: int = 0x04B8
    CageAlloc: int = 0x04C0
    FreeGcPagesCage: int = 0x04C8
    SweepGcPageCage: int = 0x0608
    PseudoTemp: int = 0x0610
    Registry: int = 0x0620
    RegistryFree: int = 0x0630
    ErrorJmp: int = 0x0638
    PtrEncKey: int = 0x0640
    RngState: int = 0x0660
    Callbacks: int = 0x0668
    ExecCallbacks: int = 0x06D8
    ExecCallbackData: int = 0x0730
    UdataDirect: int = 0x0930
    TaggedPageSet: int = 0x2DC0
    SweepPageSet: int = 0x3840
    MemCatBytes: int = 0x3848
    UdataGc: int = 0x4048
    UdataMark: int = 0x4448
    Udatamt: int = 0x4848
    WeakRegistry: int = 0x4C48
    WeakRegistryFree: int = 0x4C58
    WeakRegistryTop: int = 0x4C5C
    EmbedderGc: int = 0x4C60
    LightUserdataName: int = 0x4C68
    UdataDirectFields: int = 0x5068
    BuiltinPcall: int = 0x5478
    BuiltinXpcall: int = 0x5480
    PtrEncKeyNew: int = 0x5488
    PtrEncActive: int = 0x54C8
    GcStats: int = 0x54D0
    GcStartTimestamp: int = 0x5570
    GcAtomicStartTimestamp: int = 0x5578
    GcEndTimestamp: int = 0x5580
    LastProtoId: int = 0x5588
    LastClassId: int = 0x558C
    GcSizeClasses: ClassVar[int] = 40

@layout
class LuaTable(GCHeader):
    SafeEnv: int = 0x3
    LSizeNode: int = 0x4
    NodeMask8: int = 0x5
    ReadOnly: int = 0x6
    TMCache: int = 0x7
    SizeArray: int = 0x8
    LastFree: int = 0xC
    ABoundary: int = 0xC
    Metatable: int = 0x10
    GcList: int = 0x18
    Node: int = 0x20
    Array: int = 0x28
    Size: ClassVar[int] = 0x30

@layout
class LuaPage:
    ListPrev: int = 0x00
    ListNext: int = 0x08
    Prev: int = 0x10
    Next: int = 0x18
    PageSize: int = 0x20
    BlockSize: int = 0x24
    FreeList: int = 0x28
    FreeNext: int = 0x30
    BusyBlocks: int = 0x34
    Flags: int = 0x38
    Data: int = 0x40
    DataPtr: int = 0x40

@layout
class LuaObject(GCHeader):
    GcList: int = 0x8
    LClass: int = 0x10
    NumberOfMembers: int = 0x18
    Members: int = 0x20

@layout
class LuauClass(GCHeader):
    GcList: int = 0x8
    Name: int = 0x10
    Id: int = 0x18
    Super: int = 0x20
    StaticMembers: int = 0x28
    PrivateStaticMembers: int = 0x30
    MembersToOffset: int = 0x38
    OffsetToMember: int = 0x40
    Metatable: int = 0x48
    InstanceMetatable: int = 0x50
    NumberOfInstanceMembers: int = 0x58
    NumberOfMembers: int = 0x5C
    NumberOfPrivateFields: int = 0x60
    OwnPrivateFieldsStart: int = 0x64
    NumberOfPrivateStaticMembers: int = 0x68
    IsOpen: int = 0x69
    HasUserInitInChain: int = 0x6A

@layout
class RobloxExtraSpace:
    Next: int = 0x0
    Container: int = 0x8
    Prev: int = 0x10
    Shared: int = 0x18
    AuroraScriptObject: int = 0x30
    Actor: int = 0x48
    Identity: int = 0x58
    InstanceDefiningCapabilities: int = 0x70
    Capabilities: int = 0x80
    Script: int = 0x90
    IsActorVm: int = 0xA0
    IsAuroraScript: int = 0xA1
    AllowThreadSuspendOverride: int = 0xA2
    Yieldable: int = 0xA3
    TaskScheduleState: int = 0xA4
    ExecutionTimeoutSeconds: int = 0xA8
    ScriptCountersCache: int = 0xB0
    Size: ClassVar[int] = 0xB8

@layout
class ModuleStateNode:
    Next: int = 0x0
    Vm: int = 0x10
    Status: int = 0x18

@layout
class ModuleStateMap:
    Head: int = 0x8
    Count: int = 0x10
    NodeNext: ClassVar[int] = ModuleStateNode().Next
    NodeVm: ClassVar[int] = ModuleStateNode().Vm
    NodeStatus: ClassVar[int] = ModuleStateNode().Status

@layout
class Udata(GCHeader):
    Tag: int = 0x3
    Length: int = 0x4
    Metatable: int = 0x8
    Data: int = 0x10
    Size: ClassVar[int] = 0x18

@layout
class Misc:
    Value: int = 0xA0
    StringLength: int = 0x10

@layout
class ObjectValue:
    Value: int = 0xA0

@layout
class ClickDetector:
    FireMouseClick: int = 0x4731F50
    FireRightMouseClick: int = 0x47320F0
    FireMouseHoverEnter: int = 0x47334C0
    FireMouseHoverLeave: int = 0x4733660

@layout
class ProximityPrompt:
    Fire: int = 0x3B5D480

class offsets:
    __slots__ = ()

    def __getattr__(self, name):
        group = _groups.get(name)
        if group is None:
            raise AttributeError(name)
        return group

    def __dir__(self):
        return list(_groups)

    def __getitem__(self, path):
        name, sep, key = path.partition(".")
        if not sep or not name or not key or "." in key:
            raise KeyError("missing offset: " + path)
        group = _groups.get(name)
        if group is None:
            raise KeyError("missing offset: " + path)
        try:
            value = getattr(group, key)
        except AttributeError:
            raise KeyError("missing offset: " + path) from None
        if type(value) is not int:
            raise KeyError("invalid offset: " + path)
        return value

def _entries(group):
    values = {item.name: getattr(group, item.name) for item in fields(group)}
    for cls in reversed(type(group).__mro__):
        for name, value in cls.__dict__.items():
            if not name.startswith("_") and type(value) is int:
                values.setdefault(name, value)
    return values

def _build_groups():
    groups = {}
    for name, layout_class in _layouts.items():
        group = layout_class()
        for field_name, value in _entries(group).items():
            if type(value) is not int:
                raise TypeError(name + "." + field_name + " must be an int")
        groups[name] = group
    return groups

_groups = _build_groups()
_cached = offsets()
OFFSETS = {
    name: _entries(group)
    for name, group in _groups.items()
}

def getoffsets():
    return _cached
