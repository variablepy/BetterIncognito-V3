do
local originalload = nil

pcall(function()
	originalload = loadstring
end)

local wrapper = nil
local nativechecked = false
local nativeavailable = false
local loadslots = {}
local chunkcounter = 0

local rawgetfn = rawget
local rawsetfn = rawset
local pairsfn = pairs
local typefn = type
local pcallfn = pcall
local errorfn = error
local selectfn = select
local rawequalfn = rawequal
local getfenvfn = getfenv
local setfenvfn = setfenv
local getmetatablefn = getmetatable
local setmetatablefn = setmetatable
local unpackfn = unpack or table.unpack
local stringsub = string.sub
local stringformat = string.format
local stringfind = string.find
local tostringfn = tostring
local nativeinfo = debug.info
local native_new = env.rawnewinstance or Instance.new
env.nativeinfo = nativeinfo

local function pack(...)
	return { n = selectfn("#", ...), ... }
end

local records = setmetatable({}, { __mode = "k" })
local envstates = setmetatable({}, { __mode = "k" })

local function chunkid(chunkname)
	if typefn(chunkname) ~= "string" then
		return "?"
	end
	local first = stringsub(chunkname, 1, 1)
	local length = #chunkname
	if first == "=" then
		if length <= 256 then
			return stringsub(chunkname, 2)
		end
		return stringsub(chunkname, 2, 256)
	elseif first == "@" then
		if length <= 256 then
			return stringsub(chunkname, 2)
		end
		return "..." .. stringsub(chunkname, length - 251)
	end
	local newline = stringfind(chunkname, "[\r\n]")
	local linelen = newline and (newline - 1) or length
	if linelen > 241 then
		linelen = 241
	end
	if linelen < length then
		return stringformat("[string \"%s...\"]", stringsub(chunkname, 1, linelen))
	end
	return stringformat("[string \"%s\"]", chunkname)
end

local function displayname(chunkname, source)
	return chunkid(chunkname or source or "")
end

local function chunkresolve(level, base, target)
	local start = base or 3
	local seen = target == nil and start == 3 and 1 or 0
	local n = start
	local skipc = false
	local steps = 0
	while steps < 10000 do
		steps += 1
		local fn
		local line
		if target ~= nil then
			fn = nativeinfo(target, n, "f")
			if fn == nil then
				break
			end
			line = nativeinfo(target, n, "l")
		else
			fn = nativeinfo(n, "f")
			if fn == nil then
				break
			end
			line = nativeinfo(n, "l")
		end
		local isc = line == -1
		local record = records[fn]
		if record ~= nil and fn == record.chunk then
			if seen == level then
				local outn = n
				if target == nil then
					outn = n - 1
				end
				return {
					native = outn,
					fn = record.wrapper,
					nativefn = fn,
					record = record,
					thread = target,
				}
			end
			seen += 1
			skipc = true
			n += 1
		else
			local hide = false
			if record ~= nil and fn == record.wrapper then
				hide = true
				skipc = false
			elseif skipc and isc then
				hide = true
				skipc = false
			elseif skipc then
				skipc = false
			end
			if not hide then
				if seen == level then
					local outn = n
					if target == nil then
						outn = n - 1
					end
					return {
						native = outn,
						fn = fn,
						nativefn = fn,
						record = nil,
						thread = target,
					}
				end
				seen += 1
			end
			n += 1
		end
	end
	return nil
end

local function chunkrecord(fn)
	if typefn(fn) == "function" then
		return records[fn]
	end
	return nil
end

env.chunkresolve = chunkresolve
env.chunkrecord = chunkrecord
env.chunkid = chunkid

local function ensurestate(closureenv)
	local state = envstates[closureenv]
	if state ~= nil then
		return state
	end
	state = {
		owned = {},
		target = env.realenv,
		writable = false,
		proxied = false,
		oldmeta = nil,
	}
	local probe = {}
	local probed, written = pcallfn(function()
		rawsetfn(closureenv, probe, true)
		local okwrite = rawgetfn(closureenv, probe) == true
		rawsetfn(closureenv, probe, nil)
		return okwrite
	end)
	state.writable = probed and written == true
	if closureenv == env.realenv then
		envstates[closureenv] = state
		return state
	end
	pcallfn(function()
		local oldmeta = getmetatablefn(closureenv)
		local meta = {}
		if typefn(oldmeta) == "table" then
			state.oldmeta = oldmeta
			for key, value in pairsfn(oldmeta) do
				if key ~= "__index" and key ~= "__newindex" then
					meta[key] = value
				end
			end
		end
		meta.__index = function(_, key)
			local value = rawgetfn(state.target, key)
			if value ~= nil then
				return value
			end
			local old = state.oldmeta
			if old == nil then
				return nil
			end
			local oldindex = rawgetfn(old, "__index")
			if typefn(oldindex) == "function" then
				return oldindex(closureenv, key)
			elseif typefn(oldindex) == "table" then
				return oldindex[key]
			end
			return nil
		end
		meta.__newindex = function(_, key, value)
			rawsetfn(state.target, key, value)
			if value == nil then
				state.owned[key] = nil
			else
				state.owned[key] = true
			end
		end
		setmetatablefn(closureenv, meta)
		state.proxied = true
	end)
	envstates[closureenv] = state
	return state
end

