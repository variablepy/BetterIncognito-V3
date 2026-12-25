local reason = "the bridge is not reachable"

local function call(operation, payload)
	local body, code = bi.httpPost("/fs/" .. operation, payload)
	if body == nil then
		return nil, code or "the bridge did not answer in time"
	end
	if code == 403 then
		return nil, body ~= "" and body or "the filesystem rejected the call"
	end
	if code ~= 200 then
		return nil, body ~= "" and body or ("the bridge returned " .. tostring(code))
	end
	return body
end

local function required(path)
	return bi.rawgame:GetService("HttpService"):JSONEncode({ path = path })
end

bi.addfunc("readfile", function(path)
	local body, problem = call("readfile", required(path))
	if body == nil then
		error(problem, 2)
	end
	return body
end)

bi.addfunc("writefile", function(path, data)
	local body, problem = call("writefile", bi.rawgame:GetService("HttpService"):JSONEncode({ path = path, data = data }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("appendfile", function(path, data)
	local body, problem = call("appendfile", bi.rawgame:GetService("HttpService"):JSONEncode({ path = path, data = data }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("isfile", function(path)
	local body = call("isfile", required(path))
	return body == "true"
end)

bi.addfunc("isfolder", function(path)
	local body = call("isfolder", required(path))
	return body == "true"
end)

bi.addfunc("makefolder", function(path)
	local body, problem = call("makefolder", required(path))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("delfile", function(path)
	local body, problem = call("delfile", required(path))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("delfolder", function(path)
	local body, problem = call("delfolder", required(path))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("listfiles", function(path)
	local body = call("listfiles", required(path))
	if body == nil or body == "" then
		return {}
	end
	return bi.split(body, "[^\n]+")
end)

bi.addfunc("getcustomasset", function(path)
	local body, problem = call("getcustomasset", required(path))
	if body == nil then
		error(problem, 2)
	end
	return body
end)

bi.addfunc("loadfile", function(path)
	local source = bi.getfunc("readfile")(path)
	if type(source) ~= "string" then
		return nil, "loadfile could not read " .. tostring(path)
	end
	local chunk, problem = bi.getfunc("loadstring")(source, "=" .. tostring(path))
	if type(chunk) ~= "function" then
		return nil, problem or ("loadfile could not compile " .. tostring(path))
	end
	return chunk
end)
