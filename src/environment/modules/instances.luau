do
local real_instance = rawget(env.realenv, "Instance") or Instance
local native_new = real_instance.new
local pcallfn = pcall
local typefn = type
local typeoffn = typeof
local ipairsfn = ipairs
local pairsfn = pairs
local assertfn = assert
local errorfn = error
local tostringfn = tostring
local sformat = string.format
local slower = string.lower
local mabs = math.abs
local mhuge = math.huge
local tfreeze = table.freeze
local coregui = env.rs.CoreGui
local httpservice = env.rs.HttpService
local players = env.rs.Players

local corepackages = nil
local corepackageschecked = false

local function is_core(inst)
	inst = env.unwrap(inst)
	if inst:IsDescendantOf(coregui) then
		return true
	end
	if not corepackageschecked then
		corepackageschecked = true
		corepackages = env.rs.find("CorePackages")
	end
	return corepackages ~= nil and inst:IsDescendantOf(corepackages)
end

local hui = coregui:FindFirstChild("\0bi_hui")
if hui == nil then
	hui = native_new("Folder")
	hui.Name = "\0bi_hui"
	hui.Parent = coregui:FindFirstChild("RobloxGui") or coregui
end

local nil_reg = setmetatable({}, { __mode = "k" })

env.rawgame.DescendantRemoving:Connect(function(inst)
	nil_reg[inst] = true
end)

env.rawgame.DescendantAdded:Connect(function(inst)
	nil_reg[inst] = nil
end)

