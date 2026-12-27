local originalload = nil

pcall(function()
	originalload = loadstring
end)

local wrapper = nil
local nativechecked = false
local nativeavailable = false
local hostfolder = nil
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
local runningfn = coroutine.running
local nativeinfo = debug.info

local function pack(...)
	return { n = selectfn("#", ...), ... }
end

local records = setmetatable({}, { __mode = "k" })
local envstates = setmetatable({}, { __mode = "k" })

local function chunkid(chunkname)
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
	local display = chunkname
	if display == nil then
		display = source or ""
	end
	return chunkid(display)
end

local function remapinfo(fn, options, ...)
	if typefn(fn) == "number" then
		return nativeinfo(fn + 1, options, ...)
	end
	if typefn(fn) == "thread" and typefn(options) == "number" then
		if fn == runningfn() then
			return nativeinfo(fn, options + 1, ...)
		end
		return nativeinfo(fn, options, ...)
	end
	local record = typefn(fn) == "function" and records[fn] or nil
	if record == nil or typefn(options) ~= "string" then
		return nativeinfo(fn, options, ...)
	end
	local values = {}
	local count = 0
	for index = 1, #options do
		local option = stringsub(options, index, index)
		if option == "s" then
			count += 1
			values[count] = record.source
		elseif option == "f" then
			count += 1
			values[count] = fn
		else
			local result = pack(nativeinfo(record.chunk, option, ...))
			for position = 1, result.n do
				count += 1
				values[count] = result[position]
			end
		end
	end
	return unpackfn(values, 1, count)
end

local debugtable = {}
local nativeglobal = rawgetfn(bi.realenv, "debug") or debug
for key, value in pairsfn(nativeglobal) do
	debugtable[key] = value
end
debugtable.info = remapinfo
rawsetfn(bi.realenv, "debug", debugtable)

local function ensurestate(env)
	local state = envstates[env]
	if state ~= nil then
		return state
	end
	state = {
		owned = {},
		target = bi.realenv,
		writable = false,
		proxied = false,
		oldmeta = nil,
	}
	local probe = {}
	local probed, written = pcallfn(function()
		rawsetfn(env, probe, true)
		local okwrite = rawgetfn(env, probe) == true
		rawsetfn(env, probe, nil)
		return okwrite
	end)
	state.writable = probed and written == true
	if env == bi.realenv then
		envstates[env] = state
		return state
	end
	pcallfn(function()
		local oldmeta = getmetatablefn(env)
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
				return oldindex(env, key)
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
		setmetatablefn(env, meta)
		state.proxied = true
	end)
	envstates[env] = state
	return state
end

local function wrapchunk(chunk, chunkname, source)
	local env = getfenvfn(chunk)
	local display = displayname(chunkname, source)
	local keepenv = stringfind(source or "", "%-%-!%s*optimize%s*[12]") ~= nil
	local wrapper = nil
	local state = ensurestate(env)
	local function syncin(target)
		state.target = target
		local owned = state.owned
		if state.writable then
			for key in pairsfn(owned) do
				if rawgetfn(target, key) == nil and rawgetfn(env, key) ~= nil then
					rawsetfn(env, key, nil)
				end
			end
			for key, value in pairsfn(target) do
				rawsetfn(env, key, value)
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
		for key, value in pairsfn(env) do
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
			if value ~= nil and rawgetfn(env, key) == nil then
				rawsetfn(target, key, nil)
				owned[key] = nil
			end
		end
	end
	wrapper = function(...)
		local target = getfenvfn(wrapper)
		if target == bi.realenv then
			local caller = getfenvfn(2)
			if typefn(caller) == "table" then
				target = caller
			end
		end
		if typefn(target) ~= "table" then
			target = bi.realenv
		end
		local returned
		if keepenv and env ~= bi.realenv and state.writable and target ~= env then
			local base = syncin(target)
			returned = pack(pcallfn(chunk, ...))
			syncout(target, base)
		elseif target == env then
			returned = pack(pcallfn(chunk, ...))
		else
			pcallfn(setfenvfn, chunk, target)
			returned = pack(pcallfn(chunk, ...))
			pcallfn(setfenvfn, chunk, env)
		end
		if not returned[1] then
			errorfn(returned[2], 0)
		end
		return unpackfn(returned, 2, returned.n)
	end
	pcallfn(setfenvfn, wrapper, bi.realenv)
	local record = { chunk = chunk, source = display }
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

local function gethost()
	if hostfolder ~= nil and hostfolder.Parent ~= nil then
		return hostfolder
	end
	local ok, service = pcall(function()
		return bi.rawgame:GetService("CoreGui")
	end)
	if not ok or service == nil then
		return nil
	end
	local found = service:FindFirstChild("bihost")
	if found == nil then
		local okmake, made = pcall(function()
			local folder = Instance.new("Folder")
			folder.Name = "bihost"
			folder.Parent = service
			return folder
		end)
		if not okmake then
			return nil
		end
		found = made
	end
	hostfolder = found
	return hostfolder
end

local function getloadslot(folder, slotindex)
	local cached = loadslots[slotindex]
	if cached ~= nil and cached.Parent == folder then
		return cached
	end
	local slotname = "bi_load_" .. tostring(slotindex)
	local piece = folder:FindFirstChild(slotname)
	if piece == nil or piece.ClassName ~= "ModuleScript" then
		local okmake, made = pcall(function()
			local module = Instance.new("ModuleScript")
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

bi.addfunc("loadstring", function(source, chunkname)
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

	local folder = gethost()
	if folder == nil then
		return nil, "the compile host is unavailable"
	end

	chunkcounter += 1
	local slotindex = ((chunkcounter - 1) % 16) + 1
	local piece = getloadslot(folder, slotindex)
	if piece == nil then
		return nil, "the compile host is unavailable"
	end

	local path = "/chunk?c=" .. piece.Name .. "&n=" .. bi.urlEncode("=" .. display)
	local body, code = bi.httpPost(path, source, 8)
	if code == 200 then
		local ok, chunk = pcall(bi.rawrequire, bi.unwrap(piece))
		if ok and typefn(chunk) == "function" then
			return wrapchunk(chunk, chunkname, source)
		end
		return nil, tostring(chunk)
	end
	return nil, body or ("the compile service failed: " .. tostring(code))
end)

wrapper = rawget(bi.store, "loadstring")

local function iscclosure(fn)
	assert(type(fn) == "function", "expected function")
	local ok, firstline = pcall(debug.info, fn, "l")
	return ok and firstline == -1
end

local function islclosure(fn)
	assert(type(fn) == "function", "expected function")
	local ok, firstline = pcall(debug.info, fn, "l")
	return ok and firstline ~= -1
end

bi.addfunc("iscclosure", iscclosure)
bi.addfunc("islclosure", islclosure)

bi.addfunc("require", function(target)
	return bi.callprotected(bi.rawrequire, target)
end)
