do
local stringsub = string.sub
local stringgsub = string.gsub
local stringfind = string.find
local tostringfn = tostring
local tonumberfn = tonumber
local mathfloor = math.floor
local mathhuge = math.huge
local tablecreate = table.create
local tableconcat = table.concat
local unpackfn = table.unpack or unpack
local assertfn = assert
local pairsfn = pairs
local typefn = type
local pcallfn = pcall
local errorfn = error
local setmetatablefn = setmetatable
local getmetatablefn = getmetatable
local rawgetfn = rawget
local rawsetfn = rawset
local newproxyfn = newproxy
local runningfn = coroutine.running
local debugbase = rawgetfn(env.realenv, "debug") or debug
local nativeinfo = env.nativeinfo

local chunkid = env.chunkid

local proto_data = setmetatablefn({}, { __mode = "k" })
local meta_cache = setmetatablefn({}, { __mode = "k" })

local function proxy_index(self, key)
	local meta = proto_data[self]
	if meta == nil then
		return nil
	end
	if key == "CodeHash" then
		return meta.codehash
	end
	return nil
end

local function proxy_newindex(self, key, value)
	errorfn("ProtoProxy is read-only", 2)
end

local function proxy_call(self, ...)
	return
end

local function proxy_tostring(self)
	return "ProtoProxy"
end

local function make_proxy(meta, owner)
	local proxy = newproxyfn(true)
	local metatable = getmetatablefn(proxy)
	metatable.__index = proxy_index
	metatable.__newindex = proxy_newindex
	metatable.__call = proxy_call
	metatable.__type = "ProtoProxy"
	metatable.__metatable = "ProtoProxy"
	metatable.__tostring = proxy_tostring
	proto_data[proxy] = {
		addr = meta.addr,
		name = meta.name,
		source = meta.source,
		linedefined = meta.linedefined,
		numparams = meta.numparams,
		is_vararg = meta.is_vararg,
		nups = meta.nups,
		codehash = meta.codehash,
		childcount = meta.childcount,
		owner = owner,
	}
	return proxy
end

local function meta_for(target)
	if typefn(target) == "userdata" then
		return proto_data[target]
	end
	return nil
end

local function debugtoken()
	local token = env.rs.HttpService:GenerateGUID(false)
	local compact = stringgsub(token, "%-", "")
	return token, compact
end

local function debugchannel(compact, index, capacity)
	local marker = tonumberfn(stringsub(compact, (index - 1) * 8 + 1, index * 8), 16)
	local channel = tablecreate(capacity)
	channel[1] = marker
	return channel
end

local function debugfetch(operation, payload, timeout)
	local body, problem = env.bridgePost(operation, payload, timeout or 60, true)
	if body == nil then
		errorfn(problem, 0)
	end
	return body
end

local function debug_is_c(fn)
	local ok, firstline = pcallfn(nativeinfo, fn, "l")
	return ok and firstline == -1
end

local function read_meta_channel(buffer, offset)
	return {
		addr = buffer[offset],
		name = buffer[offset + 1],
		source = buffer[offset + 2],
		linedefined = buffer[offset + 3],
		numparams = buffer[offset + 4],
		is_vararg = buffer[offset + 5] == 1,
		nups = buffer[offset + 6],
		codehash = buffer[offset + 7],
		childcount = buffer[offset + 8],
	}
end

local function debug_meta(target)
	if typefn(target) == "userdata" then
		return proto_data[target]
	end
	if typefn(target) ~= "function" or debug_is_c(target) then
		return nil
	end
	local cached = meta_cache[target]
	if cached ~= nil then
		return cached
	end
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local buffer = debugchannel(compact, 2, 10)
	first[2] = target
	local ok, body = pcallfn(debugfetch, "debug_proto", {
		token = token,
		capacities = { 2, 10 },
		mode = "proto_meta",
	}, 60)
	first[2] = nil
	if not ok or body ~= "1" then
		buffer[1] = nil
		return nil
	end
	local meta = read_meta_channel(buffer, 2)
	buffer[1] = nil
	if typefn(meta.addr) ~= "number" then
		return nil
	end
	meta_cache[target] = meta
	return meta
end

local function debug_fetch_function_meta(target, context)
	local meta = debug_meta(target)
	if meta == nil then
		errorfn("debug." .. context .. ": the prototype could not be read", 2)
	end
	return meta
end

local rootproto = nil
do
	local rootchunk = env.rootchunk
	if typefn(rootchunk) == "function" then
		local okmeta, meta = pcallfn(debug_meta, rootchunk)
		if okmeta and meta ~= nil and typefn(meta.addr) == "number" then
			rootproto = meta.addr
			env.debugroot = rootproto
		end
	end
end

local function guard_request(request)
	if rootproto == nil then
		errorfn("debug: internal reflection is unavailable", 0)
	end
	request.root = rootproto
	return request
end

local nups_cache = setmetatablefn({}, { __mode = "k" })

