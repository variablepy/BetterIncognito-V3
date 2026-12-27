local coregui = bi.rawgame:GetService("CoreGui")
local corepackages = bi.rawgame:FindService("CorePackages")
local real_instance = rawget(bi.realenv, "Instance") or Instance
local native_new = real_instance.new

local function is_core(inst)
	inst = bi.unwrap(inst)
	if inst:IsDescendantOf(coregui) then
		return true
	end
	if corepackages ~= nil and inst:IsDescendantOf(corepackages) then
		return true
	end
	return false
end

local hui = coregui:FindFirstChild("\0bi_hui")
if hui == nil then
	hui = native_new("Folder")
	hui.Name = "\0bi_hui"
	hui.Parent = coregui:FindFirstChild("RobloxGui") or coregui
end

local nil_reg = setmetatable({}, { __mode = "k" })

bi.rawgame.DescendantRemoving:Connect(function(inst)
	nil_reg[inst] = true
end)

bi.rawgame.DescendantAdded:Connect(function(inst)
	nil_reg[inst] = nil
end)

local function nilsnapshot()
	local out = {}
	for inst in pairs(nil_reg) do
		out[#out + 1] = inst
	end
	return out
end

if type(real_instance) == "table" and type(real_instance.new) == "function" then
	local real_new = real_instance.new
	local real_from_existing = real_instance.fromExisting
	local wrapped_instance = {}
	for k, v in pairs(real_instance) do
		if type(v) == "function" then
			local original = v
			wrapped_instance[k] = function(...)
				return bi.callprotected(original, ...)
			end
		else
			wrapped_instance[k] = bi.protect(v)
		end
	end
	wrapped_instance.new = function(class_name, parent)
		local obj = real_new(class_name, bi.unwrap(parent))
		if obj ~= nil and parent == nil then
			nil_reg[obj] = true
		end
		return bi.protect(obj)
	end
	if type(real_from_existing) == "function" then
		wrapped_instance.fromExisting = function(existing)
			local obj = real_from_existing(bi.unwrap(existing))
			if obj ~= nil and obj.Parent == nil then
				nil_reg[obj] = true
			end
			return bi.protect(obj)
		end
	end
	bi.addfunc("Instance", table.freeze(wrapped_instance))
end

bi.addfunc("getinstances", function()
	local descendants = bi.rawgame:GetDescendants()
	local unparented = nilsnapshot()
	local out = descendants
	local idx = 1
	local count = #descendants
	local pending = {}
	local checkpoint = bi.workbudget()
	for _, inst in ipairs(unparented) do
		checkpoint()
		pending[inst] = true
	end
	for index = 1, count do
		checkpoint()
		local inst = descendants[index]
		if pending[inst] then
			pending[inst] = nil
		end
		local proxy = bi.enumeratedinstance(inst)
		if proxy ~= nil then
			out[idx] = proxy
			idx = idx + 1
		end
	end
	for index = idx, count do
		checkpoint()
		out[index] = nil
	end
	for _, inst in ipairs(unparented) do
		checkpoint()
		if pending[inst] then
			pending[inst] = nil
			local proxy = bi.enumeratedinstance(inst)
			if proxy ~= nil then
				out[idx] = proxy
				idx = idx + 1
			end
		end
	end
	return out
end)

bi.addfunc("getnilinstances", function()
	local out = {}
	local idx = 1
	local unparented = nilsnapshot()
	local checkpoint = bi.workbudget()
	for _, inst in ipairs(unparented) do
		checkpoint()
		local ok, parent = pcall(function() return inst.Parent end)
		if ok and parent == nil and not bi.isdatamodel(inst) then
			out[idx] = bi.protect(inst)
			idx = idx + 1
		end
	end
	return out
end)

local function collectscripts(includeCore, modulesOnly)
	local out = {}
	local seen = {}
	local descendants = bi.rawgame:GetDescendants()
	local unparented = nilsnapshot()
	local checkpoint = bi.workbudget()
	local function include(inst)
		checkpoint()
		if seen[inst] then
			return
		end
		local class = inst.ClassName
		if (class == "ModuleScript" or (not modulesOnly
			and (class == "LocalScript" or (class == "Script" and inst.RunContext == Enum.RunContext.Client))))
			and (includeCore == true or not is_core(inst)) then
			seen[inst] = true
			out[#out + 1] = inst
		end
	end
	for _, inst in ipairs(descendants) do
		include(inst)
	end
	for _, inst in ipairs(unparented) do
		include(inst)
	end
	return out
end

local function protectscripts(scripts)
	local checkpoint = bi.workbudget()
	for index, inst in ipairs(scripts) do
		checkpoint()
		scripts[index] = bi.protect(inst)
	end
	return scripts
end

bi.addfunc("getscripts", function(includeCore)
	return protectscripts(collectscripts(includeCore, false))
end)

bi.addfunc("getmodules", function(includeCore)
	return protectscripts(collectscripts(includeCore, true))
end)

local function staterefholder(prefix)
	local host = coregui:FindFirstChild("bihost")
	if host == nil then
		local ok, made = pcall(function()
			local folder = native_new("Folder")
			folder.Name = "bihost"
			folder.Parent = coregui
			return folder
		end)
		if ok then
			host = made
		end
	end
	if host == nil then
		return nil
	end
	bi.scriptstatecounter = (bi.scriptstatecounter or 0) + 1
	local name = prefix .. "_" .. tostring(bi.scriptstatecounter)
	local ok, folder = pcall(function()
		local made = native_new("Folder")
		made.Name = name
		made.Parent = host
		return made
	end)
	if not ok or folder == nil then
		return nil
	end
	return folder, name
end

local clickpending = {}

local function clickholder(id)
	local host = coregui:FindFirstChild("bihost")
	if host == nil then
		local ok, made = pcall(function()
			local folder = native_new("Folder")
			folder.Name = "bihost"
			folder.Parent = coregui
			return folder
		end)
		if ok then
			host = made
		end
	end
	if host == nil then
		return nil
	end
	local ok, folder = pcall(function()
		local made = native_new("Folder")
		made.Name = id
		made.Parent = host
		return made
	end)
	if not ok or folder == nil then
		return nil
	end
	return folder
end

local function clickcleanup(folder)
	if folder == nil then
		return
	end
	pcall(function()
		for _, child in ipairs(folder:GetChildren()) do
			if child.ClassName == "ObjectValue" then
				child.Value = nil
			end
		end
		folder:Destroy()
	end)
end

bi.addfunc("fireclickdetector", function(detector, distance, event_name)
	assert(typeof(detector) == "Instance" and detector:IsA("ClickDetector"), "fireclickdetector: ClickDetector expected")
	if type(distance) == "string" and event_name == nil then
		event_name, distance = distance, 0
	end
	distance = distance == nil and 0 or distance
	event_name = event_name or "MouseClick"
	assert(type(distance) == "number" and distance == distance and math.abs(distance) < math.huge, "fireclickdetector: finite distance expected")
	assert(type(event_name) == "string", "fireclickdetector: event name expected")

	local names = {
		mouseclick = "MouseClick",
		rightmouseclick = "RightMouseClick",
		mousehoverenter = "MouseHoverEnter",
		mousehoverleave = "MouseHoverLeave",
	}
	event_name = names[event_name:lower()]
	assert(event_name, "fireclickdetector: invalid event name")

	local player = bi.rawgame:GetService("Players").LocalPlayer
	assert(player, "fireclickdetector: LocalPlayer unavailable")

	local id = bi.rawgame:GetService("HttpService"):GenerateGUID(false)
	local folder = clickholder(id)
	if folder == nil then
		error("fireclickdetector: bridge unavailable", 2)
	end
	clickpending[id] = { detector = detector, player = player }

	local prepared, prepareproblem = pcall(function()
		local det = native_new("ObjectValue")
		det.Name = "detector"
		det.Value = bi.unwrap(detector)
		det.Parent = folder
		local ply = native_new("ObjectValue")
		ply.Name = "player"
		ply.Value = bi.unwrap(player)
		ply.Parent = folder
	end)

	local ok = false
	local body = nil
	if prepared then
		ok, body = pcall(
			bi.bridgePost,
			"fireclickdetector",
			{
				id = id,
				distance = string.format("%.9g", distance),
				event = event_name,
			},
			15
		)
	end
	clickpending[id] = nil
	clickcleanup(folder)

	if not prepared then
		error("fireclickdetector: pending ClickDetector reference unavailable (" .. tostring(prepareproblem) .. ")", 2)
	end
	if not ok then
		error(body, 2)
	end
	if body ~= "1" then
		error("fireclickdetector: native call failed", 2)
	end
end, "fire_click_detector")

bi.addfunc("fireproximityprompt", function(prompt)
	assert(typeof(prompt) == "Instance" and prompt:IsA("ProximityPrompt"),
		"invalid argument #1 to 'fireproximityprompt' (ProximityPrompt expected)")

	local id = bi.rawgame:GetService("HttpService"):GenerateGUID(false)
	local folder = clickholder(id)
	if folder == nil then
		error("fireproximityprompt: bridge unavailable", 2)
	end
	clickpending[id] = { prompt = prompt }

	local prepared, prepareproblem = pcall(function()
		local value = native_new("ObjectValue")
		value.Name = "prompt"
		value.Value = bi.unwrap(prompt)
		value.Parent = folder
	end)

	local ok = false
	local body = nil
	if prepared then
		ok, body = pcall(bi.bridgePost, "fireproximityprompt", { id = id }, 15)
	end
	clickpending[id] = nil
	clickcleanup(folder)

	if not prepared then
		error("fireproximityprompt: pending ProximityPrompt reference unavailable (" .. tostring(prepareproblem) .. ")", 2)
	end
	if not ok then
		error(body, 2)
	end
	if body ~= "1" then
		error("fireproximityprompt: native call failed", 2)
	end
end)

bi.addfunc("firetouchinterest", function(part1, part2, toggle)
	assert(typeof(part1) == "Instance" and part1:IsA("BasePart"),
		"invalid argument #1 to 'firetouchinterest' (BasePart expected, got " .. typeof(part1) .. ")", 2)
	assert(typeof(part2) == "Instance" and part2:IsA("BasePart"),
		"invalid argument #2 to 'firetouchinterest' (BasePart expected, got " .. typeof(part2) .. ")", 2)
	assert(toggle ~= nil, "missing argument #3 to 'firetouchinterest'", 2)

	local state
	if type(toggle) == "boolean" then
		state = toggle and 1 or 0
	elseif type(toggle) == "number" then
		assert(toggle == 0 or toggle == 1,
			"invalid argument #3 to 'firetouchinterest' (boolean or touch state 0 or 1 expected, got " .. type(toggle) .. ")", 2)
		state = toggle
	else
		error("invalid argument #3 to 'firetouchinterest' (boolean or number expected, got " .. type(toggle) .. ")", 2)
	end

	local first = bi.unwrap(part1)
	local second = bi.unwrap(part2)
	assert(first ~= second, "firetouchinterest requires two different BaseParts", 2)

	local id = bi.rawgame:GetService("HttpService"):GenerateGUID(false)
	local folder = clickholder(id)
	if folder == nil then
		error("firetouchinterest: bridge unavailable", 2)
	end
	clickpending[id] = { part1 = part1, part2 = part2 }

	local prepared, prepareproblem = pcall(function()
		local a = native_new("ObjectValue")
		a.Name = "part1"
		a.Value = first
		a.Parent = folder
		local b = native_new("ObjectValue")
		b.Name = "part2"
		b.Value = second
		b.Parent = folder
	end)

	local ok = false
	local body = nil
	if prepared then
		ok, body = pcall(bi.bridgePost, "firetouchinterest", { id = id, state = state }, 15)
	end
	clickpending[id] = nil
	clickcleanup(folder)

	if not prepared then
		error("firetouchinterest: pending BasePart reference unavailable (" .. tostring(prepareproblem) .. ")", 2)
	end
	if not ok then
		error(body, 2)
	end
	if body ~= "1" then
		error("firetouchinterest: native call failed", 2)
	end
end)

bi.addfunc("compareinstances", function(left, right)
	left = bi.unwrap(left)
	right = bi.unwrap(right)
	assert(typeof(left) == "Instance", "compareinstances: expected first Instance")
	assert(typeof(right) == "Instance", "compareinstances: expected second Instance")
	return left == right
end)

local function collectstates(mode, includeCore, candidates)
	if type(candidates) ~= "table" or #candidates == 0 then
		return {}
	end
	local folder, name = staterefholder("bi_state")
	if folder == nil then
		return {}
	end
	local checkpoint = bi.workbudget()
	for index, inst in ipairs(candidates) do
		checkpoint()
		pcall(function()
			local value = native_new("ObjectValue")
			value.Name = tostring(index)
			value.Value = bi.unwrap(inst)
			value.Parent = folder
		end)
	end
	local body = nil
	pcall(function()
		body = bi.bridge("scriptstate", {
			mode = mode,
			folder = name,
			include_core = includeCore == true,
		}, 15)
	end)
	local out = {}
	if type(body) == "string" and body ~= "" then
		local ok, decoded = pcall(bi.jsonDecode, body)
		if ok and type(decoded) == "table" and type(decoded.indices) == "table" then
			for _, index in ipairs(decoded.indices) do
				checkpoint()
				local inst = candidates[index]
				if inst ~= nil and (includeCore or not is_core(inst)) then
					out[#out + 1] = bi.protect(inst)
				end
			end
		end
	end
	for _, child in ipairs(folder:GetChildren()) do
		checkpoint()
		pcall(function()
			child.Value = nil
		end)
	end
	pcall(function()
		folder:Destroy()
	end)
	return out
end

bi.addfunc("getloadedmodules", function(includeCore)
	local wantcore = includeCore == true
	local candidates = collectscripts(wantcore, true)
	return collectstates("loaded", wantcore, candidates)
end)

bi.addfunc("getrunningscripts", function(includeCore)
	local wantcore = includeCore == true
	local candidates = collectscripts(wantcore, false)
	return collectstates("running", wantcore, candidates)
end)

bi.addfunc("gethui", function()
	return bi.protect(hui)
end, "get_hidden_gui")

if script ~= nil then
	bi.addfunc("script", bi.protect(script))
end
