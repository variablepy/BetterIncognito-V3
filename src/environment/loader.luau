local env = {
	name = "BetterIncognito V3",
	version = "3.0",
	store = {},
	bridgeUrl = "http://127.0.0.1:BRIDGEPORT",
	bridgeToken = "BRIDGETOKEN",
	rawgame = game,
	rawrequire = require,
}

do
local typefn = type
local rawgetfn = rawget
local rawsetfn = rawset
local setmetatablefn = setmetatable
local pcallfn = pcall
local selectfn = select
local tostringfn = tostring
local pairsfn = pairs
local errorfn = error
local getfenvfn = getfenv
local taskfn = task
local coroutinefn = coroutine
local tonumberfn = tonumber
local mathfn = math
local rawgame = env.rawgame
local newinstance = Instance.new
env.rawnewinstance = newinstance

local servicecache = {}

local function findservice(name)
	if typefn(name) ~= "string" or name == "" then
		errorfn("invalid service name", 2)
	end
	local found = servicecache[name]
	if found ~= nil then
		return found
	end
	local ok, service = pcallfn(function()
		return rawgame:FindService(name)
	end)
	if not ok or service == nil then
		return nil
	end
	servicecache[name] = service
	return service
end

local function clearservices()
	for key in pairsfn(servicecache) do
		servicecache[key] = nil
	end
end

env.rs = setmetatablefn({}, {
	__index = function(_, name)
		if name == "find" then
			return findservice
		end
		if name == "clear" then
			return clearservices
		end
		if typefn(name) ~= "string" or name == "" then
			errorfn("invalid service name", 2)
		end
		local service = servicecache[name]
		if service ~= nil then
			return service
		end
		service = rawgame:GetService(name)
		servicecache[name] = service
		return service
	end,
	__newindex = function()
		errorfn("raw services are read-only", 2)
	end,
	__metatable = "RawServices",
})

env.clearServices = clearservices
local httpservice = env.rs.HttpService
local hostcache = nil

function env.hostfolder()
	if hostcache ~= nil and hostcache.Parent ~= nil then
		return hostcache
	end
	local ok, service = pcallfn(function()
		return env.rs.CoreGui
	end)
	if not ok or service == nil then
		return nil
	end
	local okfind, found = pcallfn(function()
		return service:FindFirstChild("bihost")
	end)
	if not okfind then
		found = nil
	end
	if found == nil then
		local okmake, made = pcallfn(function()
			local folder = newinstance("Folder")
			folder.Name = "bihost"
			folder.Parent = service
			return folder
		end)
		if not okmake or made == nil then
			return nil
		end
		found = made
	end
	hostcache = found
	return found
end

env.rootchunk = debug.info(1, "f")
env.realenv = getfenvfn(0)
env.gametable = rawgetfn(env.realenv, "_G") or {}
env.sharedtable = rawgetfn(env.realenv, "shared") or {}

env.exported = setmetatablefn({}, {
	__index = function(_, key)
		if key == "_G" then
			return env.gametable
		end
		if key == "shared" then
			return env.sharedtable
		end
		local value = rawgetfn(env.store, key)
		if value ~= nil then
			return value
		end
		return rawgetfn(env.realenv, key)
	end,
	__newindex = function(_, key, value)
		if key == "_G" or key == "shared" then
			if typefn(value) ~= "table" then
				errorfn("invalid " .. key .. " value (table expected)", 2)
			end
			if key == "_G" then
				env.gametable = value
			else
				env.sharedtable = value
			end
			rawsetfn(env.realenv, key, value)
			return
		end
		rawsetfn(env.store, key, value)
		rawsetfn(env.realenv, key, value)
	end,
})