local function debug_nups(fn)
	local cached = nups_cache[fn]
	if cached ~= nil then
		return cached
	end
	local token, compact = debugtoken()
	local channel = debugchannel(compact, 1, 2)
	channel[2] = fn
	local ok, result = pcallfn(debugfetch, "debug_nups", guard_request({
		token = token,
		capacities = { 2 },
	}), 60)
	channel[2] = nil
	if not ok then
		errorfn(result, 0)
	end
	local count = tonumberfn(result) or 0
	nups_cache[fn] = count
	return count
end

local chunkresolve = env.chunkresolve
local chunkrecord = env.chunkrecord

local function record_for(fn)
	if chunkrecord ~= nil and typefn(fn) == "function" then
		return chunkrecord(fn)
	end
	return nil
end

local function actual_function(fn)
	local record = record_for(fn)
	if record ~= nil then
		return record.chunk, record
	end
	return fn, nil
end

local function infooptions(options, position)
	if typefn(options) ~= "string" then
		if typefn(options) == "number" then
			options = tostringfn(options)
		else
			errorfn("invalid argument #" .. tostringfn(position) .. " to 'debug.info' (string expected)", 2)
		end
	end
	local seen = {}
	for index = 1, #options do
		local option = stringsub(options, index, index)
		if not stringfind("slnaf", option, 1, true) then
			errorfn("invalid option", 2)
		end
		if seen[option] then
			errorfn("duplicate option", 2)
		end
		seen[option] = true
	end
	return options
end

local function packinfo(options, short, line, name, nparams, isvararg, fn)
	local values = {}
	local count = 0
	for index = 1, #options do
		local option = stringsub(options, index, index)
		if option == "s" then
			count += 1
			values[count] = short or "[C]"
		elseif option == "l" then
			count += 1
			values[count] = line or 0
		elseif option == "n" then
			count += 1
			values[count] = name or ""
		elseif option == "a" then
			count += 1
			values[count] = nparams or 0
			count += 1
			values[count] = isvararg and true or false
		elseif option == "f" then
			count += 1
			values[count] = fn
		end
	end
	return unpackfn(values, 1, count)
end

local function debug_info(first, second, third)
	local meta = meta_for(first)
	if meta ~= nil then
		local options = infooptions(second, 2)
		local source = meta.source or "?"
		return packinfo(
			options,
			chunkid(source),
			meta.linedefined or 0,
			meta.name or "",
			meta.numparams or 0,
			meta.is_vararg,
			first
		)
	end
	if typefn(first) == "function" then
		local options = infooptions(second, 2)
		local actual, record = actual_function(first)
		local short, line, name, nparams, isvararg = nativeinfo(actual, "slnaf")
		if record ~= nil then
			short = record.source
		end
		return packinfo(options, short, line, name, nparams, isvararg, first)
	end
	local has_thread = typefn(first) == "thread"
	local target_thread = has_thread and first or nil
	local level_value = has_thread and second or first
	local options = has_thread and third or second
	local position = has_thread and 2 or 1
	local numeric = tonumberfn(level_value)
	if numeric == nil then
		errorfn("function, ProtoProxy or level expected", 2)
	end
	local level = numeric >= 0 and mathfloor(numeric) or -mathfloor(-numeric)
	if level < 0 then
		errorfn("invalid argument #" .. tostringfn(position) .. " to 'debug.info' (level can't be negative)", 2)
	end
	options = infooptions(options, position + 1)
	local running = runningfn()
	local same = target_thread == nil or target_thread == running
	if same then
		if level == 0 then
			return packinfo(options, "[C]", -1, "info", 0, true, debug_info)
		end
		local resolved = chunkresolve ~= nil and chunkresolve(level, 3, nil) or nil
		if resolved == nil then
			return
		end
		local short, line, name, nparams, isvararg = nativeinfo(resolved.native, "slnaf")
		if resolved.record ~= nil then
			short = resolved.record.source
		end
		return packinfo(options, short, line, name, nparams, isvararg, resolved.fn)
	end
	local resolved = chunkresolve ~= nil and chunkresolve(level, 0, target_thread) or nil
	if resolved == nil then
		return
	end
	local short, line, name, nparams, isvararg = nativeinfo(target_thread, resolved.native, "slnaf")
	if resolved.record ~= nil then
		short = resolved.record.source
	end
	return packinfo(options, short, line, name, nparams, isvararg, resolved.fn)
end

local function upvalue_target(fn, context)
	if typefn(fn) == "function" then
		local actual = actual_function(fn)
		return actual
	end
	if typefn(fn) == "userdata" and proto_data[fn] ~= nil then
		return fn
	end
	if typefn(fn) == "number" then
		local level = mathfloor(fn)
		if level >= 1 then
			local target = nativeinfo(level + 2, "f")
			if typefn(target) == "function" then
				return actual_function(target)
			end
		end
		errorfn("debug." .. context .. ": bad argument #1 (invalid stack level)", 3)
	end
	errorfn("debug." .. context .. ": bad argument #1 (function or level expected, got " .. typefn(fn) .. ")", 3)
