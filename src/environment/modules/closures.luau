local originalload = nil

pcall(function()
	originalload = loadstring
end)

local wrapper = nil
local busy = false
local nativedead = false

local slotnames = { "slot", "slot2", "slot3", "slot4" }
local mailboxnames = { "request", "seq", "ack", "index" }
local mailboxclasses = { "StringValue", "IntValue", "IntValue", "IntValue" }

local function adoptenv(chunk)
	if type(chunk) == "function" then
		pcall(setfenv, chunk, bi.realenv)
	end
	return chunk
end

local function nativeload()
	local candidate = rawget(bi.realenv, "loadstring")
	if type(candidate) == "function" and candidate ~= wrapper then
		return candidate
	end
	if type(originalload) == "function" and originalload ~= wrapper then
		return originalload
	end
	return nil
end

local function trynative(source, chunkname)
	if nativedead or busy then
		return nil
	end
	local loader = nativeload()
	if loader == nil then
		nativedead = true
		return nil
	end
	busy = true
	local oknamed, chunk = pcall(loader, source, chunkname)
	if oknamed and type(chunk) == "function" then
		busy = false
		return adoptenv(chunk)
	end
	local okplain, plain = pcall(loader, source)
	busy = false
	if okplain and type(plain) == "function" then
		return adoptenv(plain)
	end
	nativedead = true
	return nil
end

local function coregui()
	local ok, service = pcall(function()
		return game:GetService("CoreGui")
	end)
	if ok then
		return service
	end
	return nil
end

local function host()
	local service = coregui()
	if service == nil then
		return nil
	end
	local ok, found = pcall(function()
		return service:FindFirstChild("bihost")
	end)
	if ok and found ~= nil then
		return found
	end
	local okmake, made = pcall(function()
		local folder = Instance.new("Folder")
		folder.Name = "bihost"
		folder.Parent = service
		return folder
	end)
	if okmake then
		return made
	end
	return nil
end

local function ensure(parentnode, name, class)
	local ok, found = pcall(function()
		return parentnode:FindFirstChild(name)
	end)
	if ok and found ~= nil then
		return found
	end
	local okmake, made = pcall(function()
		local fresh = Instance.new(class)
		fresh.Name = name
		fresh.Parent = parentnode
		return fresh
	end)
	if okmake then
		return made
	end
	return nil
end

local function prepare(folder)
	local nodes = {}
	for order = 1, #mailboxnames do
		local node = ensure(folder, mailboxnames[order], mailboxclasses[order])
		if node == nil then
			return nil, "the compile service could not be prepared"
		end
		nodes[order] = node
	end
	for order = 1, #slotnames do
		if ensure(folder, slotnames[order], "ModuleScript") == nil then
			return nil, "the compile slots could not be prepared"
		end
	end
	return {
		request = nodes[1],
		seq = nodes[2],
		ack = nodes[3],
		index = nodes[4],
	}
end

local function mailchunk(source)
	local folder = host()
	local service, problem = prepare(folder)
	if service == nil then
		return nil, problem
	end
	local wanted = service.seq.Value + 1
	service.request.Value = source
	service.seq.Value = wanted
	local waited = 0
	while service.ack.Value ~= wanted and service.ack.Value ~= -wanted and waited < 600 do
		task.wait(0.01)
		waited = waited + 1
	end
	if service.ack.Value == -wanted then
		return nil, "the source did not compile"
	end
	if service.ack.Value ~= wanted then
		return nil, "the compile service did not answer"
	end
	local name = slotnames[service.index.Value]
	if name == nil then
		return nil, "the compile service did not name a slot"
	end
	local oknode, node = pcall(function()
		return folder:FindFirstChild(name)
	end)
	if not oknode or node == nil then
		return nil, "the compiled slot is missing"
	end
	local ok, chunk = pcall(require, node)
	if ok and type(chunk) == "function" then
		return adoptenv(chunk)
	end
	if ok then
		return nil, "the compiled chunk was not callable"
	end
	return nil, tostring(chunk)
end

bi.addfunc("loadstring", function(source, chunkname)
	if type(source) ~= "string" then
		return nil, "invalid argument #1 to 'loadstring' (string expected)"
	end
	if source == "" then
		return adoptenv(function() end)
	end
	local chunk = trynative(source, chunkname)
	if type(chunk) == "function" then
		return chunk
	end
	local fallback, problem = mailchunk(source)
	if type(fallback) == "function" then
		return fallback
	end
	return nil, problem or "loadstring is not available in this context"
end)

wrapper = rawget(bi.store, "loadstring")
