do
local typefn = type
local errorfn = error
local pcallfn = pcall
local tostringfn = tostring
local taskfn = task
local canyield = coroutine.isyieldable

local function post(operation, payload, timeout)
	local ok, body, problem = pcallfn(env.bridgePost, operation, payload, timeout, "soft")
	if not ok then
		return nil, tostringfn(body)
	end
	if body == nil then
		return nil, tostringfn(problem)
	end
	return body
end

local function simple(operation, method)
	return function()
		local body, problem = post(operation)
		if body == nil then
			errorfn(method .. ": " .. tostringfn(problem), 2)
		end
	end
end

local function writer(operation, method, field)
	return function(value)
		if typefn(value) ~= "string" then
			errorfn(method .. ": expected string", 2)
		end
		local body, problem = post(operation, { [field] = value })
		if body == nil then
			errorfn(method .. ": " .. tostringfn(problem), 2)
		end
	end
end

local function hidden()
	local body, problem = post("rconsolehidden")
	if body == nil then
		errorfn("rconsolehidden: " .. tostringfn(problem), 2)
	end
	if body == "true" then
		return true
	elseif body == "false" then
		return false
	end
	errorfn("rconsolehidden: invalid bridge response", 2)
end

local function input()
	if typefn(canyield) == "function" and not canyield() then
		errorfn("rconsoleinput: cannot yield from this thread", 2)
	end
	local id, startProblem = post("rconsoleinput", { operation = "start" })
	if id == nil then
		errorfn("rconsoleinput: " .. tostringfn(startProblem), 2)
	end
	if typefn(id) ~= "string" or id == "" then
		errorfn("rconsoleinput: invalid bridge response", 2)
	end
	local ok, result = pcallfn(function()
		while true do
			local body, problem = post("rconsoleinput", { operation = "poll", id = id })
			if body == nil then
				errorfn(problem, 0)
			end
			local decodedOk, decoded = pcallfn(env.jsonDecode, body)
			if not decodedOk or typefn(decoded) ~= "table" then
				errorfn("invalid bridge response", 0)
			end
			if decoded.error ~= nil then
				errorfn(tostringfn(decoded.error), 0)
			end
			if decoded.ready == true then
				if typefn(decoded.text) ~= "string" then
					errorfn("invalid bridge response", 0)
				end
				return decoded.text
			end
			if decoded.ready ~= false and decoded.ready ~= nil then
				errorfn("invalid bridge response", 0)
			end
			taskfn.wait(0.05)
		end
	end)
	if not ok then
		pcallfn(post, "rconsoleinput", { operation = "cancel", id = id }, 10)
		errorfn("rconsoleinput: " .. tostringfn(result), 2)
	end
	return result
end

env.register("rconsolecreate", simple("rconsolecreate", "rconsolecreate"), "consolecreate")
env.register("rconsoledestroy", simple("rconsoledestroy", "rconsoledestroy"), "consoledestroy")
env.register("rconsoleshow", simple("rconsoleshow", "rconsoleshow"), "consoleshow")
env.register("rconsolehide", simple("rconsolehide", "rconsolehide"), "consolehide")
env.register("rconsolehidden", hidden, "consolehidden")
env.register("rconsoleprint", writer("rconsoleprint", "rconsoleprint", "text"), "consoleprint")
env.register("rconsoleinfo", writer("rconsoleinfo", "rconsoleinfo", "text"), "consoleinfo")
env.register("rconsolewarn", writer("rconsolewarn", "rconsolewarn", "text"), "consolewarn")
env.register("rconsoleerr", writer("rconsoleerr", "rconsoleerr", "text"), "consoleerr", "rconsoleerror", "consoleerror")
env.register("rconsolesettitle", writer("rconsolesettitle", "rconsolesettitle", "title"), "rconsolename", "consolesettitle")
env.register("rconsoleclear", simple("rconsoleclear", "rconsoleclear"), "consoleclear")
env.register("rconsoleinput", input, "consoleinput")
end
