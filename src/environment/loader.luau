local bi = {}

bi.name = "BetterIncognito V3"
bi.version = "3.0"
bi.store = {}
bi.executorclosures = setmetatable({}, { __mode = "k" })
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
	if type(value) == "function" then
		bi.executorclosures[value] = true
	end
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

function bi.httpPost(path, payload, timeout)
	local service = game:GetService("HttpService")
	local running = coroutine.running()
	local done = false
	local status = 0
	local body = ""
	local dispatched, problem = pcall(function()
		service:RequestInternal({
			Url = bi.bridgeurl .. path,
			Method = "POST",
			Body = payload or "",
			Headers = { ["Content-Type"] = "text/plain" },
		}):Start(function(success, response)
			if success and response ~= nil then
				status = response.StatusCode
				body = response.Body
			end
			if not done then
				done = true
				task.spawn(running)
			end
		end)
	end)
	if not dispatched then
		return nil, tostring(problem)
	end
	local deadline = os.clock() + (timeout or 8)
	while not done and os.clock() < deadline do
		coroutine.yield()
	end
	if not done then
		return nil, "the bridge did not answer in time"
	end
	return body, status
end
