local function encodevalue(value)
	return bi.rawgame:GetService("HttpService"):JSONEncode(value)
end

local function bridgecall(operation, payload)
	local body, code = bi.httpPost("/fs/" .. operation, payload)
	if body == nil then
		return nil, code or "the bridge did not answer in time"
	end
	if code ~= 200 then
		return nil, body ~= "" and body or ("the bridge returned " .. tostring(code))
	end
	return body
end

bi.addfunc("rconsolecreate", function()
	local body, problem = bridgecall("rconsolecreate", "{}")
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsoledestroy", function()
	local body, problem = bridgecall("rconsoledestroy", "{}")
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsoleshow", function()
	local body, problem = bridgecall("rconsoleshow", "{}")
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsolehidden", function()
	local body, problem = bridgecall("rconsolehidden", "{}")
	if body == nil then
		error(problem, 2)
	end
	return body == "true"
end)

bi.addfunc("rconsoleprint", function(text)
	assert(type(text) == "string", "rconsoleprint: expected string")
	local body, problem = bridgecall("rconsoleprint", encodevalue({ text = text }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsoleinfo", function(text)
	assert(type(text) == "string", "rconsoleinfo: expected string")
	local body, problem = bridgecall("rconsoleinfo", encodevalue({ text = text }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsolewarn", function(text)
	assert(type(text) == "string", "rconsolewarn: expected string")
	local body, problem = bridgecall("rconsolewarn", encodevalue({ text = text }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsoleerr", function(text)
	assert(type(text) == "string", "rconsoleerr: expected string")
	local body, problem = bridgecall("rconsoleerr", encodevalue({ text = text }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsolesettitle", function(title)
	assert(type(title) == "string", "rconsolesettitle: expected string")
	local body, problem = bridgecall("rconsolesettitle", encodevalue({ title = title }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("rconsoleclear", function()
	local body, problem = bridgecall("rconsoleclear", "{}")
	if body == nil then
		error(problem, 2)
	end
end)