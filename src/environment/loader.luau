local bi = {}
bi.rawgame = game
bi.rawrequire = require

bi.name = "BetterIncognito V3"
bi.version = "3.0"
bi.store = {}
bi.bridgeurl = "http://127.0.0.1:BRIDGEPORT"
bi.bridgetoken = "BRIDGETOKEN"

local httpservice = bi.rawgame:GetService("HttpService")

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

function bi.addfunc(name, value, ...)
	rawset(bi.store, name, value)
	rawset(realenv, name, value)
	for index = 1, select("#", ...) do
		local alias = select(index, ...)
		rawset(bi.store, alias, value)
		rawset(realenv, alias, value)
	end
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
	local running = coroutine.running()
	local done = false
	local yielded = false
	local status = 0
	local body = ""
	local timedout = false
	local timer = nil

	local function wakeup()
		if yielded then
			task.spawn(running)
		end
	end

	local dispatched, problem = pcall(function()
		httpservice:RequestInternal({
			Url = bi.bridgeurl .. path,
			Method = "POST",
			Body = payload or "",
			Headers = { ["Content-Type"] = "text/plain", ["X-BI-Session"] = bi.bridgetoken },
		}):Start(function(success, response)
			if success and response ~= nil then
				status = response.StatusCode
				body = response.Body
			end
			if not done then
				done = true
				if timer ~= nil then
					pcall(task.cancel, timer)
				end
				wakeup()
			end
		end)
	end)
	if not dispatched then
		return nil, tostring(problem)
	end
	if not done then
		local waitfor = timeout or 8
		timer = task.delay(waitfor, function()
			if not done then
				done = true
				timedout = true
				wakeup()
			end
		end)
		yielded = true
		while not done do
			coroutine.yield()
		end
	end
	if timedout then
		return nil, "the bridge did not answer in time"
	end
	if status == 0 then
		return nil, "the bridge is unreachable"
	end
	return body, status
end

function bi.bridge(operation, data, timeout)
	local payload = "{}"
	if type(data) == "table" then
		payload = httpservice:JSONEncode(data)
	elseif data ~= nil then
		payload = tostring(data)
	end
	local body, code = bi.httpPost("/fs/" .. operation, payload, timeout)
	if body == nil then
		return nil, code or "the bridge did not answer in time"
	end
	if code == 403 then
		return nil, body ~= "" and body or "the operation was denied"
	end
	if code ~= 200 then
		return nil, body ~= "" and body or ("the bridge returned " .. tostring(code))
	end
	return body
end

function bi.bridgePost(operation, data, timeout)
	local body, problem = bi.bridge(operation, data, timeout)
	if body == nil then
		error(problem, 3)
	end
	return body
end

function bi.urlEncode(value)
	return httpservice:UrlEncode(tostring(value))
end

function bi.jsonDecode(text)
	return httpservice:JSONDecode(text)
end

function bi.jsonEncode(value)
	return httpservice:JSONEncode(value)
end
