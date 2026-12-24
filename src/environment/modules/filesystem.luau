local reason = "the bridge is not reachable"

local function call(operation, payload)
	local http = nil
	local okhttp, service = pcall(function()
		return game:GetService("HttpService")
	end)
	if not okhttp or service == nil then
		return nil, reason
	end
	http = service

	local answer = nil
	local dispatched = pcall(function()
		http:RequestInternal({
			Url = ez.bridgeurl .. "/fs/" .. operation,
			Method = "POST",
			Body = payload,
			Headers = { ["Content-Type"] = "text/plain" },
		}):Start(function(success, response)
			if success and response ~= nil then
				answer = { ok = true, body = response.Body, code = response.StatusCode }
			else
				answer = { ok = false, body = "", code = 0 }
			end
		end)
	end)
	if not dispatched then
		return nil, "the bridge request could not be dispatched"
	end

	local waited = 0
	while answer == nil and waited < 300 do
		task.wait(0.02)
		waited = waited + 1
	end
	if answer == nil then
		return nil, "the bridge did not answer in time"
	end
	if not answer.ok then
		return nil, "the bridge is not listening"
	end
	if answer.code == 403 then
		return nil, answer.body ~= "" and answer.body or "the filesystem rejected the call"
	end
	if answer.code ~= 200 then
		return nil, answer.body ~= "" and answer.body or ("the bridge returned " .. tostring(answer.code))
	end
	return answer.body
end

local function required(path)
	return ez.jsonobject({ "path", path })
end

ez.addfunc("readfile", function(path)
	local body, problem = call("readfile", required(path))
	if body == nil then
		error(problem, 2)
	end
	return body
end)

ez.addfunc("writefile", function(path, data)
	local body, problem = call("writefile", ez.jsonobject({ "path", path, "data", data }))
	if body == nil then
		error(problem, 2)
	end
end)

ez.addfunc("appendfile", function(path, data)
	local body, problem = call("appendfile", ez.jsonobject({ "path", path, "data", data }))
	if body == nil then
		error(problem, 2)
	end
end)

ez.addfunc("isfile", function(path)
	local body = call("isfile", required(path))
	return body == "true"
end)

ez.addfunc("isfolder", function(path)
	local body = call("isfolder", required(path))
	return body == "true"
end)

ez.addfunc("makefolder", function(path)
	local body, problem = call("makefolder", required(path))
	if body == nil then
		error(problem, 2)
	end
end)

ez.addfunc("delfile", function(path)
	local body, problem = call("delfile", required(path))
	if body == nil then
		error(problem, 2)
	end
end)

ez.addfunc("delfolder", function(path)
	local body, problem = call("delfolder", required(path))
	if body == nil then
		error(problem, 2)
	end
end)

ez.addfunc("listfiles", function(path)
	local body = call("listfiles", required(path))
	if body == nil or body == "" then
		return {}
	end
	return ez.split(body, "[^\n]+")
end)

ez.addfunc("getcustomasset", function(path)
	local body, problem = call("getcustomasset", required(path))
	if body == nil then
		error(problem, 2)
	end
	return body
end)

ez.addfunc("loadfile", function(path)
	local source = ez.getfunc("readfile")(path)
	if type(source) ~= "string" then
		return nil, "loadfile could not read " .. tostring(path)
	end
	local chunk, problem = ez.getfunc("loadstring")(source, "=" .. tostring(path))
	if type(chunk) ~= "function" then
		return nil, problem or ("loadfile could not compile " .. tostring(path))
	end
	return chunk
end)
