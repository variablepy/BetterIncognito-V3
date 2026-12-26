import time

from .instance import instance
from .mem import memory

homename = "LuaApp"

processname = "RobloxPlayerBeta.exe"

class attachment:
    def __init__(self, offs, name=processname):
        self.offs = offs
        self.name = name
        self.mem = memory()
        self.datamodel = instance(self.mem, offs)
        self.error = ""

    def fail(self, message):
        self.error = message
        return False

    def fake(self):
        pointer = self.offs.get("FakeDataModel.Pointer")
        if not pointer:
            return 0
        return self.mem.readptr(self.mem.base + pointer)

    def real(self):
        fakeaddress = self.fake()
        if not fakeaddress:
            return 0
        realoffset = self.offs.get("FakeDataModel.RealDataModel")
        if not realoffset:
            return 0
        return self.mem.readptr(fakeaddress + realoffset)

    def visualengine(self):
        pointer = self.offs.get("VisualEngine.Pointer")
        if not pointer:
            return 0
        return self.mem.readptr(self.mem.base + pointer)

    def visualdatamodel(self):
        engine = self.visualengine()
        if not engine:
            return 0
        fakerelative = self.offs.get("VisualEngine.FakeDataModel")
        if not fakerelative:
            return 0
        fakeaddress = self.mem.readptr(engine + fakerelative)
        if not fakeaddress:
            return 0
        realoffset = self.offs.get("FakeDataModel.RealDataModel")
        if not realoffset:
            return 0
        return self.mem.readptr(fakeaddress + realoffset)

    def resolvedatamodel(self):
        candidates = [self.visualdatamodel(), self.real()]
        best = 0
        bestcount = -1
        for address in candidates:
            if not address:
                continue
            candidate = instance(self.mem, self.offs, address)
            if not candidate.name():
                continue
            count = candidate.childcount()
            if count > bestcount:
                bestcount = count
                best = address
        return best

    def placeid(self, dm_addr=None):
        addr = dm_addr if dm_addr is not None else self.datamodel.addr
        if not addr:
            return 0
        offset = self.offs.get("DataModel.PlaceId")
        if not offset:
            return 0
        return self.mem.readptr(addr + offset)

    def gameloaded(self, dm_addr=None):
        addr = dm_addr if dm_addr is not None else self.datamodel.addr
        if not addr:
            return False
        offset = self.offs.get("DataModel.GameLoaded")
        if offset:
            flag = self.mem.readbytes(addr + offset, 1)
            return bool(flag and flag != b"\x00")
        return False

    def refresh(self):
        self.datamodel = instance(self.mem, self.offs)
        if not self.mem.valid():
            return self.fail("roblox is not attached")
        realaddress = self.resolvedatamodel()
        if not realaddress:
            return self.fail("datamodel pointer is null; is roblox loading")
        candidate = instance(self.mem, self.offs, realaddress)
        pid = self.placeid(realaddress)
        title = candidate.name()
        if self.offs.get("DataModel.PlaceId"):
            if pid == 0:
                return self.fail("roblox is on the home screen; join a game")
        elif not title:
            return self.fail("failed to read the datamodel name")
        elif title == homename:
            return self.fail("roblox is on the home screen; join a game")
        self.datamodel = candidate
        self.error = ""
        return True

    def attach(self, timeout=30.0):
        if not self.mem.attach(self.name, writable=True):
            return self.fail("failed to attach to " + self.name)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.refresh():
                players = self.datamodel.findchild("Players")
                if not players:
                    self.fail("players service is missing; join a game")
                elif not players.childcount():
                    self.fail("local player is not ready; join a game")
                else:
                    return True
            time.sleep(0.1)
        if not self.error:
            self.fail("timed out waiting for a game to load")
        return False

    def detach(self):
        self.mem.detach()
        self.datamodel = instance(self.mem, self.offs)

    def workspace(self):
        if not self.datamodel:
            return instance(self.mem, self.offs)
        raw = self.mem.readptr(self.datamodel.addr + self.offs.get("DataModel.Workspace"))
        return instance(self.mem, self.offs, raw)

    def players(self):
        return self.datamodel.findchild("Players")
