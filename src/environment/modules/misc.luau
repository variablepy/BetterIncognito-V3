local miscType = type
local miscError = error
local miscTostring = tostring
local miscPcall = pcall
local miscRawget = rawget
local miscStringFind = string.find
local miscAssert = assert
local miscTonumber = tonumber
local miscMathFloor = math.floor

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

bi.addfunc("request", function(options)
	if miscType(options) ~= "table" then
		miscError("invalid argument #1 to 'request' (table expected)", 2)
	end
	local url = options.Url or options.url
	if miscType(url) ~= "string" or url == "" then
		miscError("request needs a Url", 2)
	end
	if bi.blockedurl(url) then
		miscError("request blocked: vulnerable Roblox API endpoint", 2)
	end
	local payload = {
		url = url,
		method = miscTostring(options.Method or options.method or "GET"),
	}
	if miscType(options.Body) == "string" then
		payload.body = options.Body
	elseif miscType(options.body) == "string" then
		payload.body = options.body
	end
	if miscType(options.Headers) == "table" then
		payload.headers = options.Headers
	elseif miscType(options.headers) == "table" then
		payload.headers = options.headers
	end
	if miscType(options.Cookies) == "table" then
		payload.cookies = options.Cookies
	elseif miscType(options.cookies) == "table" then
		payload.cookies = options.cookies
	end
	if miscType(payload.headers) ~= "table" then
		payload.headers = {}
	end
	if payload.headers["Fingerprint"] == nil and payload.headers["fingerprint"] == nil then
		payload.headers["Fingerprint"] = bi.getfunc("gethwid")()
	end
	local body, problem = bi.bridge("request", payload)
	if body == nil then
		return {
			Success = false,
			Body = miscTostring(problem),
			StatusCode = 0,
			StatusMessage = "",
			Headers = {},
		}
	end

	local okdecode, decoded = miscPcall(bi.jsonDecode, body)
	if not okdecode or miscType(decoded) ~= "table" then
		return {
			Success = false,
			Body = body,
			StatusCode = 0,
			StatusMessage = "",
			Headers = {},
		}
	end
	if miscType(decoded.Body) == "string" then
		local decodedok, plain = miscPcall(bi.base64decode, decoded.Body)
		if decodedok then
			decoded.Body = plain
		end
	end
	return decoded
end, "httprequest", "http_request")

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
end, "isgameactive", "iswindowactive")

local cachedhwid = nil

bi.addfunc("gethwid", function()
	if cachedhwid ~= nil then
		return cachedhwid
	end
	local body = bi.bridgePost("gethwid")
	cachedhwid = body
	return body
end)

local http = bi.realenv.http
if miscType(http) ~= "table" then
	http = {}
end
http.request = function(options)
	return bi.getfunc("request")(options)
end
bi.addfunc("http", http)

local httpcache = {}
local httpcachecount = 0

local function httpfetch(url, nocache)
	if miscType(url) ~= "string" or url == "" then
		miscError("invalid argument #1 to 'httpget' (string expected, got " .. miscType(url) .. ")", 3)
	end
	if bi.blockedurl(url) then
		miscError("httpget blocked: vulnerable Roblox API endpoint", 3)
	end
	if nocache ~= true then
		local cached = httpcache[url]
		if cached ~= nil then
			return cached
		end
	end
	local payload = { url = url, method = "GET", httpget = true }
	if nocache == true then
		payload.nocache = true
	end
	local body, problem = bi.bridge("request", payload)
	if body == nil then
		miscError("httpget failed: " .. miscTostring(problem), 2)
	end
	local okdecode, decoded = miscPcall(bi.jsonDecode, body)
	if not okdecode or miscType(decoded) ~= "table" then
		miscError("httpget failed: the bridge returned unreadable data", 2)
	end
	if decoded.Success == false then
		miscError("httpget failed with status " .. miscTostring(decoded.StatusCode or 0), 2)
	end
	local text = decoded.Body
	if miscType(text) == "string" then
		text = bi.base64decode(text)
	end
	if miscType(text) ~= "string" then
		text = ""
	end
	if nocache ~= true then
		if httpcachecount >= 128 then
			table.clear(httpcache)
			httpcachecount = 0
		end
		if httpcache[url] == nil then
			httpcachecount += 1
		end
		httpcache[url] = text
	end
	return text
