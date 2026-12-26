local reason = "the bridge is not reachable"

local b64chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

local function b64encode(data)
	data = tostring(data or "")
	local out = {}
	local i = 1
	while i <= #data do
		local a = string.byte(data, i) or 0
		local b = string.byte(data, i + 1) or 0
		local c = string.byte(data, i + 2) or 0
		local v = a * 65536 + b * 256 + c
		table.insert(out, string.sub(b64chars, math.floor(v / 262144) % 64 + 1, math.floor(v / 262144) % 64 + 1))
		table.insert(out, string.sub(b64chars, math.floor(v / 4096) % 64 + 1, math.floor(v / 4096) % 64 + 1))
		table.insert(out, i + 1 <= #data and string.sub(b64chars, math.floor(v / 64) % 64 + 1, math.floor(v / 64) % 64 + 1) or "=")
		table.insert(out, i + 2 <= #data and string.sub(b64chars, v % 64 + 1, v % 64 + 1) or "=")
		i = i + 3
	end
	return table.concat(out)
end

local b64lookup = {}
for index = 1, #b64chars do
	b64lookup[string.sub(b64chars, index, index)] = index - 1
end

local function b64decode(data)
	data = tostring(data or "")
	data = string.gsub(data, "=", "")
	local out = {}
	local i = 1
	while i <= #data do
		local a = b64lookup[string.sub(data, i, i)] or 0
		local b = b64lookup[string.sub(data, i + 1, i + 1)] or 0
		local c = b64lookup[string.sub(data, i + 2, i + 2)] or 0
		local d = b64lookup[string.sub(data, i + 3, i + 3)] or 0
		local v = a * 262144 + b * 4096 + c * 64 + d
		table.insert(out, string.char((v / 65536) % 256))
		if i + 2 <= #data then
			table.insert(out, string.char((v / 256) % 256))
		end
		if i + 3 <= #data then
			table.insert(out, string.char(v % 256))
		end
		i = i + 4
	end
	return table.concat(out)
end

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
	local body, problem = call("readfile", bi.rawgame:GetService("HttpService"):JSONEncode({ path = path }))
	if body == nil then
		error(problem, 2)
	end
	return b64decode(body)
end)

local blockedextensions = {
	"exe", "bat", "cmd", "com", "scr", "ps1", "vbs", "lnk",
	"msi", "js", "jse", "vbe", "wsf", "hta", "dll", "jar",
	"reg", "cpl", "application", "chm", "pyw", "jnlp", "vhd",
	"vhdx", "diagcab", "mst", "website", "xbap", "appref-ms",
	"settingcontent-ms", "library-ms", "searchconnector-ms",
}

local function dangerouspath(path)
	if type(path) ~= "string" or path == "" then
		return true
	end
	if string.find(path, "\0", 1, true) or string.find(path, "..", 1, true) or string.find(path, ":", 1, true) then
		return true
	end
	local cleaned = string.gsub(path, "[%. ]+$", "")
	local ext = string.match(cleaned, "%.([^./\\]+)$")
	if ext and table.find(blockedextensions, string.lower(ext)) then
		return true
	end
	return false
end

bi.addfunc("writefile", function(path, data)
	if dangerouspath(path) then
		error("writefile blocked: unsafe path or file type", 2)
	end
	local encodedPath = bi.rawgame:GetService("HttpService"):UrlEncode(path)
	local body, problem = call("writefile?path=" .. encodedPath, tostring(data or ""))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("appendfile", function(path, data)
	if dangerouspath(path) then
		error("appendfile blocked: unsafe path or file type", 2)
	end
	local encodedPath = bi.rawgame:GetService("HttpService"):UrlEncode(path)
	local body, problem = call("appendfile?path=" .. encodedPath, tostring(data or ""))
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

bi.addfunc("listfiles", function(path, recursive)
	local payload = bi.rawgame:GetService("HttpService"):JSONEncode({ path = path, recursive = recursive == true })
	local body = call("listfiles", payload)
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

bi.addfunc("dofile", function(path)
	local chunk, problem = bi.getfunc("loadfile")(path)
	if type(chunk) ~= "function" then
		error(problem or ("dofile could not load " .. tostring(path)), 2)
	end
	return chunk()
end)

bi.addfunc("renamefile", function(oldpath, newpath)
	if dangerouspath(newpath) then
		error("renamefile blocked: unsafe path or file type", 2)
	end
	local body, problem = call("renamefile", bi.rawgame:GetService("HttpService"):JSONEncode({ old = oldpath, new = newpath }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("movefile", function(oldpath, newpath)
	if dangerouspath(newpath) then
		error("movefile blocked: unsafe path or file type", 2)
	end
	local body, problem = call("movefile", bi.rawgame:GetService("HttpService"):JSONEncode({ old = oldpath, new = newpath }))
	if body == nil then
		error(problem, 2)
	end
end)
