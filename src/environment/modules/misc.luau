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
	return bi.rawgame:GetService("HttpService"):JSONEncode(value)
end

local function bridgecall(operation, payload)
	local body, code = bi.httpPost("/fs/" .. operation, payload)
	if body == nil then
		return nil, code or "the bridge did not answer in time"
	end
	if code == 403 then
		return nil, body ~= "" and body or "the operation was denied"
	end
	if code ~= 200 then
		return nil, body ~= "" and body or ("the bridge returned " .. tostring(code))
	end
	return body
end

bi.addfunc("request", function(options)
	if type(options) ~= "table" then
		error("invalid argument #1 to 'request' (table expected)", 2)
	end
	local url = options.Url or options.url
	if type(url) ~= "string" or url == "" then
		error("request needs a Url", 2)
	end
	if bi.blockedurl(url) then
		error("request blocked: vulnerable Roblox API endpoint", 2)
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
	if type(payload.headers) ~= "table" then
		payload.headers = {}
	end
	if payload.headers["Fingerprint"] == nil and payload.headers["fingerprint"] == nil then
		payload.headers["Fingerprint"] = bi.getfunc("gethwid")()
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
		return bi.rawgame:GetService("HttpService"):JSONDecode(body)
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
	if type(decoded.Body) == "string" then
		decoded.Body = b64decode(decoded.Body)
	end
	return decoded
end)

bi.addfunc("httprequest", function(options)
	return bi.getfunc("request")(options)
end)

bi.addfunc("http_request", function(options)
	return bi.getfunc("request")(options)
end)

local UserInputService = bi.rawgame:GetService("UserInputService")
local rbxactive = true

UserInputService.WindowFocused:Connect(function()
	rbxactive = true
end)

UserInputService.WindowFocusReleased:Connect(function()
	rbxactive = false
end)

bi.addfunc("isrbxactive", function()
	return rbxactive
end)

bi.addfunc("isgameactive", function()
	return bi.getfunc("isrbxactive")()
end)

bi.addfunc("gethwid", function()
	local body, problem = bridgecall("gethwid", "{}")
	if body == nil then
		error(problem, 2)
	end
	return body
end)

local http = bi.realenv.http
if type(http) ~= "table" then
	http = {}
end
http.request = function(options)
	return bi.getfunc("request")(options)
end
bi.realenv.http = http

local httpcache = {}

local function httpfetch(url, nocache)
	if type(url) ~= "string" or url == "" then
		error("invalid argument #1 to 'httpget' (string expected, got " .. type(url) .. ")", 3)
	end
	if string.sub(url, 1, 7) ~= "http://" and string.sub(url, 1, 8) ~= "https://" then
		error("invalid argument #1 to 'httpget' (must start with http:// or https://)", 3)
	end
	if bi.blockedurl(url) then
		error("httpget blocked: vulnerable Roblox API endpoint", 3)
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
		return bi.rawgame:GetService("HttpService"):JSONDecode(body)
	end)
	if not okdecode or type(decoded) ~= "table" then
		error("httpget failed: the bridge returned unreadable data", 2)
	end
	if decoded.Success == false then
		error("httpget failed with status " .. tostring(decoded.StatusCode or 0), 2)
	end
	local text = decoded.Body
	if type(text) == "string" then
		text = b64decode(text)
	end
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

bi.addfunc("setclipboard", function(text)
	assert(type(text) == "string", "setclipboard: expected string")
	local body, problem = bridgecall("setclipboard", encodevalue({ text = text }))
	if body == nil then
		error(problem, 2)
	end
end)

bi.addfunc("toclipboard", bi.getfunc("setclipboard"))

local gameproxy = nil

local function capturegame()
	local held = rawget(bi.gameenv, "game")
	if held ~= nil then
		return held
	end
	return bi.rawgame or bi.reachable("game")
end