end

local function debug_getinfo(target, options)
	if options == nil then
		options = "slnuaf"
	elseif typefn(options) ~= "string" then
		if typefn(options) == "number" then
			options = tostringfn(options)
		else
			errorfn("invalid argument #2 to 'debug.getinfo' (string expected)", 2)
		end
	end
	for index = 1, #options do
		local option = stringsub(options, index, index)
		if not stringfind("sSlnuaf", option, 1, true) then
			errorfn("debug.getinfo: invalid debug information option", 2)
		end
	end
	local want = {}
	for index = 1, #options do
		want[stringsub(options, index, index)] = true
	end
	local result = {}
	local function want_source()
		return want.s or want.S
	end
	local function set_source(source, short, what, linedefined)
		if want_source() then
			result.source = source or ""
			result.short_src = short or chunkid(source or "?")
			result.what = what or "Lua"
			result.linedefined = linedefined or 0
		end
	end
	local function set_line(line)
		if want.l then
			result.currentline = line or 0
		end
	end
	local function set_name(name)
		if want.n then
			result.name = name or ""
			result.namewhat = ""
		end
	end
	local function set_nups(nups)
		if want.u then
			result.nups = nups or 0
		end
	end
	local function set_args(numparams, isvararg)
		if want.a or want.u then
			result.numparams = numparams or 0
			result.is_vararg = isvararg and 1 or 0
		end
	end
	local function set_func(fn)
		if want.f then
			result.func = fn
		end
	end
	local function lua_frame_meta(fn, record)
		local meta = debug_meta(fn)
		local source = nil
		local linedefined = nil
		local nups = nil
		local name = nil
		local numparams = nil
		local vararg = nil
		if meta ~= nil then
			source = meta.source
			linedefined = meta.linedefined
			nups = meta.nups
			name = meta.name
			numparams = meta.numparams
			vararg = meta.is_vararg
		end
		if record ~= nil then
			source = record.raw
		end
		if linedefined == nil then
			local clock = nativeinfo(fn, "l")
			if typefn(clock) == "number" then
				linedefined = clock
			end
		end
		if nups == nil then
			local ok, count = pcallfn(debug_nups, fn)
			if ok and count >= 0 then
				nups = count
			end
		end
		if nups == nil then
			nups = 0
		end
		if name == nil then
			name = nativeinfo(fn, "n")
		end
		if numparams == nil then
			local a, b = nativeinfo(fn, "a")
			numparams = a
			if vararg == nil then
				vararg = b
			end
		end
		return source, linedefined, nups, name, numparams, vararg
	end
	local proxy_meta = meta_for(target)
	if proxy_meta ~= nil then
		local source = proxy_meta.source or "?"
		set_source(source, chunkid(source), "Lua", proxy_meta.linedefined or 0)
		set_line(proxy_meta.linedefined or 0)
		set_name(proxy_meta.name)
		set_nups(proxy_meta.nups)
		set_args(proxy_meta.numparams, proxy_meta.is_vararg)
		set_func(target)
		return result
	end
	local target_type = typefn(target)
	if target_type == "function" then
		local actual, record = actual_function(target)
		if debug_is_c(actual) then
			local name = nativeinfo(actual, "n")
			local nups = 0
			local ok, count = pcallfn(debug_nups, actual)
			if ok and count >= 0 then
				nups = count
			end
			set_source("=[C]", "[C]", "C", -1)
			set_line(-1)
			set_name(name)
			set_nups(nups)
			set_args(0, true)
			set_func(target)
			return result
		end
		local short = nativeinfo(actual, "s")
		if record ~= nil then
			short = record.source
		end
		local source, linedefined, nups, name, numparams, vararg = lua_frame_meta(actual, record)
		source = source or short or "?"
		linedefined = linedefined or 0
		set_source(source, short or chunkid(source), "Lua", linedefined)
		set_line(linedefined)
		set_name(name)
		set_nups(nups)
		set_args(numparams, vararg)
		set_func(target)
		return result
	end
	if target_type == "number" then
		local level = target
		if level ~= mathfloor(level) or level < 0 then
			errorfn("debug.getinfo: invalid function or stack level", 2)
		end
		if level == 0 then
			set_source("=[C]", "[C]", "C", -1)
			set_line(-1)
			set_name("getinfo")
			set_nups(0)
			set_args(0, true)
			set_func(debug_getinfo)
			return result
		end
		local resolved = chunkresolve ~= nil and chunkresolve(level, 3, nil) or nil
		if resolved == nil then
			errorfn("debug.getinfo: invalid function or stack level", 2)
		end
		local fn = resolved.fn
		local nativefn = resolved.nativefn
		local short, line, name, nparams, isvararg = nativeinfo(resolved.native, "slnaf")
		if resolved.record ~= nil then
			short = resolved.record.source
		end
		if line == -1 then
			local nups = 0
			local ok, count = pcallfn(debug_nups, nativefn)
			if ok and count >= 0 then
				nups = count
			end
			set_source("=[C]", "[C]", "C", -1)
			set_line(-1)
			set_name(name)
			set_nups(nups)
			set_args(0, true)
			set_func(fn)
			return result
		end
		local source, linedefined, nups, meta_name, meta_params, meta_vararg = lua_frame_meta(nativefn, resolved.record)
		source = source or short or "?"
		linedefined = linedefined or 0
		if name == nil or name == "" then
			name = meta_name
		end
		if meta_params ~= nil then
			nparams = meta_params
		end
		if meta_vararg ~= nil then
			isvararg = meta_vararg
		end
		set_source(source, short or chunkid(source), "Lua", linedefined)
		set_line(line)
		set_name(name)
		set_nups(nups)
		set_args(nparams, isvararg)
		set_func(fn)
		return result
	end
	errorfn("debug.getinfo: function or proto expected", 2)