end

local httpgetaliases = { "HttpGet", "HttpGetAsync", "httpget", "http_get" }
bi.addfunc("httpget", httpfetch, "http_get", "HttpGet", "HttpGetAsync")

bi.addfunc("setclipboard", function(text)
	miscAssert(miscType(text) == "string", "setclipboard: expected string")
	bi.bridgePost("setclipboard", { text = text })
end, "toclipboard", "setrbxclipboard")

bi.addfunc("setfpscap", function(fps)
	if miscType(fps) ~= "number" or fps ~= fps or fps < 0 or fps >= math.huge then
		miscError("invalid argument #1 to 'setfpscap' (non-negative number expected)", 2)
	end
	bi.bridgePost("setfpscap", { fps = fps })
end)

bi.addfunc("getfpscap", function()
	return miscTonumber(bi.bridgePost("getfpscap")) or 0
end)

local gameproxy = nil

local function capturegame()
	local held = miscRawget(bi.gameenv, "game")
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

	local proxy, meta = bi.objectproxy(realgame)

	meta.__index = function(_, key)
		if bi.datamodelblocked(key) then
			miscError("This method is disabled for security reasons", 2)
		end
		if key == "GetService" or key == "FindService" or key == "Service" then
			local findonly = key == "FindService"
			return function(_, name)
				if miscType(name) ~= "string" or name == "" or miscStringFind(name, "[^%w_]") then
					miscError("invalid service name", 2)
				end
				if findonly then
					local service = realgame:FindService(name)
					if service == nil then
						return nil
					end
					return bi.serviceproxy(name, service, proxy)
				end
				local service = realgame:GetService(name)
				return bi.serviceproxy(name, service, proxy)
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
					Body = miscType(body) == "string" and body or "",
				}
				if miscType(contenttype) == "string" then
					options.Headers = { ["Content-Type"] = contenttype }
				end
				local response = bi.getfunc("request")(options)
				if miscType(response) == "table" and miscType(response.Body) == "string" then
					return response.Body
				end
				return ""
			end
		end
		local value = realgame[key]
		if miscType(value) == "function" then
			return function(_, ...)
				return bi.callprotected(value, realgame, ...)
			end
		end
		return bi.protect(value)
	end

	meta.__newindex = function(_, key, value)
		if bi.datamodelblocked(key) then
			miscError("This method is disabled for security reasons", 2)
		end
		realgame[key] = bi.unwrap(value)
	end

	meta.__tostring = function()
		return miscTostring(realgame)
	end
	meta.__metatable = "Protected DataModel"

	rawset(bi.realenv, "game", proxy)
	rawset(bi.exported, "game", proxy)
	rawset(bi.store, "game", proxy)
	rawset(bi.gameenv, "game", proxy)
	for _, environment in ipairs({ bi.realenv, bi.exported, bi.store, bi.gameenv }) do
		for _, name in ipairs(httpgetaliases) do
			rawset(environment, name, httpfetch)
		end
	end
	gameproxy = proxy
	local protectedworkspace = bi.protect(bi.rawgame:GetService("Workspace"))
	rawset(bi.realenv, "workspace", protectedworkspace)
	rawset(bi.exported, "workspace", protectedworkspace)
	rawset(bi.store, "workspace", protectedworkspace)
	rawset(bi.gameenv, "workspace", protectedworkspace)

	local function proxyservice(name)
		local real = nil
		miscPcall(function()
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
		for _, name in ipairs({ "stats", "Stats" }) do
			rawset(bi.realenv, name, fn)
			rawset(bi.exported, name, fn)
			rawset(bi.store, name, fn)
			rawset(bi.gameenv, name, fn)
		end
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

bi.addfunc("getscriptbytecode", function(target)
	if target == nil then
		return nil
	end
	local okinst, kind = miscPcall(function()
		return target.ClassName
	end)
	if not okinst or miscType(kind) ~= "string" then
		return nil
	end
	if kind ~= "LocalScript" and kind ~= "ModuleScript" and kind ~= "Script" and kind ~= "CoreScript" then
		return nil
	end
	local okname, full = miscPcall(function()
		return target:GetFullName()
	end)
	local body = nil
	if okname and miscType(full) == "string" and full ~= "" then
		body = bi.bridge("getscriptbytecode", { path = full })
	end
	if body == nil or body == "" then
		local okhost, service = miscPcall(function()
			return bi.rawgame:GetService("CoreGui")
		end)
		if okhost and service ~= nil then
			local host = service:FindFirstChild("bihost")
			if host == nil then
				local okmade, made = miscPcall(function()
					local folder = Instance.new("Folder")
					folder.Name = "bihost"
					folder.Parent = service
					return folder
				end)
				if okmade then
					host = made
				end
			end
			if host ~= nil then
				bi.scriptrefcounter = (bi.scriptrefcounter or 0) + 1
				local token = "bi_script_" .. miscTostring(bi.scriptrefcounter)
				local okholder, holder = miscPcall(function()
					local value = Instance.new("ObjectValue")
					value.Name = token
					value.Value = target
					value.Parent = host
					return value
				end)
				if okholder and holder ~= nil then
					body = bi.bridge("getscriptbytecode", { token = token })
					miscPcall(function()
						holder.Value = nil
						holder:Destroy()
					end)
				end
			end
		end
	end
	if body == nil or body == "" then
		return nil
	end
	local okdec, decoded = miscPcall(bi.base64decode, body)
	if not okdec or decoded == "" then
		return nil
	end
	return decoded
end)

bi.addfunc("dumpstring", function(target)
	return bi.getfunc("getscriptbytecode")(target)
end)

bi.addfunc("getscripthash", function(target)
	local bytecode = bi.getfunc("getscriptbytecode")(target)
	if miscType(bytecode) ~= "string" or bytecode == "" then
		return nil
	end
	local cryptlib = bi.getfunc("crypt")
	if miscType(cryptlib) ~= "table" or miscType(cryptlib.hash) ~= "function" then
		return nil
	end
	return cryptlib.hash(bytecode, "sha384")
end)


bi.addfunc("decompile", function(script)
	local bytecode = bi.getfunc("getscriptbytecode")(script)
	if miscType(bytecode) ~= "string" or bytecode == "" then
		return nil
	end
	local encoded = bi.base64encode(bytecode)
	local body = bi.jsonEncode({ script = encoded })
	local ok, response = miscPcall(function()
		return bi.getfunc("request")({
			Url = "https://api.lua.expert/v1/decompile",
			Method = "POST",
			Headers = {
				["Content-Type"] = "application/json",
			},
			Body = body,
		})
	end)
	if ok and miscType(response) == "table" and response.Success and miscType(response.Body) == "string" and response.Body ~= "" then
		return response.Body
	end
	return nil
end)



bi.addfunc("messagebox", function(text, caption, kind)
	local body = bi.bridgePost("messagebox", {
		text = miscTostring(text),
		caption = miscTostring(caption or ""),
		kind = miscTonumber(kind) or 0,
	}, 86400)
	return miscTonumber(body) or 0
end)

do
	local msgboxCounter = 0
	local iconPresets = {
		Error = 1,
		Question = 2,
		Warning = 3,
		Information = 4,
	}

	local MessageBox = {}
	MessageBox.Icons = table.freeze({
		Error = 1,
		Question = 2,
		Warning = 3,
		Information = 4,
	})

	function MessageBox.new(options)
		if miscType(options) ~= "table" then
			miscError("invalid argument #1 to 'MessageBox.new' (table expected)", 2)
		end

		local title = options.Title ~= nil and miscTostring(options.Title) or "BetterIncognito"
		local text = options.Text ~= nil and miscTostring(options.Text) or ""
		local buttons = { "OK" }
		if options.Buttons ~= nil then
			if miscType(options.Buttons) ~= "table" then
				miscError("Buttons must be a table", 2)
			end
			if #options.Buttons > 16 then
				miscError("too many buttons", 2)
			end
			buttons = {}
			for index = 1, #options.Buttons do
				local label = options.Buttons[index]
				if miscType(label) ~= "string" then
					miscError("button labels must be strings", 2)
				end
				buttons[index] = label
			end
			if #buttons == 0 then
				buttons[1] = "OK"
			end
		end

		local durationMs = 0
		if options.Duration ~= nil then
			if miscType(options.Duration) ~= "number" or options.Duration ~= options.Duration or options.Duration < 0 or options.Duration > 86400 then
				miscError("Duration must be between 0 and 86400 seconds", 2)
			end
			durationMs = miscMathFloor(options.Duration * 1000 + 0.5)
		end

		local shouldYield = options.Yield == nil and true or (options.Yield and true or false)

		local icon = 0
		if options.Icon ~= nil then
			if miscType(options.Icon) == "string" then
				icon = iconPresets[options.Icon]
				if icon == nil then
					miscError("Icon must be Error, Question, Warning, or Information", 2)
				end
			elseif miscType(options.Icon) == "number" then
				local preset = miscMathFloor(options.Icon)
				if preset < 1 or preset > 4 then
					miscError("unknown Icon preset", 2)
				end
				icon = preset
			else
				miscError("Icon must be a preset name or number", 2)
			end
		end

		local callback = nil
		if options.Callback ~= nil then
			if miscType(options.Callback) ~= "function" then
				miscError("Callback must be a function", 2)
			end
			callback = options.Callback
		end

		msgboxCounter += 1
		local boxId = miscTostring(msgboxCounter) .. "_" .. miscTostring(miscMathFloor(os.clock() * 1000))
		local started = false

		local self = newproxy(true)
		local mt = getmetatable(self)

		local function deliver(choice)
			local fn = callback
			callback = nil
			if fn ~= nil then
				task.spawn(fn, choice)
			end
		end

		local function runBox()
			local body = bi.bridge("messagebox_custom", {
				id = boxId,
				title = title,
				text = text,
				buttons = buttons,
				icon = icon,
				duration_ms = durationMs,
			}, 86400)
			deliver(miscType(body) == "string" and body ~= "" and body or "InternalError")
		end

		local methods = {}

		function methods:Show()
			if self ~= self then
				miscError("MessageBox expected", 2)
			end
			if started then
				miscError("message box is already showing", 2)
			end
			started = true
			if shouldYield then
				runBox()
			else
				task.spawn(runBox)
			end
		end

		function methods:Close()
			bi.bridge("messagebox_close", { id = boxId }, 8)
		end

		methods.Destroy = methods.Close

		function methods:OnChoice(fn)
			if fn ~= nil and miscType(fn) ~= "function" then
				miscError("OnChoice expected function or nil", 2)
			end
			callback = fn
		end

		mt.__index = function(_, key)
			return methods[key]
		end
		mt.__metatable = "MessageBox"

		return self
	end

	bi.addfunc("MessageBox", table.freeze(MessageBox))
end


bi.addfunc("getclipboard", function()
	return bi.bridgePost("getclipboard")
end)

local getgccapacity = 16384
local getgcservice = bi.rawgame:GetService("HttpService")
local getgcresultmt = table.freeze({ __mode = "v" })

bi.addfunc("getgc", function(includetables)
	if includetables ~= nil and miscType(includetables) ~= "boolean" then
		miscError("invalid argument #1 to 'getgc' (boolean expected)", 2)
	end
	local include = includetables == true
	local token = getgcservice:GenerateGUID(false)
	local compact = string.gsub(token, "%-", "")
	local marker = miscTonumber(string.sub(compact, 1, 5), 16) * 1048576 + miscTonumber(string.sub(compact, 6, 10), 16)
	local buffer = table.create(getgccapacity)
	buffer[1] = marker
	local body = bi.bridgePost("getgc", {
		capacity = getgccapacity,
		include_tables = include,
		token = token,
	}, 15)
	local count = miscTonumber(body)
	if miscType(count) ~= "number" or count ~= count or count < 0 or count > getgccapacity or count ~= miscMathFloor(count) then
		miscError("getgc: invalid bridge response", 2)
	end
	local result = table.create(count)
	if count > 0 then
		table.move(buffer, 1, count, 1, result)
	end
	return setmetatable(result, getgcresultmt)
end)

bi.addfunc("queue_on_teleport", function(source)
	if miscType(source) ~= "string" then
		miscError("invalid argument #1 to 'queue_on_teleport' (string expected)", 2)
	end
	bi.bridgePost("queue_on_teleport", { script = source })
end, "queueonteleport")

bi.addfunc("clear_queue_on_teleport", function()
	bi.bridgePost("clear_teleport_queue", {})
end, "clearqueueonteleport", "clearteleportqueue", "clear_teleport_queue")



