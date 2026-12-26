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

local function adoptenv(chunk)
	if type(chunk) == "function" then
		-- Native loaders and rawrequire return the actual compiled closure.
		-- unwrap adapts ordinary functions as callbacks, so using it here would
		-- set the environment on a different function and leave this one native.
		local ok, problem = pcall(setfenv, chunk, bi.realenv)
		if not ok then
			return nil, "failed to set compiled function environment: " .. tostring(problem)
		end
	end
	return chunk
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
	if type(source) ~= "string" then
		return nil, "invalid argument #1 to 'loadstring' (string expected)"
	end
	if source == "" then
		return adoptenv(function() end)
	end

	local loader = nativeload()
	if loader ~= nil then
		local ok, chunk, message = pcall(loader, source, chunkname)
		if ok and type(chunk) == "function" then
			return adoptenv(chunk)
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

	local path = "/chunk?c=" .. piece.Name .. "&n=" .. bi.urlEncode(chunkname or "")
	local body, code = bi.httpPost(path, source, 8)
	if code == 200 then
		local ok, chunk = pcall(bi.rawrequire, bi.unwrap(piece))
		if ok and type(chunk) == "function" then
			return adoptenv(chunk)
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