end

local function debug_setinfo(target, info)
	if typefn(info) ~= "table" then
		errorfn("invalid argument #2 to 'debug.setinfo' (table expected)", 2)
	end
	local name = info.name
	if name ~= nil and typefn(name) ~= "string" then
		errorfn("debug.setinfo: invalid type for 'name' (string expected, got " .. typefn(name) .. ")", 2)
	end
	local source = info.source
	if source ~= nil and typefn(source) ~= "string" then
		errorfn("debug.setinfo: invalid type for 'source' (string expected, got " .. typefn(source) .. ")", 2)
	end
	local short_src = info.short_src
	if short_src ~= nil and typefn(short_src) ~= "string" then
		errorfn("debug.setinfo: invalid type for 'short_src' (string expected, got " .. typefn(short_src) .. ")", 2)
	end
	local currentline = info.currentline
	if currentline ~= nil then
		if typefn(currentline) ~= "number" then
			errorfn("debug.setinfo: invalid type for 'currentline' (number expected, got " .. typefn(currentline) .. ")", 2)
		end
		if currentline ~= currentline or currentline == mathhuge or currentline == -mathhuge then
			errorfn("debug.setinfo: invalid type for 'currentline' (finite number expected)", 2)
		end
		currentline = mathfloor(currentline)
	end
	local linedefined = info.linedefined
	if linedefined ~= nil then
		if typefn(linedefined) ~= "number" then
			errorfn("debug.setinfo: invalid type for 'linedefined' (number expected, got " .. typefn(linedefined) .. ")", 2)
		end
		if linedefined ~= linedefined or linedefined == mathhuge or linedefined == -mathhuge then
			errorfn("debug.setinfo: invalid type for 'linedefined' (finite number expected)", 2)
		end
		linedefined = mathfloor(linedefined)
	end
	if source == nil and short_src ~= nil and short_src ~= "" then
		source = "=" .. short_src
	end
	local line = currentline
	if line == nil then
		line = linedefined
	end
	local meta = meta_for(target)
	local fn = nil
	if meta == nil then
		if typefn(target) == "function" then
			fn = actual_function(target)
		elseif typefn(target) == "number" then
			if target ~= mathfloor(target) or target < 1 then
				errorfn("debug.setinfo: invalid function or stack level", 2)
			end
			local resolved = chunkresolve ~= nil and chunkresolve(target, 3, nil) or nil
			if resolved == nil then
				errorfn("debug.setinfo: invalid function or stack level", 2)
			end
			fn = resolved.nativefn or resolved.fn
		else
			errorfn("debug.setinfo: function or level expected", 2)
		end
	end
	if name == nil and source == nil and line == nil then
		return
	end
	local token, compact = debugtoken()
	local channel = debugchannel(compact, 1, 4)
	if meta == nil then
		channel[2] = fn
	end
	if name ~= nil then
		channel[3] = name
	end
	if source ~= nil then
		channel[4] = source
	end
	local request = guard_request({
		token = token,
		capacities = { 4 },
	})
	if meta ~= nil then
		request.proto = meta.addr
	end
	if name ~= nil then
		request.name = true
	end
	if source ~= nil then
		request.source = true
	end
	if line ~= nil then
		request.linedefined = line
	end
	local ok, result = pcallfn(debugfetch, "debug_setinfo", request, 60)
	channel[2] = nil
	channel[3] = nil
	channel[4] = nil
	if not ok then
		errorfn(tostringfn(result), 2)
	end
	for key in pairsfn(meta_cache) do
		meta_cache[key] = nil
	end
	local proto_addr = tonumberfn(result) or 0
	if meta ~= nil then
		if name ~= nil then
			meta.name = name
		end
		if source ~= nil then
			meta.source = source
		end
		if line ~= nil then
			meta.linedefined = line
		end
	end
	if proto_addr ~= 0 then
		for _, item in pairsfn(proto_data) do
			if item ~= meta and item.addr == proto_addr then
				if name ~= nil then
					item.name = name
				end
				if source ~= nil then
					item.source = source
				end
				if line ~= nil then
					item.linedefined = line
				end
			end
		end
	end
	if fn ~= nil and meta == nil and source ~= nil then
		local record = record_for(fn)
		if record ~= nil then
			record.raw = source
			record.source = chunkid(source)
		end
	end
