do
local nativeType = type
local nativeTypeof = typeof
local nativeTostring = tostring
local nativeError = error
local nativeAssert = assert
local nativePairs = pairs
local nativeSelect = select
local nativePack = table.pack
local nativeUnpack = table.unpack
local nativeNewproxy = newproxy
local nativeGetmetatable = getmetatable
local nativeSetmetatable = setmetatable
local outgoing = nativeSetmetatable({}, { __mode = "kv" })
local incoming = nativeSetmetatable({}, { __mode = "k" })
local callbacks = nativeSetmetatable({}, { __mode = "kv" })
local proxyMetas = nativeSetmetatable({}, { __mode = "k" })
local methodCaches = nativeSetmetatable({}, { __mode = "k" })
local worklimits = { seconds = 0.006, checkEvery = 64, idleReset = 0.05 }
local clock = os.clock
local canYield = coroutine.isyieldable
local waitForFrame = task and task.wait
local canWait = nativeType(waitForFrame) == "function" and nativeType(canYield) == "function"
local workKey = {}
local workState = { generation = 0, deadline = clock() + worklimits.seconds, lastCheck = clock() }

function env.workbudget(checkEvery)
	local interval = checkEvery or worklimits.checkEvery
	local remaining = interval
	return function()
		remaining -= 1
		if remaining > 0 then
			return
		end
		remaining = interval
		local now = clock()
		if now - workState.lastCheck >= worklimits.idleReset then
			workState.generation += 1
			workState.deadline = now + worklimits.seconds
		end
		workState.lastCheck = now
		if now < workState.deadline then
			return
		end
		if canWait and canYield() then
			local generation = workState.generation
			waitForFrame()
			now = clock()
			if generation == workState.generation then
				workState.generation += 1
				workState.deadline = now + worklimits.seconds
			end
			workState.lastCheck = now
		end
	end
end
local valueTypes = {
	Axes = true, BrickColor = true, CFrame = true, Color3 = true,
	ColorSequence = true, ColorSequenceKeypoint = true, Content = true, DateTime = true,
	Enum = true, EnumItem = true, Enums = true, Faces = true, FloatCurveKey = true, Font = true,
	NumberRange = true, NumberSequence = true, NumberSequenceKeypoint = true,
	PathWaypoint = true, PhysicalProperties = true, Random = true, Ray = true, Rect = true,
	Region3 = true, Region3int16 = true, RotationCurveKey = true, TweenInfo = true,
	UDim = true, UDim2 = true, Vector2 = true, Vector2int16 = true,
	Vector3 = true, Vector3int16 = true,
}
local protect, unwrap

local function isDataModel(value)
	if value == nil then
		return false
	end
	local real = incoming[value] or value
	return real == env.rawgame
		or (nativeTypeof(real) == "Instance" and real.ClassName == "DataModel")
end

local function convertPack(convert, ...)
	local count = nativeSelect("#", ...)
	if count == 0 then
		return
	elseif count == 1 then
		return convert(...)
	end
	local values = nativePack(...)
	local seen = nil
	local checkpoint = env.workbudget()
	for index = 1, values.n do
		checkpoint()
		if seen == nil and nativeType(values[index]) == "table" then
			seen = {}
		end
		values[index] = convert(values[index], seen)
	end
	return nativeUnpack(values, 1, values.n)
end

local function copyTable(value, convert, seen)
	seen = seen or {}
	if seen[value] ~= nil then
		return seen[value]
	end
	local result = {}
	seen[value] = result
	local checkpoint = seen[workKey]
	if checkpoint == nil then
		checkpoint = env.workbudget()
		seen[workKey] = checkpoint
	end
	for key, item in nativePairs(value) do
		checkpoint()
		result[convert(key, seen)] = convert(item, seen)
	end
	return result
end

unwrap = function(value, seen)
	local valueType = nativeType(value)
	if valueType ~= "userdata" and valueType ~= "table" and valueType ~= "function" then
		return value
	end
	local real = incoming[value]
	if real ~= nil then
		return real
	end
	if valueType == "function" then
		local cached = callbacks[value]
		if cached ~= nil then
			return cached
		end
		local callback = function(...)
			return convertPack(unwrap, value(convertPack(protect, ...)))
		end
		callbacks[value] = callback
		return callback
	end
	if valueType == "table" and nativeTypeof(value) == "table" then
		return copyTable(value, unwrap, seen)
	end
	return value
