do
local prefix = "exec_mark_"
local prefixLength = #prefix
local hosts = { env.rs.CoreGui, env.rs.Workspace }
local sub = string.sub
local pcallfn = pcall
local typefn = type
local newinstance = env.rawnewinstance or Instance.new

for index = 1, #hosts do
	local host = hosts[index]
	if host ~= nil then
		pcallfn(function()
			for _, child in ipairs(host:GetChildren()) do
				local name = child.Name
				if typefn(name) == "string" and sub(name, 1, prefixLength) == prefix then
					pcallfn(function()
						child:Destroy()
					end)
				end
			end
		end)
	end
end

for index = 1, #hosts do
	local host = hosts[index]
	if host ~= nil then
		local ok = pcallfn(function()
			local mark = newinstance("StringValue")
			mark.Name = prefix .. TAGVALUE
			mark.Parent = host
		end)
		if ok then
			break
		end
	end
end
end