end

local function debug_isvalidlevel(level)
	assertfn(typefn(level) == "number", "isvalidlevel: number expected")
	if level < 1 or level % 1 ~= 0 then
		return false
	end
	return debug_info(level + 1, "f") ~= nil
end

local function debug_getcallstack(level)
	local start = typefn(level) == "number" and level or 1
	if start < 1 then
		start = 1
	end
	local stack = {}
	local depth = start + 1
	while true do
		local fn = debug_info(depth, "f")
		if fn == nil then
			break
		end
		stack[#stack + 1] = { func = fn, currentline = debug_info(depth, "l") }
		depth += 1
	end
	return stack
end

local function debug_getupvalues(fn)
	fn = upvalue_target(fn, "getupvalues")
	local meta = meta_for(fn)
	if meta ~= nil then
		return tablecreate(meta.nups or 0)
	end
	if debug_is_c(fn) then
		errorfn("debug.getupvalues: C closures are not supported", 2)
	end
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local buffer = debugchannel(compact, 2, 257)
	first[2] = fn
	local request = guard_request({
		token = token,
		capacities = { 2, 257 },
	})
	local ok, body = pcallfn(debugfetch, "debug_upvalues", request, 60)
	first[2] = nil
	if not ok then
		buffer[1] = nil
		errorfn("debug.getupvalues: " .. tostringfn(body), 2)
	end
	local count = tonumberfn(body) or 0
	local result = tablecreate(count)
	for index = 1, count do
		result[index] = buffer[index + 1]
	end
	buffer[1] = nil
	return result
end

local function debug_getconstants(fn)
	local meta = meta_for(fn)
	if meta == nil then
		assertfn(typefn(fn) == "function", "debug.getconstants: function expected")
		if debug_is_c(fn) then
			errorfn("debug.getconstants: C closures are not supported", 2)
		end
		fn = actual_function(fn)
	end
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local buffer = debugchannel(compact, 2, 257)
	local request = guard_request({
		token = token,
		capacities = { 2, 257 },
	})
	if meta ~= nil then
		request.proto = meta.addr
	else
		first[2] = fn
	end
	local ok, body = pcallfn(debugfetch, "debug_constants", request, 60)
	first[2] = nil
	if not ok then
		buffer[1] = nil
		errorfn("debug.getconstants: " .. tostringfn(body), 2)
	end
	local count = tonumberfn(body) or 0
	local result = tablecreate(count)
	for index = 1, count do
		result[index] = buffer[index + 1]
	end
	buffer[1] = nil
	return result
end

local function slot_index(value, context, position)
	local number = tonumberfn(value)
	local place = position or 2
	assertfn(number and number % 1 == 0 and number >= 1, "invalid argument #" .. tostringfn(place) .. " to '" .. context .. "' (number expected)")
	return number
end

local proto_counts = setmetatablefn({}, { __mode = "k" })

local function proto_count(fn, context)
	local meta = meta_for(fn)
	if meta ~= nil and typefn(meta.childcount) == "number" then
		return meta.childcount
	end
	local cached = proto_counts[fn]
	if cached ~= nil then
		return cached
	end
	local token, compact = debugtoken()
	local channel = debugchannel(compact, 1, 2)
	local request = guard_request({
		token = token,
		capacities = { 2 },
		mode = "proto_count",
	})
	if meta ~= nil then
		request.proto = meta.addr
	else
		channel[2] = fn
	end
	local ok, body = pcallfn(debugfetch, "debug_proto", request, 60)
	channel[2] = nil
	if not ok then
		errorfn(body, 2)
	end
	local count = tonumberfn(body)
	assertfn(count and count >= 0, "debug." .. context .. ": invalid bridge response (" .. stringsub(tostringfn(body), 1, 48) .. ")")
	proto_counts[fn] = count
	return count
end

local function debug_getprotos(fn)
	fn = upvalue_target(fn, "getprotos")
	local meta = meta_for(fn)
	if meta == nil and debug_is_c(fn) then
		errorfn("debug.getprotos: C closures are not supported", 2)
	end
	local count = proto_count(fn, "getprotos")
	if count == 0 then
		return {}
	end
	local capacity = count * 9 + 1
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local buffer = debugchannel(compact, 2, capacity)
	local request = guard_request({
		token = token,
		capacities = { 2, capacity },
		mode = "proto_list",
	})
	if meta ~= nil then
		request.proto = meta.addr
	else
		first[2] = fn
	end
	local owner = meta ~= nil and meta.owner or fn
	local ok, body = pcallfn(debugfetch, "debug_proto", request, 60)
	first[2] = nil
	if not ok then
		buffer[1] = nil
		errorfn(body, 2)
	end
	local result = tablecreate(count)
	for index = 1, count do
		local offset = 1 + (index - 1) * 9
		result[index] = make_proxy(read_meta_channel(buffer, offset + 1), owner)
	end
	buffer[1] = nil
	return result
end

local function debug_getproto(fn, index, activated)
	local function shell_for(nups)
		local loader = env.getfunc and env.getfunc("loadstring")
		if typefn(loader) ~= "function" then
			return nil
		end
		local source
		if nups <= 0 then
			source = "return function() end"
		else
			local names = tablecreate(nups)
			for slot = 1, nups do
				names[slot] = "u" .. tostringfn(slot)
			end
			local list = tableconcat(names, ",")
			source = "local " .. list .. "\nreturn function() return " .. list .. " end"
		end
		local compiled = loader(source)
		if typefn(compiled) ~= "function" then
			return nil
		end
		local ok, shell = pcallfn(compiled)
		if not ok or typefn(shell) ~= "function" then
			return nil
		end
		return shell
	end

	local function attach(target, position, shell)
		local targetmeta = meta_for(target)
		local token, compact = debugtoken()
		local first = debugchannel(compact, 1, 2)
		local second = debugchannel(compact, 2, 2)
		local request = guard_request({
			token = token,
			capacities = { 2, 2 },
			mode = "proto_one",
			index = position,
		})
		if targetmeta ~= nil then
			request.proto = targetmeta.addr
		else
			first[2] = target
		end
		second[2] = shell
		local ok, body = pcallfn(debugfetch, "debug_proto", request, 60)
		first[2] = nil
		second[2] = nil
		if not ok then
			return false
		end
		return body == "1"
	end

	if activated ~= nil and typefn(activated) ~= "boolean" then
		errorfn("debug.getproto: boolean expected", 2)
	end
	fn = upvalue_target(fn, "getproto")
	index = slot_index(index, "getproto")
	local meta = meta_for(fn)
	if meta == nil and debug_is_c(fn) then
		errorfn("debug.getproto: C closures are not supported", 2)
	end
	if activated then
		local token, compact = debugtoken()
		local first = debugchannel(compact, 1, 2)
		local buffer = debugchannel(compact, 2, 257)
		local request = guard_request({
			token = token,
			capacities = { 2, 257 },
			mode = "proto_active",
			index = index,
			child = true,
		})
		if meta ~= nil then
			request.proto = meta.addr
		else
			first[2] = fn
		end
		local ok, body = pcallfn(debugfetch, "debug_proto", request, 60)
		first[2] = nil
		if not ok then
			buffer[1] = nil
			errorfn(body, 2)
		end
		local found = tonumberfn(body) or 0
		local result = tablecreate(found)
		for position = 1, found do
			result[position] = buffer[position + 1]
		end
		local child = nil
		if found == 0 then
			child = read_meta_channel(buffer, 2)
		end
		buffer[1] = nil
		if child ~= nil and typefn(child.addr) == "number" then
			local nups = tonumberfn(child.nups)
			if nups ~= nil then
				local shell = shell_for(nups)
				if shell ~= nil and attach(fn, index, shell) then
					return { shell }
				end
			end
		end
		return result
	end
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local buffer = debugchannel(compact, 2, 10)
	local request = guard_request({
		token = token,
		capacities = { 2, 10 },
		mode = "proto_inactive",
		index = index,
	})
	if meta ~= nil then
		request.proto = meta.addr
	else
		first[2] = fn
	end
	local ok, body = pcallfn(debugfetch, "debug_proto", request, 60)
	first[2] = nil
	if not ok then
		buffer[1] = nil
		errorfn(body, 2)
	end
	local child = read_meta_channel(buffer, 2)
	buffer[1] = nil
	if typefn(child.addr) ~= "number" then
		errorfn("debug.getproto: the prototype could not be read", 2)
	end
	local owner = meta ~= nil and meta.owner or fn
	return make_proxy(child, owner)
end

local function debug_upvalue_request(mode, target, index, value, checked)
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local second = debugchannel(compact, 2, 2)
	first[2] = target
	second[2] = value
	local request = guard_request({
		token = token,
		capacities = { 2, 2 },
		mode = mode,
		index = index,
		checked = checked,
	})
	local ok, result = pcallfn(debugfetch, "debug_upvalue", request, 60)
	first[2] = nil
	local answer = second[2]
	second[2] = nil
	if not ok then
		errorfn("debug: " .. tostringfn(result), 2)
	end
	if checked and result == "2" then
		local name = mode == "get" and "getupvalue" or "setupvalue"
		errorfn("debug." .. name .. ": invalid upvalue index " .. tostringfn(index), 3)
	end
	if result ~= "1" then
		return nil
	end
	return answer
end

local function stack_level(value, context, minimum, position)
	local number = tonumberfn(value)
	local ok = number and number % 1 == 0 and number >= minimum
	assertfn(ok, "invalid argument #" .. tostringfn(position) .. " to '" .. context .. "' (number expected)")
	return number
end

local function debug_stack_request(mode, thread, level, index, value, wrapper)
	local snapshot = mode == "get" and index == nil
	local second_capacity = snapshot and 257 or 2
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 4)
	local second = debugchannel(compact, 2, second_capacity)
	first[2] = thread
	first[3] = wrapper
	first[4] = runningfn()
	second[2] = value
	local request = guard_request({
		token = token,
		capacities = { 4, second_capacity },
		mode = mode,
		level = level,
	})
	if index ~= nil then
		request.index = index
	end
	local ok, result = pcallfn(debugfetch, "debug_stack", request, 60)
	first[2] = nil
	first[3] = nil
	first[4] = nil
	if not ok then
		second[1] = nil
		errorfn("debug: " .. tostringfn(result), 2)
	end
	if snapshot then
		local count = tonumberfn(result) or 0
		local answer = tablecreate(count)
		for position = 1, count do
			answer[position] = second[position + 1]
		end
		second[1] = nil
		return answer
	end
	local answer = second[2]
	second[2] = nil
	if result ~= "1" then
		return nil
	end
	if mode == "set" then
		return true
	end
	return answer