function env.register(name, value, ...)
	if typefn(name) ~= "string" or name == "" then
		errorfn("invalid function name", 2)
	end
	local count = selectfn("#", ...)
	for index = 1, count do
		local alias = selectfn(index, ...)
		if typefn(alias) ~= "string" or alias == "" then
			errorfn("invalid alias name", 2)
		end
	end
	rawsetfn(env.store, name, value)
	rawsetfn(env.realenv, name, value)
	if count == 0 then
		return
	end
	local seen = { [name] = true }
	for index = 1, count do
		local alias = selectfn(index, ...)
		if not seen[alias] then
			seen[alias] = true
			rawsetfn(env.store, alias, value)
			rawsetfn(env.realenv, alias, value)
		end
	end
end

function env.getfunc(name)
	return rawgetfn(env.store, name)
end

function env.finish()
	local gameg = setmetatablefn({}, {
		__index = function(_, key)
			return env.reachable(key)
		end,
		__newindex = function(_, key, value)
			rawsetfn(env.realenv, key, value)
		end,
	})

	local owng = {}
	for key, value in pairsfn(env.gametable) do
		rawsetfn(owng, key, value)
	end

	env.gametable = owng
	rawsetfn(env.gameenv, "_G", gameg)
	rawsetfn(env.realenv, "_G", owng)

	for name, value in pairsfn(env.store) do
		rawsetfn(env.realenv, name, value)
	end
end

function env.httpPost(path, payload, timeout)
	local running = coroutinefn.running()
	local done = false
	local yielded = false
	local status = 0
	local body = ""
	local failure = ""
	local timedout = false
	local timer = nil

	local function wakeup()
		if yielded then
			taskfn.spawn(running)
		end
	end

	local dispatched, problem = pcallfn(function()
		httpservice:RequestInternal({
			Url = env.bridgeUrl .. path,
			Method = "POST",
			Body = payload or "",
			Headers = { ["Content-Type"] = "text/plain", ["X-BI-Session"] = env.bridgeToken },
		}):Start(function(success, response)
			if done then
				return
			end
			if success and response ~= nil then
				status = response.StatusCode
				body = response.Body or ""
			elseif not success then
				failure = tostringfn(response or "the bridge request failed")
			else
				failure = "the bridge returned no response"
			end
			done = true
			if timer ~= nil then
				pcallfn(taskfn.cancel, timer)
				timer = nil
			end
			wakeup()
		end)
	end)
	if not dispatched then
		return nil, tostringfn(problem)
	end
	if not done then
		local waitfor = tonumberfn(timeout) or 30
		if waitfor ~= waitfor or waitfor < 0 or waitfor == mathfn.huge then
			waitfor = 30
		end
		timer = taskfn.delay(waitfor, function()
			if not done then
				done = true
				timedout = true
				timer = nil
				wakeup()
			end
		end)
		yielded = true
		while not done do
			coroutinefn.yield()
		end
	end
	if timedout then
		return nil, "the bridge did not answer in time"
	end
	if status == 0 then
		return nil, failure ~= "" and failure or "the bridge is unreachable"
	end
	return body, status
end

function env.bridgePost(operation, data, timeout, mode)
	local ok, payload = pcallfn(function()
		if typefn(data) == "table" then
			return httpservice:JSONEncode(data)
		elseif data ~= nil then
			return tostringfn(data)
		end
		return "{}"
	end)
	if not ok then
		local problem = "the bridge could not encode the request: " .. tostringfn(payload)
		if mode == "soft" or mode == true then
			return nil, problem
		end
		errorfn(problem, 2)
	end
	local body, code = env.httpPost("/fs/" .. tostringfn(operation), payload, timeout)
	local problem = nil
	if body == nil then
		problem = code or "the bridge did not answer in time"
	elseif code == 403 then
		problem = body ~= "" and body or "the operation was denied"
	elseif code ~= 200 then
		problem = body ~= "" and body or ("the bridge returned " .. tostringfn(code))
	else
		return body
	end
	if mode == "soft" or mode == true then
		return nil, problem
	end
	errorfn(problem, 2)
end

function env.urlEncode(value)
	return httpservice:UrlEncode(tostringfn(value))
end

function env.jsonDecode(text)
	return httpservice:JSONDecode(text)
end

function env.jsonEncode(value)
	return httpservice:JSONEncode(value)
end
end