end

local function objectIndex(proxy, key)
	if env.methodblocked(key) then
		nativeError("This method is disabled for security reasons", 2)
	end
	local real = incoming[proxy]
	local value = real[key]
	if nativeType(value) ~= "function" then
		return protect(value)
	end
	local methods = methodCaches[proxy]
	if methods == nil then
		methods = {}
		methodCaches[proxy] = methods
	end
	local cached = methods[key]
	if cached ~= nil and cached.source == value then
		return cached.call
	end
	local call = function(receiver, ...)
		if incoming[receiver] ~= real then
			nativeError("Invalid receiver for protected method", 2)
		end
		if key == "IsStudio" and nativeTypeof(real) == "Instance" and real.ClassName == "RunService" then
			return true
		end
		return convertPack(protect, value(real, convertPack(unwrap, ...)))
	end
	methods[key] = { source = value, call = call }
	return call
end

local function objectNewIndex(proxy, key, value)
	if env.methodblocked(key) then
		nativeError("This method is disabled for security reasons", 2)
	end
	incoming[proxy][key] = unwrap(value)
end

local function objectTostring(proxy)
	return nativeTostring(incoming[proxy])
end

local function wrapNative(real, kind)
	local proxy = nativeNewproxy(true)
	local meta = nativeGetmetatable(proxy)
	if real == env.rawgame then
		proxyMetas[proxy] = meta
	end
	outgoing[real] = proxy
	incoming[proxy] = real
	meta.__index = objectIndex
	meta.__newindex = objectNewIndex
	meta.__tostring = objectTostring
	meta.__metatable = kind == "Instance" and "Protected Instance" or ("Protected " .. kind)
	return proxy
end

protect = function(value, seen)
	local valueType = nativeType(value)
	if valueType ~= "userdata" and valueType ~= "table" and valueType ~= "function" then
		return value
	end
	local real = incoming[value]
	local native = real or value
	local kind = nativeTypeof(native)
	if native == env.rawgame or (kind == "Instance" and native.ClassName == "DataModel") then
		nativeError("This method is disabled for security reasons", 2)
	end
	if real ~= nil then
		return value
	end
	local cached = outgoing[value]
	if cached ~= nil then
		return cached
	end
	if kind == "Instance" or kind == "RBXScriptSignal" or kind == "RBXScriptConnection" then
		return wrapNative(value, kind)
	end
	if valueType == "userdata" and not valueTypes[kind] then
		return wrapNative(value, kind)
	end
	if valueType == "table" and kind == "table" then
		return copyTable(value, protect, seen)
	end
	if valueType == "function" then
		local call = function(...)
			return convertPack(protect, value(convertPack(unwrap, ...)))
		end
		outgoing[value] = call
		incoming[call] = value
		return call
	end
	return value
end

function env.registerproxy(real, proxy)
	if real == nil or proxy == nil then
		nativeError("registerproxy: real and proxy are required", 2)
	end
	outgoing[real] = proxy
	incoming[proxy] = real
end

function env.objectproxy(real)
	nativeAssert(real == env.rawgame, "Only the DataModel proxy can be configured")
	local proxy = outgoing[real] or wrapNative(real, nativeTypeof(real))
	local meta = proxyMetas[proxy]
	nativeAssert(meta ~= nil, "Protected object metadata unavailable")
	return proxy, meta
end

function env.isdatamodel(value)
	return isDataModel(value)
end

function env.protect(value)
	return protect(value)
end

function env.enumeratedinstance(real)
	if real == nil or nativeTypeof(real) ~= "Instance" then
		return nil
	end
	if real == env.rawgame or real.ClassName == "DataModel" then
		return nil
	end
	return outgoing[real] or wrapNative(real, "Instance")
end

function env.unwrap(value)
	return unwrap(value)
end

function env.realvalue(value)
	local real = incoming[value]
	if real ~= nil then
		return real
	end
	return value
end

function env.callprotected(callback, ...)
	return convertPack(protect, callback(convertPack(unwrap, ...)))
end

function env.serviceproxy(_, real)
	return protect(real)
end

env.register("typeof", function(value)
	local real = incoming[value]
	return nativeTypeof(real ~= nil and real or value)
end)
end
