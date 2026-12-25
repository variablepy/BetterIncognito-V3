bi.addfunc("getloadedmodules", function()
	local results = {}
	local ok, hit = pcall(function()
		return bi.rawgame:GetDescendants()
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
		return bi.rawgame:GetDescendants()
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
