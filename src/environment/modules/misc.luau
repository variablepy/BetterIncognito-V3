bi.addfunc("identifyexecutor", function()
	return bi.name, bi.version
end)

bi.addfunc("getexecutorname", function()
	return bi.name
end)

bi.addfunc("getexecutorversion", function()
	return bi.version
end)

bi.addfunc("getgenv", function()
	return bi.exported
end)

bi.addfunc("getrenv", function()
	return bi.gameenv
end)

local function encodevalue(value)
	local kind = type(value)
	if kind == "string" then
		return '"' .. bi.jsonescape(value) .. '"'
	elseif kind == "number" then
		if value ~= value or value == math.huge or value == -math.huge then
			return "null"
		end
		return tostring(value)
	elseif kind == "boolean" then
		return value and "true" or "false"
	elseif kind == "table" then
		local items = {}
		local count = #value
		if count > 0 then
			for index = 1, count do
				table.insert(items, encodevalue(value[index]))
			end
			return "[" .. table.concat(items, ",") .. "]"
		end
		for key, item in pairs(value) do
			table.insert(items, '"' .. bi.jsonescape(tostring(key)) .. '":' .. encodevalue(item))
		end
		return "{" .. table.concat(items, ",") .. "}"
	end
	return "null"
end

local function bridgecall(operation, payload)
	local http = nil
	local okhttp, service = pcall(function()
		return game:GetService("HttpService")
	end)
	if not okhttp or service == nil then
		return nil, "HttpService is not reachable"
	end
	http = service

	local answer = nil
	local pcallok = pcall(function()
		http:RequestInternal({
			Url = bi.bridgeurl .. "/fs/" .. operation,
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
	if not pcallok then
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
		return nil, answer.body ~= "" and answer.body or "the operation was denied"
	end
	if answer.code ~= 200 then
		return nil, answer.body ~= "" and answer.body or ("the bridge returned " .. tostring(answer.code))
	end
	return answer.body
end

bi.addfunc("request", function(options)
	if type(options) ~= "table" then
		error("invalid argument #1 to 'request' (table expected)", 2)
	end
	local url = options.Url or options.url
	if type(url) ~= "string" or url == "" then
		error("request needs a Url", 2)
	end
	local payload = {
		url = url,
		method = tostring(options.Method or options.method or "GET"),
	}
	if type(options.Body) == "string" then
		payload.body = options.Body
	elseif type(options.body) == "string" then
		payload.body = options.body
	end
	if type(options.Headers) == "table" then
		payload.headers = options.Headers
	elseif type(options.headers) == "table" then
		payload.headers = options.headers
	end
	if type(options.Cookies) == "table" then
		payload.cookies = options.Cookies
	elseif type(options.cookies) == "table" then
		payload.cookies = options.cookies
	end

	local body, problem = bridgecall("request", encodevalue(payload))
	if body == nil then
		return {
			Success = false,
			Body = tostring(problem),
			StatusCode = 0,
			StatusMessage = "",
			Headers = {},
		}
	end

	local okdecode, decoded = pcall(function()
		return game:GetService("HttpService"):JSONDecode(body)
	end)
	if not okdecode or type(decoded) ~= "table" then
		return {
			Success = false,
			Body = body,
			StatusCode = 0,
			StatusMessage = "",
			Headers = {},
		}
	end
	return decoded
end)

bi.addfunc("httprequest", function(options)
	return bi.getfunc("request")(options)
end)

bi.addfunc("http_request", function(options)
	return bi.getfunc("request")(options)
end)

local httpcache = {}

local function httpfetch(url, nocache)
	if type(url) ~= "string" or url == "" then
		error("invalid argument #1 to 'httpget' (string expected, got " .. type(url) .. ")", 3)
	end
	if string.sub(url, 1, 7) ~= "http://" and string.sub(url, 1, 8) ~= "https://" then
		error("invalid argument #1 to 'httpget' (must start with http:// or https://)", 3)
	end
	if nocache ~= true then
		local cached = httpcache[url]
		if cached ~= nil then
			return cached
		end
	end
	local payload = { url = url, method = "GET" }
	if nocache == true then
		payload.nocache = true
	end
	local body, problem = bridgecall("request", encodevalue(payload))
	if body == nil then
		error("httpget failed: " .. tostring(problem), 2)
	end
	local okdecode, decoded = pcall(function()
		return game:GetService("HttpService"):JSONDecode(body)
	end)
	if not okdecode or type(decoded) ~= "table" then
		error("httpget failed: the bridge returned unreadable data", 2)
	end
	local text = decoded.Body
	if type(text) ~= "string" then
		text = ""
	end
	if nocache ~= true then
		httpcache[url] = text
	end
	return text
end

bi.addfunc("httpget", httpfetch)
bi.addfunc("http_get", httpfetch)

local gameproxy = nil

local function capturegame()
	local held = rawget(bi.gameenv, "game")
	if held ~= nil then
		return held
	end
	return bi.reachable("game")
end

local function installgameproxy()
	if gameproxy ~= nil then
		return gameproxy
	end
	local realgame = capturegame()
	if realgame == nil then
		return nil
	end

	local proxy = newproxy(true)
	local meta = getmetatable(proxy)

	meta.__index = function(_, key)
		if key == "HttpGet" or key == "HttpGetAsync" or key == "httpget" or key == "http_get" then
			return function(_, url, nocache)
				return httpfetch(url, nocache)
			end
		end
		if key == "HttpPost" or key == "HttpPostAsync" then
			return function(_, url, body, contenttype)
				local options = {
					Url = url,
					Method = "POST",
					Body = type(body) == "string" and body or "",
				}
				if type(contenttype) == "string" then
					options.Headers = { ["Content-Type"] = contenttype }
				end
				return bi.getfunc("request")(options)
			end
		end
		local value = realgame[key]
		if type(value) == "function" then
			return function(_, ...)
				return value(realgame, ...)
			end
		end
		return value
	end

	meta.__newindex = function(_, key, value)
		pcall(function()
			realgame[key] = value
		end)
	end

	meta.__tostring = function()
		return tostring(realgame)
	end

	rawset(bi.realenv, "game", proxy)
	rawset(bi.exported, "game", proxy)
	rawset(bi.store, "game", proxy)
	gameproxy = proxy
	return proxy
end

bi.addfunc("installgameproxy", installgameproxy)

local base64chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

local baselookup = {}
for index = 1, #base64chars do
	baselookup[string.sub(base64chars, index, index)] = index - 1
end

local function basedecode(text)
	local cleaned = string.gsub(text, "=", "")
	local out = {}
	local index = 1
	while index <= #cleaned do
		local a = baselookup[string.sub(cleaned, index, index)] or 0
		local b = baselookup[string.sub(cleaned, index + 1, index + 1)] or 0
		local c = baselookup[string.sub(cleaned, index + 2, index + 2)] or 0
		local d = baselookup[string.sub(cleaned, index + 3, index + 3)] or 0
		local remaining = #cleaned - index + 1
		table.insert(out, string.char((a * 4 + math.floor(b / 16)) % 256))
		if remaining >= 3 then
			table.insert(out, string.char(((b % 16) * 16 + math.floor(c / 4)) % 256))
		end
		if remaining >= 4 then
			table.insert(out, string.char(((c % 4) * 64 + d) % 256))
		end
		index = index + 4
	end
	return table.concat(out)
end

bi.addfunc("getscriptbytecode", function(target)
	if target == nil then
		return nil
	end
	local okinst, kind = pcall(function()
		return target.ClassName
	end)
	if not okinst or type(kind) ~= "string" then
		return nil
	end
	if kind ~= "LocalScript" and kind ~= "ModuleScript" and kind ~= "Script" and kind ~= "CoreScript" then
		return nil
	end
	local okname, full = pcall(function()
		return target:GetFullName()
	end)
	if not okname or type(full) ~= "string" or full == "" then
		return nil
	end
	local body = bridgecall("getscriptbytecode", bi.jsonobject({ "path", full }))
	if body == nil or body == "" then
		return nil
	end
	local decoded = basedecode(body)
	if decoded == "" then
		return nil
	end
	return decoded
end)

bi.addfunc("dumpstring", function(target)
	return bi.getfunc("getscriptbytecode")(target)
end)

bi.addfunc("getgc", function(includetables)
	local results = {}
	local seen = {}
	local function push(value)
		if value == nil then
			return
		end
		local kind = type(value)
		if kind ~= "function" and kind ~= "table" and kind ~= "userdata" then
			return
		end
		if kind == "table" and includetables ~= true then
			return
		end
		if seen[value] then
			return
		end
		seen[value] = true
		table.insert(results, value)
	end
	for _, value in pairs(bi.store) do
		push(value)
	end
	for _, name in ipairs(bi.globalnames()) do
		push(bi.reachable(name))
	end
	push(bi.realenv)
	push(bi.gametable)
	push(bi.sharedtable)
	push(bi.exported)
	if includetables == true then
		local ok, hit = pcall(function()
			return game:GetDescendants()
		end)
		if ok and type(hit) == "table" then
			local limit = math.min(#hit, 400)
			for index = 1, limit do
				push(hit[index])
			end
		end
	end
	return results
end)