end

local function debug_getupvalue(fn, index)
	fn = upvalue_target(fn, "getupvalue")
	index = slot_index(index, "getupvalue")
	local meta = meta_for(fn)
	if meta ~= nil then
		if index > (meta.nups or 0) then
			errorfn("debug.getupvalue: invalid upvalue index " .. tostringfn(index), 2)
		end
		return nil
	end
	if debug_is_c(fn) then
		errorfn("debug.getupvalue: invalid upvalue index " .. tostringfn(index), 2)
	end
	return debug_upvalue_request("get", fn, index, false, true)
end

local function debug_setupvalue(fn, index, value)
	fn = upvalue_target(fn, "setupvalue")
	local meta = meta_for(fn)
	if meta ~= nil then
		errorfn("debug.setupvalue: inactive prototype has no bound upvalues", 2)
	end
	index = slot_index(index, "setupvalue")
	if debug_is_c(fn) then
		errorfn("debug.setupvalue: invalid upvalue index " .. tostringfn(index), 2)
	end
	debug_upvalue_request("set", fn, index, value, true)
end

local function debug_constant_request(mode, target, index, value)
	local meta = meta_for(target)
	local token, compact = debugtoken()
	local first = debugchannel(compact, 1, 2)
	local second = debugchannel(compact, 2, 2)
	local request = guard_request({
		token = token,
		capacities = { 2, 2 },
		mode = mode,
		index = index,
	})
	if meta ~= nil then
		request.proto = meta.addr
	else
		first[2] = target
	end
	second[2] = value
	local ok, result = pcallfn(debugfetch, "debug_constant", request, 60)
	first[2] = nil
	local answer = second[2]
	second[2] = nil
	if not ok then
		errorfn("debug: " .. tostringfn(result), 2)
	end
	if result ~= "1" then
		return nil
	end
	return answer
