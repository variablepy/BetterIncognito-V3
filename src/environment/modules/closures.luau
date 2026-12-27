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
local tonumberfn = tonumber
local mathfloor = math.floor
local runningfn = coroutine.running
local nativeinfo = debug.info
bi.nativeinfo = nativeinfo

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

bi.chunkresolve = chunkresolve
bi.chunkrecord = chunkrecord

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

local function remapinfo(fn, options, ...)
	local kind = typefn(fn)
	if kind == "function" then
		options = infooptions(options, 2)
		local record = records[fn]
		local actual = record ~= nil and record.chunk or fn
		local short, line, name, nparams, isvararg = nativeinfo(actual, "slnaf")
		if record ~= nil then
			short = record.source
		end
		return packinfo(options, short, line, name, nparams, isvararg, fn)
	end
	local target_thread = nil
	local level_value = fn
	local option_position = 2
	if kind == "thread" then
		target_thread = fn
		level_value = options
		options = selectfn(1, ...)
		option_position = 3
	end
	local numeric = tonumberfn(level_value)
	if numeric == nil then
		errorfn("function, ProtoProxy or level expected", 2)
	end
	local level = numeric >= 0 and mathfloor(numeric) or -mathfloor(-numeric)
	if level < 0 then
		errorfn("level can't be negative", 2)
	end
	options = infooptions(options, option_position)
	local running = runningfn()
	local same = target_thread == nil or target_thread == running
	if same then
		if level == 0 then
			return packinfo(options, "[C]", -1, "info", 0, true, remapinfo)
		end
		local resolved = chunkresolve(level, 3, nil)
		if resolved == nil then
			return
		end
		local short, line, name, nparams, isvararg = nativeinfo(resolved.native, "slnaf")
		if resolved.record ~= nil then
			short = resolved.record.source
		end
		return packinfo(options, short, line, name, nparams, isvararg, resolved.fn)
	end
	local resolved = chunkresolve(level, 0, target_thread)
	if resolved == nil then
		return
	end
	local short, line, name, nparams, isvararg = nativeinfo(target_thread, resolved.native, "slnaf")
	if resolved.record ~= nil then
		short = resolved.record.source
	end
	return packinfo(options, short, line, name, nparams, isvararg, resolved.fn)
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
			local patch = bi.patchchunk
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

wrapper = rawget(bi.store, "loadstring")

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

bi.addfunc("iscclosure", iscclosure)
bi.addfunc("islclosure", islclosure)

bi.addfunc("require", function(target)
	return bi.callprotected(bi.rawrequire, target)
end)
