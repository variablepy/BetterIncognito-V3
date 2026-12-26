-- Mediates engine references crossing protected API boundaries.
-- This is not a replacement for native capability enforcement.
do
	local nativeType = type
	local nativeTypeof = typeof
	local nativeTostring = tostring
	local outgoing = setmetatable({}, { __mode = "kv" })
	local incoming = setmetatable({}, { __mode = "k" })
	local callbacks = setmetatable({}, { __mode = "kv" })
	local proxyMetas = setmetatable({}, { __mode = "k" })
	-- Value-only datatypes do not carry engine object references.
	local valueTypes = {
		Axes = true, BrickColor = true, CFrame = true, Color3 = true,
		ColorSequence = true, ColorSequenceKeypoint = true, DateTime = true,
		Enum = true, EnumItem = true, Enums = true, Faces = true, Font = true,
		NumberRange = true, NumberSequence = true, NumberSequenceKeypoint = true,
		PhysicalProperties = true, Random = true, Ray = true, Rect = true,
		Region3 = true, Region3int16 = true, TweenInfo = true,
		UDim = true, UDim2 = true, Vector2 = true, Vector2int16 = true,
		Vector3 = true, Vector3int16 = true,
	}
	local protect, unwrap

	local function isDataModel(value)
		if value == nil then
			return false
		end
		local real = incoming[value] or value
		return real == bi.rawgame
			or (nativeTypeof(real) == "Instance" and real.ClassName == "DataModel")
	end

	local function convertPack(convert, ...)
		local count = select("#", ...)
		if count == 0 then
			return
		elseif count == 1 then
			return convert(...)
		end
		local values = table.pack(...)
		local seen = nil
		for index = 1, values.n do
			-- A shared graph map is only needed when tables cross this boundary.
			if seen == nil and nativeType(values[index]) == "table" then
				seen = {}
			end
			values[index] = convert(values[index], seen)
		end
		return table.unpack(values, 1, values.n)
	end

	local function copyTable(value, convert, seen)
		seen = seen or {}
		if seen[value] ~= nil then
			return seen[value]
		end
		local result = {}
		seen[value] = result
		for key, item in pairs(value) do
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

	local function wrapNative(real, kind)
		local proxy = newproxy(true)
		local meta = getmetatable(proxy)
		proxyMetas[proxy] = meta
		local methods = {}
		outgoing[real] = proxy
		incoming[proxy] = real
		meta.__index = function(_, key)
			if bi.methodblocked(key) then
				error("This method is disabled for security reasons", 2)
			end
			-- Do not cache property values: Parent and other references can change.
			local value = real[key]
			if nativeType(value) ~= "function" then
				return protect(value)
			end
			local cached = methods[key]
			if cached ~= nil and cached.source == value then
				return cached.call
			end
			local call = function(receiver, ...)
				if incoming[receiver] ~= real then
					error("Invalid receiver for protected method", 2)
				end
				if kind == "Instance" and key == "IsStudio" and real.ClassName == "RunService" then
					return true
				end
				return convertPack(protect, value(real, convertPack(unwrap, ...)))
			end
			methods[key] = { source = value, call = call }
			return call
		end
		meta.__newindex = function(_, key, value)
			if bi.methodblocked(key) then
				error("This method is disabled for security reasons", 2)
			end
			real[key] = unwrap(value)
		end
		meta.__tostring = function()
			return nativeTostring(real)
		end
		meta.__metatable = "Protected " .. kind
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
		-- Only explicit environment installation may expose the root game proxy.
		-- Reject indirect DataModel results before consulting either proxy cache.
		if native == bi.rawgame or (kind == "Instance" and native.ClassName == "DataModel") then
			error("This method is disabled for security reasons", 2)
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
			-- Results/parameter objects can also contain Instance-valued fields.
			return wrapNative(value, kind)
		end
		if valueType == "table" then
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

	function bi.registerproxy(real, proxy)
		outgoing[real] = proxy
		incoming[proxy] = real
	end

	-- Configure the canonical object in place, including handles created before
	-- environment installation. Never replace it with a second root proxy.
	function bi.objectproxy(real)
		local proxy = outgoing[real] or wrapNative(real, nativeTypeof(real))
		local meta = proxyMetas[proxy]
		assert(meta ~= nil, "Protected object metadata unavailable")
		return proxy, meta
	end

	function bi.isdatamodel(value)
		return isDataModel(value)
	end

	function bi.protect(value)
		return protect(value)
	end

	function bi.unwrap(value)
		return unwrap(value)
	end

	function bi.callprotected(callback, ...)
		return convertPack(protect, callback(convertPack(unwrap, ...)))
	end

	function bi.serviceproxy(_, real)
		return protect(real)
	end

	-- Report the represented engine type only for our privately tracked handles.
	-- Do not trust public metatables, __type fields, or proxy marker strings.
	bi.addfunc("typeof", function(value)
		local real = incoming[value]
		return nativeTypeof(real ~= nil and real or value)
	end)
end