end

local function debug_getconstant(fn, index)
	local meta = meta_for(fn)
	if meta == nil then
		assertfn(typefn(fn) == "function", "debug.getconstant: function expected")
		if debug_is_c(fn) then
			errorfn("debug.getconstant: C closures are not supported", 2)
		end
		fn = actual_function(fn)
	end
	index = slot_index(index, "getconstant")
	return debug_constant_request("get", fn, index, false)
end

local function debug_setconstant(fn, index, value)
	local meta = meta_for(fn)
	if meta == nil then
		assertfn(typefn(fn) == "function", "debug.setconstant: function expected")
		if debug_is_c(fn) then
			errorfn("debug.setconstant: C closures are not supported", 2)
		end
		fn = actual_function(fn)
	end
	index = slot_index(index, "setconstant")
	debug_constant_request("set", fn, index, value)
	return true
end

local function debug_getstack(first, second, third)
	local running = runningfn()
	local thread, level_value, index_value, level_position, index_position
	if typefn(first) == "thread" then
		thread = first
		level_value = second
		index_value = third
		level_position = 2
		index_position = 3
	else
		assertfn(typefn(first) == "number", "invalid argument #1 to 'getstack' (number or thread expected)")
		thread = running
		level_value = first
		index_value = second
		level_position = 1
		index_position = 2
	end
	local minimum = thread == running and 1 or 0
	local level = stack_level(level_value, "getstack", minimum, level_position)
	local index = nil
	if index_value ~= nil then
		index = slot_index(index_value, "getstack", index_position)
	end
	return debug_stack_request("get", thread, level, index, false, debug_getstack)
end

local function debug_setstack(first, second, third, fourth)
	local running = runningfn()
	local thread, level_value, index_value, value, level_position, index_position
	if typefn(first) == "thread" then
		thread = first
		level_value = second
		index_value = third
		value = fourth
		level_position = 2
		index_position = 3
	else
		assertfn(typefn(first) == "number", "invalid argument #1 to 'setstack' (number or thread expected)")
		thread = running
		level_value = first
		index_value = second
		value = third
		level_position = 1
		index_position = 2
	end
	local minimum = thread == running and 1 or 0
	local level = stack_level(level_value, "setstack", minimum, level_position)
	local index = slot_index(index_value, "setstack", index_position)
	debug_stack_request("set", thread, level, index, value, debug_setstack)
	return true