local function nilsnapshot()
	local out = {}
	for inst in pairsfn(nil_reg) do
		out[#out + 1] = inst
	end
	return out
end

if typefn(real_instance) == "table" and typefn(real_instance.new) == "function" then
	local real_new = real_instance.new
	local real_from_existing = real_instance.fromExisting
	local wrapped_instance = {}
	for k, v in pairsfn(real_instance) do
		if typefn(v) == "function" then
			local original = v
			wrapped_instance[k] = function(...)
				return env.callprotected(original, ...)
			end
		else
			wrapped_instance[k] = env.protect(v)
		end
	end
	wrapped_instance.new = function(class_name, parent)
		local obj = real_new(class_name, env.unwrap(parent))
		if obj ~= nil and parent == nil then
			nil_reg[obj] = true
		end
		return env.protect(obj)
	end
	if typefn(real_from_existing) == "function" then
		wrapped_instance.fromExisting = function(existing)
			local obj = real_from_existing(env.unwrap(existing))
			if obj ~= nil and obj.Parent == nil then
				nil_reg[obj] = true
			end
			return env.protect(obj)
		end
	end
	env.register("Instance", tfreeze(wrapped_instance))
end

env.register("getinstances", function()
	local descendants = env.rawgame:GetDescendants()
	local unparented = nilsnapshot()
	local out = descendants
	local idx = 1
	local count = #descendants
	local pending = {}
	local checkpoint = env.workbudget()
	for _, inst in ipairsfn(unparented) do
		checkpoint()
		pending[inst] = true
	end
	for index = 1, count do
		checkpoint()
		local inst = descendants[index]
		if pending[inst] then
			pending[inst] = nil
		end
		local proxy = env.enumeratedinstance(inst)
		if proxy ~= nil then
			out[idx] = proxy
			idx = idx + 1
		end
	end
	for index = idx, count do
		checkpoint()
		out[index] = nil
	end
	for _, inst in ipairsfn(unparented) do
		checkpoint()
		if pending[inst] then
			pending[inst] = nil
			local proxy = env.enumeratedinstance(inst)
			if proxy ~= nil then
				out[idx] = proxy
				idx = idx + 1
			end
		end
	end
	return out
end)

env.register("getnilinstances", function()
	local out = {}
	local idx = 1
	local unparented = nilsnapshot()
	local checkpoint = env.workbudget()
	for _, inst in ipairsfn(unparented) do
		checkpoint()
		local ok, parent = pcallfn(function() return inst.Parent end)
		if ok and parent == nil and not env.isdatamodel(inst) then
			out[idx] = env.protect(inst)
			idx = idx + 1
		end
	end
	return out
end)

local function collectscripts(includeCore, modulesOnly)
	local out = {}
	local seen = {}
	local descendants = env.rawgame:GetDescendants()
	local unparented = nilsnapshot()
	local checkpoint = env.workbudget()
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
	for _, inst in ipairsfn(descendants) do
		include(inst)
	end
	for _, inst in ipairsfn(unparented) do
		include(inst)
	end
	return out
end

local function protectscripts(scripts)
	local checkpoint = env.workbudget()
	for index, inst in ipairsfn(scripts) do
		checkpoint()
		scripts[index] = env.protect(inst)
	end
	return scripts
end

env.register("getscripts", function(includeCore)
	return protectscripts(collectscripts(includeCore, false))
end)

env.register("getmodules", function(includeCore)
	return protectscripts(collectscripts(includeCore, true))
end)

local function makefolder(parent, name)
	local ok, folder = pcallfn(function()
		local made = native_new("Folder")
		made.Name = name
		made.Parent = parent
		return made
	end)
	if not ok then
		return nil
	end
	return folder
end

local function staterefholder(prefix)
	local host = env.hostfolder()
	if host == nil then
		return nil
	end
	env.scriptstatecounter = (env.scriptstatecounter or 0) + 1
	local name = prefix .. "_" .. tostringfn(env.scriptstatecounter)
	local folder = makefolder(host, name)
	if folder == nil then
		return nil
	end
	return folder, name
end

local function clickholder(id)
	local host = env.hostfolder()
	if host == nil then
		return nil
	end
	return makefolder(host, id)
end

local function clickcleanup(folder)
	if folder == nil then
		return
	end
	pcallfn(function()
		for _, child in ipairsfn(folder:GetChildren()) do
			if child.ClassName == "ObjectValue" then
				child.Value = nil
			end
		end
		folder:Destroy()
	end)
end

local clickevents = {
	mouseclick = "MouseClick",
	rightmouseclick = "RightMouseClick",
	mousehoverenter = "MouseHoverEnter",
	mousehoverleave = "MouseHoverLeave",
}

env.register("fireclickdetector", function(detector, distance, event_name)
	assertfn(typeoffn(detector) == "Instance" and detector:IsA("ClickDetector"), "fireclickdetector: ClickDetector expected")
	if typefn(distance) == "string" and event_name == nil then
		event_name, distance = distance, 0
	end
	distance = distance == nil and 0 or distance
	event_name = event_name or "MouseClick"
	assertfn(typefn(distance) == "number" and distance == distance and mabs(distance) < mhuge, "fireclickdetector: finite distance expected")
	assertfn(typefn(event_name) == "string", "fireclickdetector: event name expected")

	event_name = clickevents[slower(event_name)]
	assertfn(event_name, "fireclickdetector: invalid event name")

	local player = players.LocalPlayer
	assertfn(player, "fireclickdetector: LocalPlayer unavailable")

	local id = httpservice:GenerateGUID(false)
	local folder = clickholder(id)
	if folder == nil then
		errorfn("fireclickdetector: bridge unavailable", 2)
	end

	local prepared, prepareproblem = pcallfn(function()
		local det = native_new("ObjectValue")
		det.Name = "detector"
		det.Value = env.unwrap(detector)
		det.Parent = folder
		local ply = native_new("ObjectValue")
		ply.Name = "player"
		ply.Value = env.unwrap(player)
		ply.Parent = folder
	end)

	local ok = false
	local body = nil
	if prepared then
		ok, body = pcallfn(
			env.bridgePost,
			"fireclickdetector",
			{
				id = id,
				distance = sformat("%.9g", distance),
				event = event_name,
			},
			60
		)
	end
	clickcleanup(folder)

	if not prepared then
		errorfn("fireclickdetector: pending ClickDetector reference unavailable (" .. tostringfn(prepareproblem) .. ")", 2)
	end
	if not ok then
		errorfn(body, 2)
	end
	if body ~= "1" then
		errorfn("fireclickdetector: native call failed", 2)
	end
end, "fire_click_detector")

env.register("fireproximityprompt", function(prompt)
	assertfn(typeoffn(prompt) == "Instance" and prompt:IsA("ProximityPrompt"),
		"invalid argument #1 to 'fireproximityprompt' (ProximityPrompt expected)")

	local id = httpservice:GenerateGUID(false)
	local folder = clickholder(id)
	if folder == nil then
		errorfn("fireproximityprompt: bridge unavailable", 2)
	end

	local prepared, prepareproblem = pcallfn(function()
		local value = native_new("ObjectValue")
		value.Name = "prompt"
		value.Value = env.unwrap(prompt)
		value.Parent = folder
	end)

	local ok = false
	local body = nil
	if prepared then
		ok, body = pcallfn(env.bridgePost, "fireproximityprompt", { id = id }, 60)
	end
	clickcleanup(folder)

	if not prepared then
		errorfn("fireproximityprompt: pending ProximityPrompt reference unavailable (" .. tostringfn(prepareproblem) .. ")", 2)
	end
	if not ok then
		errorfn(body, 2)
	end
	if body ~= "1" then
		errorfn("fireproximityprompt: native call failed", 2)
	end
end)

env.register("firetouchinterest", function(part1, part2, toggle)
	assertfn(typeoffn(part1) == "Instance" and part1:IsA("BasePart"),
		"invalid argument #1 to 'firetouchinterest' (BasePart expected, got " .. typeoffn(part1) .. ")", 2)
	assertfn(typeoffn(part2) == "Instance" and part2:IsA("BasePart"),
		"invalid argument #2 to 'firetouchinterest' (BasePart expected, got " .. typeoffn(part2) .. ")", 2)
	assertfn(toggle ~= nil, "missing argument #3 to 'firetouchinterest'", 2)

	local state
	if typefn(toggle) == "boolean" then
		state = toggle and 1 or 0
	elseif typefn(toggle) == "number" then
		assertfn(toggle == 0 or toggle == 1,
			"invalid argument #3 to 'firetouchinterest' (boolean or touch state 0 or 1 expected, got " .. typefn(toggle) .. ")", 2)
		state = toggle
	else
		errorfn("invalid argument #3 to 'firetouchinterest' (boolean or number expected, got " .. typefn(toggle) .. ")", 2)
	end

	local first = env.unwrap(part1)
	local second = env.unwrap(part2)
	assertfn(first ~= second, "firetouchinterest requires two different BaseParts", 2)

	local id = httpservice:GenerateGUID(false)
	local folder = clickholder(id)
	if folder == nil then
		errorfn("firetouchinterest: bridge unavailable", 2)
	end

	local prepared, prepareproblem = pcallfn(function()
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
		ok, body = pcallfn(env.bridgePost, "firetouchinterest", { id = id, state = state }, 60)
	end
	clickcleanup(folder)

	if not prepared then
		errorfn("firetouchinterest: pending BasePart reference unavailable (" .. tostringfn(prepareproblem) .. ")", 2)
	end
	if not ok then
		errorfn(body, 2)
	end
	if body ~= "1" then
		errorfn("firetouchinterest: native call failed", 2)
	end
end)

env.register("compareinstances", function(left, right)
	left = env.unwrap(left)
	right = env.unwrap(right)
	assertfn(typeoffn(left) == "Instance", "compareinstances: expected first Instance")
	assertfn(typeoffn(right) == "Instance", "compareinstances: expected second Instance")
	return left == right
end)

local function collectstates(mode, includeCore, candidates)
	if typefn(candidates) ~= "table" or #candidates == 0 then
		return {}
	end
	local folder, name = staterefholder("bi_state")
	if folder == nil then
		return {}
	end
	local checkpoint = env.workbudget()
	for index, inst in ipairsfn(candidates) do
		checkpoint()
		pcallfn(function()
			local value = native_new("ObjectValue")
			value.Name = tostringfn(index)
			value.Value = env.unwrap(inst)
			value.Parent = folder
		end)
	end
	local body = nil
	pcallfn(function()
		body = env.bridgePost("scriptstate", {
			mode = mode,
			folder = name,
			include_core = includeCore == true,
		}, 60)
	end)
	local out = {}
	if typefn(body) == "string" and body ~= "" then
		local ok, decoded = pcallfn(env.jsonDecode, body)
		if ok and typefn(decoded) == "table" and typefn(decoded.indices) == "table" then
			for _, index in ipairsfn(decoded.indices) do
				checkpoint()
				local inst = candidates[index]
				if inst ~= nil and (includeCore or not is_core(inst)) then
					out[#out + 1] = env.protect(inst)
				end
			end
		end
	end
	for _, child in ipairsfn(folder:GetChildren()) do
		checkpoint()
		pcallfn(function()
			child.Value = nil
		end)
	end
	pcallfn(function()
		folder:Destroy()
	end)
	return out
end

env.register("getloadedmodules", function(includeCore)
	local wantcore = includeCore == true
	local candidates = collectscripts(wantcore, true)
	return collectstates("loaded", wantcore, candidates)
end)

env.register("getrunningscripts", function(includeCore)
	local wantcore = includeCore == true
	local candidates = collectscripts(wantcore, false)
	return collectstates("running", wantcore, candidates)
end)

env.register("gethui", function()
	return env.protect(hui)
end, "get_hidden_gui")

if script ~= nil then
	env.register("script", env.protect(script))
end
end