local function wrapchunk(chunk, chunkname, source)
	local closureenv = getfenvfn(chunk)
	local display = displayname(chunkname, source)
	local keepenv = stringfind(source or "", "%-%-!%s*optimize%s*[12]") ~= nil
	local wrapper = nil
	local state = ensurestate(closureenv)
	local function syncin(target)
		state.target = target
		local owned = state.owned
		if state.writable then
			for key in pairsfn(owned) do
				if rawgetfn(target, key) == nil and rawgetfn(closureenv, key) ~= nil then
					rawsetfn(closureenv, key, nil)
				end
			end
			for key, value in pairsfn(target) do
				rawsetfn(closureenv, key, value)
				owned[key] = true
			end
		end
		local base = {}
		for key, value in pairsfn(target) do
			base[key] = value
		end
		return base
	end
	local function syncout(target, base)
		if base == nil or not state.writable then
			return
		end
		local owned = state.owned
		for key, value in pairsfn(closureenv) do
			local previous = base[key]
			if previous == nil or not rawequalfn(previous, value) then
				rawsetfn(target, key, value)
				if value == nil then
					owned[key] = nil
				else
					owned[key] = true
				end
			end
		end
		for key, value in pairsfn(base) do
			if value ~= nil and rawgetfn(closureenv, key) == nil then
				rawsetfn(target, key, nil)
				owned[key] = nil
			end
		end
	end
	wrapper = function(...)
		local target = getfenvfn(wrapper)
		if target == env.realenv then
			local caller = getfenvfn(2)
			if typefn(caller) == "table" then
				target = caller
			end
		end
		if typefn(target) ~= "table" then
			target = env.realenv
		end
		local returned
		if keepenv and closureenv ~= env.realenv and state.writable and target ~= closureenv then
			local base = syncin(target)
			returned = pack(pcallfn(chunk, ...))
			syncout(target, base)
		elseif target == closureenv then
			returned = pack(pcallfn(chunk, ...))
		else
			pcallfn(setfenvfn, chunk, target)
			returned = pack(pcallfn(chunk, ...))
			pcallfn(setfenvfn, chunk, closureenv)
		end
		if not returned[1] then
			errorfn(returned[2], 0)
		end
		return unpackfn(returned, 2, returned.n)
	end
	pcallfn(setfenvfn, wrapper, env.realenv)
	local record = { chunk = chunk, wrapper = wrapper, source = display, raw = chunkname or source or "" }
	records[wrapper] = record
	records[chunk] = record
	return wrapper
end

local function nativeload()
	if nativechecked then
		return nativeavailable and originalload or nil
	end
	nativechecked = true
	if type(originalload) ~= "function" or originalload == wrapper then
		return nil
	end
	local ok, chunk = pcall(originalload, "return 1")
	nativeavailable = ok and type(chunk) == "function"
	return nativeavailable and originalload or nil
end

local function getloadslot(folder, slotindex)
	local cached = loadslots[slotindex]
	if cached ~= nil and cached.Parent == folder then
		return cached
	end
	local slotname = "bi_load_" .. tostring(slotindex)
	local piece = folder:FindFirstChild(slotname)
	if piece == nil or piece.ClassName ~= "ModuleScript" then
		local okmake, made = pcallfn(function()
			local module = native_new("ModuleScript")
			module.Name = slotname
			module.Parent = folder
			return module
		end)
		if not okmake then
			return nil
		end
		piece = made
	end
	loadslots[slotindex] = piece
	return piece
end

env.register("loadstring", function(source, chunkname)
	if typefn(source) ~= "string" then
		return nil, "invalid argument #1 to 'loadstring' (string expected)"
	end
	if chunkname ~= nil and typefn(chunkname) ~= "string" then
		if typefn(chunkname) == "number" then
			chunkname = tostringfn(chunkname)
		else
			errorfn("invalid argument #2 to 'loadstring' (string expected, got " .. typefn(chunkname) .. ")", 0)
		end
	end
	if source == "" then
		return wrapchunk(function() end, chunkname, source)
	end

	local display = displayname(chunkname, source)
	local loader = nativeload()
	if loader ~= nil then
		local ok, chunk, message = pcall(loader, source, chunkname)
		if ok and typefn(chunk) == "function" then
			return wrapchunk(chunk, chunkname, source)
		end
		if ok then
			return nil, message or "loadstring failed"
		end
	end

	local folder = env.hostfolder()
	if folder == nil then
		return nil, "the compile host is unavailable"
	end

	chunkcounter += 1
	local slotindex = ((chunkcounter - 1) % 16) + 1
	local piece = getloadslot(folder, slotindex)
	if piece == nil then
		return nil, "the compile host is unavailable"
	end

	local path = "/chunk?c=" .. piece.Name .. "&n=" .. env.urlEncode("=" .. display)
	local body, code = env.httpPost(path, source, 60)
	if code == 200 then
		local ok, chunk = pcall(env.rawrequire, env.unwrap(piece))
		if ok and typefn(chunk) == "function" then
			local patch = env.patchchunk
			if patch ~= nil then
				local patched, problem = pcallfn(patch, chunk, chunkname or source)
				if not patched then
					return nil, tostringfn(problem)
				end
			end
			return wrapchunk(chunk, chunkname, source)
		end
		return nil, tostring(chunk)
	end
	return nil, body or ("the compile service failed: " .. tostring(code))
end)

wrapper = rawget(env.store, "loadstring")

local function iscclosure(fn)
	assert(type(fn) == "function", "expected function")
	local ok, firstline = pcallfn(nativeinfo, fn, "l")
	return ok and firstline == -1
end

local function islclosure(fn)
	assert(type(fn) == "function", "expected function")
	local ok, firstline = pcallfn(nativeinfo, fn, "l")
	return ok and firstline ~= -1
end

env.register("iscclosure", iscclosure)
env.register("islclosure", islclosure)

env.register("require", function(target)
	return env.callprotected(env.rawrequire, target)
end)
end
