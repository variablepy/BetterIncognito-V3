local function dropmark(tag)
	local hosts = { game:GetService("CoreGui"), game:GetService("Workspace") }
	for index = 1, #hosts do
		local host = hosts[index]
		if host then
			local ok = pcall(function()
				for _, child in ipairs(host:GetChildren()) do
					local name = child.Name
					if type(name) == "string" and string.sub(name, 1, 7) == "bi_mrk" then
						child:Destroy()
					end
				end
				local mark = Instance.new("StringValue")
				mark.Name = "bi_mrk_" .. tag
				mark.Parent = host
			end)
			if ok then
				return true
			end
		end
	end
	return false
end

dropmark(TAGVALUE)
