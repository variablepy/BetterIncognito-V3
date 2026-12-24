local bi = {}

bi.name = "BetterIncognito V3"
bi.version = "3.0"
bi.store = {}
bi.pending = {}
bi.bridgeurl = "http://127.0.0.1:BRIDGEPORT"

local realenv = getfenv(0)
local gametable = rawget(realenv, "_G")
local sharedtable = rawget(realenv, "shared")

if type(gametable) ~= "table" then
	gametable = {}
end
if type(sharedtable) ~= "table" then
	sharedtable = {}
end

bi.realenv = realenv
bi.gametable = gametable
bi.sharedtable = sharedtable

local exported = setmetatable({}, {
	__index = function(_, key)
		if key == "_G" then
			return gametable
		end
		if key == "shared" then
			return sharedtable
		end
		local value = rawget(bi.store, key)
		if value ~= nil then
			return value
		end
		return rawget(realenv, key)
	end,
	__newindex = function(_, key, value)
		rawset(bi.store, key, value)
		rawset(realenv, key, value)
	end,
})

bi.exported = exported

function bi.addfunc(name, value)
	rawset(bi.store, name, value)
	rawset(realenv, name, value)
end

function bi.getfunc(name)
	return rawget(bi.store, name)
end

function bi.finish()
	local gameg = setmetatable({}, {
		__index = function(_, key)
			return bi.reachable(key)
		end,
		__newindex = function(_, key, value)
			rawset(realenv, key, value)
		end,
	})

	local owng = {}
	for key, value in pairs(gametable) do
		rawset(owng, key, value)
	end

	rawset(bi.gameenv, "_G", gameg)
	rawset(realenv, "_G", owng)
	rawset(exported, "_G", owng)

	for name, value in pairs(bi.store) do
		rawset(realenv, name, value)
	end
end
