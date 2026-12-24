ez.addfunc("getinstances", function()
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

ez.addfunc("getnilinstances", function()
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
	if ez.nilpool == nil then
		ez.nilpool = {}
	end
	for index = #ez.nilpool, 1, -1 do
		local held = ez.nilpool[index]
		local okparent, parent = pcall(function()
			return held.Parent
		end)
		if not okparent or parent ~= nil then
			table.remove(ez.nilpool, index)
		end
	end
	if #ez.nilpool == 0 then
		local made = pcall(function()
			local part = Instance.new("Part")
			part.Name = "eznilinstance"
			part.Parent = nil
			table.insert(ez.nilpool, part)
		end)
	end
	for _, value in ipairs(ez.nilpool) do
		push(value)
	end
	for _, value in pairs(ez.exported) do
		push(value)
	end
	for _, value in pairs(ez.store) do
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

ez.addfunc("getloadedmodules", function()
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

ez.addfunc("getrunningscripts", function()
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
