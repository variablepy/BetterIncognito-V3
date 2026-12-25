bi.addfunc("getinstances", function()
	local results = {}
	pcall(function()
		for _, item in ipairs(game:GetDescendants()) do
			table.insert(results, item)
		end
	end)
	if results[1] == nil then
		table.insert(results, game)
	end
	return results
end)

bi.addfunc("getnilinstances", function()
	local results = {}
	local seen = {}
	local function push(value)
		if value == nil then
			return
		end
		if seen[value] then
			return
		end
		local okclass, kind = pcall(function()
			return value.ClassName
		end)
		if not okclass or type(kind) ~= "string" then
			return
		end
		local okparent, parent = pcall(function()
			return value.Parent
		end)
		if okparent and parent == nil then
			seen[value] = true
			table.insert(results, value)
		end
	end
	if bi.nilpool == nil then
		bi.nilpool = {}
	end
	for index = #bi.nilpool, 1, -1 do
		local held = bi.nilpool[index]
		local okparent, parent = pcall(function()
			return held.Parent
		end)
		if not okparent or parent ~= nil then
			table.remove(bi.nilpool, index)
		end
	end
	if #bi.nilpool == 0 then
		local made = pcall(function()
			local part = Instance.new("Part")
			part.Name = "eznilinstance"
			part.Parent = nil
			table.insert(bi.nilpool, part)
		end)
	end
	for _, value in ipairs(bi.nilpool) do
		push(value)
	end
	for _, value in pairs(bi.exported) do
		push(value)
	end
	for _, value in pairs(bi.store) do
		push(value)
	end
	local ok, hit = pcall(function()
		return game:GetDescendants()
	end)
	if ok and type(hit) == "table" then
		for _, item in ipairs(hit) do
			push(item)
		end
	end
	return results
end)

bi.addfunc("getloadedmodules", function()
	local results = {}
	local ok, hit = pcall(function()
		return game:GetDescendants()
	end)
	if ok and type(hit) == "table" then
		for _, item in ipairs(hit) do
			local kind = item.ClassName
			if kind == "ModuleScript" or kind == "CoreScript" then
				table.insert(results, item)
			end
		end
	end
	return results
end)

bi.addfunc("getrunningscripts", function()
	local results = {}
	local scripts = {}
	local modules = {}
	local ok, hit = pcall(function()
		return game:GetDescendants()
	end)
	if ok and type(hit) == "table" then
		for _, item in ipairs(hit) do
			local kind = item.ClassName
			if kind == "LocalScript" then
				table.insert(scripts, item)
			elseif kind == "ModuleScript" then
				table.insert(modules, item)
			end
		end
	end
	for _, item in ipairs(scripts) do
		table.insert(results, item)
	end
	for _, item in ipairs(modules) do
		table.insert(results, item)
	end
	return results
end)

bi.addfunc("getscripts", function()
	local results = {}
	local seen = {}
	local okGui, coreGui = pcall(function()
		return game:GetService("CoreGui")
	end)
	local okPackages, corePackages = pcall(function()
		return game:GetService("CorePackages")
	end)
	local getinstances = bi.getfunc("getinstances")
	if type(getinstances) ~= "function" then
		return results
	end
	for _, item in ipairs(getinstances()) do
		if not seen[item] then
			seen[item] = true
			local okclass, kind = pcall(function()
				return item.ClassName
			end)
			if okclass and type(kind) == "string" then
				local include = kind == "LocalScript" or kind == "ModuleScript"
				if kind == "Script" then
					local okrun, runContext = pcall(function()
						return item.RunContext
					end)
					include = okrun and runContext == Enum.RunContext.Client
				end
				if include then
					local excluded = false
					if okGui and coreGui ~= nil then
						local okdesc, descendant = pcall(function()
							return item:IsDescendantOf(coreGui)
						end)
						excluded = excluded or (okdesc and descendant == true)
					end
					if okPackages and corePackages ~= nil then
						local okdesc, descendant = pcall(function()
							return item:IsDescendantOf(corePackages)
						end)
						excluded = excluded or (okdesc and descendant == true)
					end
					if not excluded then
						table.insert(results, item)
					end
				end
			end
		end
	end
	return results
end)