end

local function debug_patchchunk(chunk, chunkname)
	if typefn(chunk) ~= "function" then
		errorfn("debug: function expected", 2)
	end
	if typefn(chunkname) ~= "string" then
		errorfn("debug: chunk name expected", 2)
	end
	local token, compact = debugtoken()
	local channel = debugchannel(compact, 1, 4)
	channel[2] = chunk
	channel[3] = chunkname
	local request = guard_request({
		token = token,
		capacities = { 4 },
	})
	local ok, result = pcallfn(debugfetch, "debug_source", request, 60)
	channel[2] = nil
	channel[3] = nil
	if not ok then
		errorfn(tostringfn(result), 2)
	end
	if tonumberfn(result) == nil then
		errorfn("debug: chunk source could not be written", 2)
	end
	return chunk
end
env.patchchunk = debug_patchchunk

local raw_getmetatable, raw_setmetatable = (function(selectfn)
	local function raw_getmetatable(...)
		if selectfn("#", ...) < 1 then
			errorfn("missing argument #1", 2)
		end
		local value = ...
		local token, compact = debugtoken()
		local first = debugchannel(compact, 1, 2)
		local second = debugchannel(compact, 2, 2)
		first[2] = env.realvalue(value)
		local request = guard_request({
			token = token,
			capacities = { 2, 2 },
		})
		local ok, body = pcallfn(debugfetch, "rawmt_get", request, 60)
		first[2] = nil
		if not ok then
			second[1] = nil
			second[2] = nil
			errorfn("getrawmetatable: " .. tostringfn(body), 2)
		end
		second[1] = nil
		local metatable = second[2]
		second[2] = nil
		if body ~= "1" or metatable == nil or metatable == false then
			return nil
		end
		if typefn(metatable) ~= "table" then
			errorfn("getrawmetatable: the metatable was not delivered", 2)
		end
		return metatable
	end

	local function raw_setmetatable(...)
		local count = selectfn("#", ...)
		if count < 1 then
			errorfn("missing argument #1", 2)
		end
		local value, metatable = ...
		if value == nil then
			errorfn("invalid argument #1 to 'setrawmetatable' (object must not be nil)", 2)
		end
		if count < 2 or (metatable ~= nil and typefn(metatable) ~= "table") then
			errorfn("table or nil expected", 2)
		end
		local realvalue = env.realvalue(value)
		local realmeta = env.realvalue(metatable)
		local token, compact = debugtoken()
		local first = debugchannel(compact, 1, 2)
		local second = debugchannel(compact, 2, 2)
		first[2] = realvalue
		second[2] = realmeta
		local request = guard_request({
			token = token,
			capacities = { 2, 2 },
		})
		local ok, body = pcallfn(debugfetch, "rawmt_set", request, 60)
		first[2] = nil
		second[2] = nil
		second[1] = nil
		if not ok then
			errorfn(tostringfn(body), 2)
		end
		if body ~= "1" then
			errorfn("setrawmetatable: the metatable could not be written", 2)
		end
		return value
	end

	return raw_getmetatable, raw_setmetatable
end)(select)

local debug_proxy = setmetatablefn({
	info = debug_info,
	getinfo = debug_getinfo,
	getupvalues = debug_getupvalues,
	getconstants = debug_getconstants,
	getproto = debug_getproto,
	getprotos = debug_getprotos,
	getupvalue = debug_getupvalue,
	setupvalue = debug_setupvalue,
	getconstant = debug_getconstant,
	setconstant = debug_setconstant,
	getstack = debug_getstack,
	setstack = debug_setstack,
	getcallstack = debug_getcallstack,
	isvalidlevel = debug_isvalidlevel,
	is_valid_level = debug_isvalidlevel,
	setinfo = debug_setinfo,
	getmetatable = raw_getmetatable,
	setmetatable = raw_setmetatable,
}, { __index = debugbase })
rawsetfn(env.realenv, "debug", debug_proxy)
env.register("getconstant", debug_getconstant)
env.register("getconstants", debug_getconstants)
env.register("setconstant", debug_setconstant)
env.register("getupvalue", debug_getupvalue)
env.register("getupvalues", debug_getupvalues)
env.register("setupvalue", debug_setupvalue)
env.register("getstack", debug_getstack)
env.register("setstack", debug_setstack)
env.register("getproto", debug_getproto)
env.register("getprotos", debug_getprotos)
env.register("getinfo", debug_getinfo)
env.register("getcallstack", debug_getcallstack)
env.register("isvalidlevel", debug_isvalidlevel)
env.register("setinfo", debug_setinfo)
env.register("getrawmetatable", raw_getmetatable)
env.register("setrawmetatable", raw_setmetatable)
end