local function installgameproxy()
	if gameproxy ~= nil then
		return gameproxy
	end
	local realgame = bi.rawgame or capturegame()
	if realgame == nil then
		return nil
	end

	local proxy = newproxy(true)
	local meta = getmetatable(proxy)

	meta.__index = function(_, key)
		if bi.datamodelblocked(key) then
			return nil
		end
		if key == "GetService" or key == "FindService" then
			local findonly = key == "FindService"
			return function(_, name)
				if type(name) ~= "string" or name == "" or string.find(name, "[^%w_]") then
					error("invalid service name", 2)
				end
				if findonly then
					local service = realgame:FindService(name)
					if service == nil then
						return nil
					end
					if bi.blockservice(name) then
						return bi.serviceproxy(name, service, proxy)
					end
					return service
				end
				local service = realgame:GetService(name)
				if bi.blockservice(name) then
					return bi.serviceproxy(name, service, proxy)
				end
				return service
			end
		end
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
				local response = bi.getfunc("request")(options)
				if type(response) == "table" and type(response.Body) == "string" then
					return response.Body
				end
				return ""
			end
		end
		local ok, value = pcall(function()
			return realgame[key]
		end)
		if not ok then
			return nil
		end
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
	rawset(bi.gameenv, "game", proxy)
	gameproxy = proxy
	local rawworkspace = bi.rawgame:GetService("Workspace")
	local workspaceproxy = bi.serviceproxy("Workspace", rawworkspace, proxy)
	rawset(bi.realenv, "workspace", workspaceproxy)
	rawset(bi.exported, "workspace", workspaceproxy)
	rawset(bi.store, "workspace", workspaceproxy)
	rawset(bi.gameenv, "workspace", workspaceproxy)

	local function proxyservice(name)
		local real = nil
		pcall(function()
			real = realgame:GetService(name)
		end)
		if real == nil then
			return nil
		end
		return bi.serviceproxy(name, real, proxy)
	end

	local statsproxy = proxyservice("Stats")
	if statsproxy ~= nil then
		local fn = function()
			return statsproxy
		end
		rawset(bi.realenv, "stats", fn)
		rawset(bi.exported, "stats", fn)
		rawset(bi.store, "stats", fn)
		rawset(bi.gameenv, "stats", fn)
	end

	local usersettingsproxy = proxyservice("UserSettings")
	if usersettingsproxy ~= nil then
		local fn = function()
			return usersettingsproxy
		end
		rawset(bi.realenv, "settings", fn)
		rawset(bi.exported, "settings", fn)
		rawset(bi.store, "settings", fn)
		rawset(bi.gameenv, "settings", fn)
		rawset(bi.realenv, "UserSettings", fn)
		rawset(bi.exported, "UserSettings", fn)
		rawset(bi.store, "UserSettings", fn)
		rawset(bi.gameenv, "UserSettings", fn)
	end
	return proxy
end

bi.installgameproxy = installgameproxy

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
	local body = bridgecall("getscriptbytecode", bi.rawgame:GetService("HttpService"):JSONEncode({ path = full }))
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


bi.addfunc("decompile", function(script)
	local bytecode = bi.getfunc("getscriptbytecode")(script)
	if type(bytecode) ~= "string" or bytecode == "" then
		return nil
	end
	local encoded = bi.getfunc("base64encode")(bytecode)
	local body = bi.rawgame:GetService("HttpService"):JSONEncode({ script = encoded })
	local ok, response = pcall(function()
		return bi.rawgame:HttpPost("https://api.lua.expert/v1/decompile", body, "application/json")
	end)
	if ok and type(response) == "string" and response ~= "" then
		return response
	end
	return nil
end)

local MessageBox = {}
MessageBox.Icons = {
	Error = 1,
	Question = 2,
	Warning = 3,
	Information = 4,
}

local function new(options)
	options = type(options) == "table" and options or {}
	local box = {
		Title = options.Title,
		Text = options.Text,
		Buttons = options.Buttons or { "OK" },
		Duration = options.Duration,
		Callback = options.Callback,
		Yield = options.Yield ~= false,
		_choice = nil,
		_listeners = {},
	}
	function box:OnChoice(callback)
		table.insert(self._listeners, callback)
	end
	function box:_trigger(choice)
		if self._choice ~= nil then
			return
		end
		self._choice = choice
		if type(self.Callback) == "function" then
			pcall(self.Callback, choice)
		end
		for _, listener in ipairs(self._listeners) do
			pcall(listener, choice)
		end
	end
	function box:Close(choice)
		self:_trigger(choice or "Closed")
	end
	function box:Show()
		self._choice = nil
		if self.Duration and self.Duration > 0 then
			task.delay(self.Duration, function()
				self:_trigger("TimedOut")
			end)
		end
		if self.Yield then
			while self._choice == nil do
				task.wait()
			end
			return self._choice
		end
		return nil
	end
	return box
end

MessageBox.new = new

bi.addfunc("MessageBox", MessageBox)

bi.addfunc("messagebox", function(text, caption, kind)
	print(tostring(text))
	return nil
end)


bi.addfunc("getclipboard", function()
	local body, problem = bridgecall("getclipboard", "{}")
	if body == nil then
		error(problem, 2)
	end
	return body
end)
