local ez = {}

ez.name = "ezsploit"
ez.version = "1.0"
ez.store = {}
ez.pending = {}
ez.bridgeurl = "http://127.0.0.1:BRIDGEPORT"

local realenv = getfenv(0)
local gametable = rawget(realenv, "_G")
local sharedtable = rawget(realenv, "shared")

if type(gametable) ~= "table" then
	gametable = {}
end
if type(sharedtable) ~= "table" then
	sharedtable = {}
end

ez.realenv = realenv
ez.gametable = gametable
ez.sharedtable = sharedtable

local exported = setmetatable({}, {
	__index = function(_, key)
		if key == "_G" then
			return gametable
		end
		if key == "shared" then
			return sharedtable
		end
		local value = rawget(ez.store, key)
		if value ~= nil then
			return value
		end
		return rawget(realenv, key)
	end,
	__newindex = function(_, key, value)
		rawset(ez.store, key, value)
		rawset(realenv, key, value)
	end,
})

ez.exported = exported

function ez.addfunc(name, value)
	rawset(ez.store, name, value)
	rawset(realenv, name, value)
end

function ez.getfunc(name)
	return rawget(ez.store, name)
end

function ez.finish()
	local gameg = setmetatable({}, {
		__index = function(_, key)
			return ez.reachable(key)
		end,
		__newindex = function(_, key, value)
			rawset(realenv, key, value)
		end,
	})

	local owng = {}
	for key, value in pairs(gametable) do
		rawset(owng, key, value)
	end

	rawset(ez.gameenv, "_G", gameg)
	rawset(realenv, "_G", owng)
	rawset(exported, "_G", owng)

	for name, value in pairs(ez.store) do
		rawset(realenv, name, value)
	end
end
