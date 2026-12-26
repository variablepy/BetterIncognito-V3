local coregui = bi.rawgame:GetService("CoreGui")
local corepackages = bi.rawgame:FindService("CorePackages")

local function is_core(inst)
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
	hui = Instance.new("Folder")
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

local real_instance = rawget(bi.realenv, "Instance") or Instance
if type(real_instance) == "table" and type(real_instance.new) == "function" then
	local real_new = real_instance.new
	local real_from_existing = real_instance.fromExisting
	local wrapped_instance = {}
	for k, v in pairs(real_instance) do
		wrapped_instance[k] = v
	end
	wrapped_instance.new = function(class_name, parent)
		local obj = real_new(class_name, parent)
		if obj ~= nil and parent == nil then
			nil_reg[obj] = true
		end
		return obj
	end
	if type(real_from_existing) == "function" then
		wrapped_instance.fromExisting = function(existing)
			local obj = real_from_existing(existing)
			if obj ~= nil and obj.Parent == nil then
				nil_reg[obj] = true
			end
			return obj
		end
	end
	bi.addfunc("Instance", table.freeze(wrapped_instance))
end

bi.addfunc("getinstances", function()
	local out = { bi.rawgame }
	local idx = 2
	local seen = { [bi.rawgame] = true }
	for _, inst in ipairs(bi.rawgame:GetDescendants()) do
		seen[inst] = true
		out[idx] = inst
		idx = idx + 1
	end
	for inst in pairs(nil_reg) do
		if not seen[inst] then
			out[idx] = inst
			idx = idx + 1
		end
	end
	return out
end)

bi.addfunc("getnilinstances", function()
	local out = {}
	local idx = 1
	for inst in pairs(nil_reg) do
		local ok, parent = pcall(function() return inst.Parent end)
		if ok and parent == nil then
			out[idx] = inst
			idx = idx + 1
		end
	end
	return out
end)

bi.addfunc("getscripts", function(includeCore)
	local out = {}
	local idx = 1
	for _, inst in ipairs(bi.getfunc("getinstances")()) do
		if (inst:IsA("LocalScript") or inst:IsA("ModuleScript")) and (includeCore == true or not is_core(inst)) then
			out[idx] = inst
			idx = idx + 1
		end
	end
	return out
end)

bi.addfunc("getmodules", function(includeCore)
	local out = {}
	local idx = 1
	for _, inst in ipairs(bi.getfunc("getinstances")()) do
		if inst:IsA("ModuleScript") and (includeCore == true or not is_core(inst)) then
			out[idx] = inst
			idx = idx + 1
		end
	end
	return out
end)

bi.addfunc("gethui", function()
	return hui
end)
