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
	local body, problem = bi.bridge("request", payload)
	if body == nil then
		return {
			Success = false,
			Body = tostring(problem),
			StatusCode = 0,
			StatusMessage = "",
			Headers = {},
		}
	end

	local okdecode, decoded = pcall(bi.jsonDecode, body)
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
		decoded.Body = bi.base64decode(decoded.Body)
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
if type(http) ~= "table" then
	http = {}
end
http.request = function(options)
	return bi.getfunc("request")(options)
end
bi.addfunc("http", http)

local httpcache = {}
local httpcachecount = 0

local function httpfetch(url, nocache)
	if type(url) ~= "string" or url == "" then
		error("invalid argument #1 to 'httpget' (string expected, got " .. type(url) .. ")", 3)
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
	local body, problem = bi.bridge("request", payload)
	if body == nil then
		error("httpget failed: " .. tostring(problem), 2)
	end
	local okdecode, decoded = pcall(bi.jsonDecode, body)
	if not okdecode or type(decoded) ~= "table" then
		error("httpget failed: the bridge returned unreadable data", 2)
	end
	if decoded.Success == false then
		error("httpget failed with status " .. tostring(decoded.StatusCode or 0), 2)
	end
	local text = decoded.Body
	if type(text) == "string" then
		text = bi.base64decode(text)
	end
	if type(text) ~= "string" then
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
	assert(type(text) == "string", "setclipboard: expected string")
	bi.bridgePost("setclipboard", { text = text })
end, "toclipboard", "setrbxclipboard")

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

	local proxy, meta = bi.objectproxy(realgame)

	meta.__index = function(_, key)
		if bi.datamodelblocked(key) then
			error("This method is disabled for security reasons", 2)
		end
		if key == "GetService" or key == "FindService" or key == "Service" then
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
		local value = realgame[key]
		if type(value) == "function" then
			return function(_, ...)
				return bi.callprotected(value, realgame, ...)
			end
		end
		return bi.protect(value)
	end

	meta.__newindex = function(_, key, value)
		if bi.datamodelblocked(key) then
			error("This method is disabled for security reasons", 2)
		end
		realgame[key] = bi.unwrap(value)
	end

	meta.__tostring = function()
		return tostring(realgame)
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
	local body = nil
	if okname and type(full) == "string" and full ~= "" then
		body = bi.bridge("getscriptbytecode", { path = full })
	end
	if body == nil or body == "" then
		local okhost, service = pcall(function()
			return bi.rawgame:GetService("CoreGui")
		end)
		if okhost and service ~= nil then
			local host = service:FindFirstChild("bihost")
			if host == nil then
				local okmade, made = pcall(function()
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
				local token = "bi_script_" .. tostring(bi.scriptrefcounter)
				local okholder, holder = pcall(function()
					local value = Instance.new("ObjectValue")
					value.Name = token
					value.Value = target
					value.Parent = host
					return value
				end)
				if okholder and holder ~= nil then
					body = bi.bridge("getscriptbytecode", { token = token })
					pcall(function()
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
	local okdec, decoded = pcall(bi.base64decode, body)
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
	if type(bytecode) ~= "string" or bytecode == "" then
		return nil
	end
	local cryptlib = bi.getfunc("crypt")
	if type(cryptlib) ~= "table" or type(cryptlib.hash) ~= "function" then
		return nil
	end
	return cryptlib.hash(bytecode, "sha384")
end)


bi.addfunc("decompile", function(script)
	local bytecode = bi.getfunc("getscriptbytecode")(script)
	if type(bytecode) ~= "string" or bytecode == "" then
		return nil
	end
	local encoded = bi.base64encode(bytecode)
	local body = bi.jsonEncode({ script = encoded })
	local ok, response = pcall(function()
		return bi.getfunc("request")({
			Url = "https://api.lua.expert/v1/decompile",
			Method = "POST",
			Headers = {
				["Content-Type"] = "application/json",
			},
			Body = body,
		})
	end)
	if ok and type(response) == "table" and response.Success and type(response.Body) == "string" and response.Body ~= "" then
		return response.Body
	end
	return nil
end)



bi.addfunc("messagebox", function(text, caption, kind)
	local body = bi.bridgePost("messagebox", {
		text = tostring(text),
		caption = tostring(caption or ""),
		kind = tonumber(kind) or 0,
	}, 86400)
	return tonumber(body) or 0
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
		if type(options) ~= "table" then
			error("invalid argument #1 to 'MessageBox.new' (table expected)", 2)
		end

		local title = options.Title ~= nil and tostring(options.Title) or "BetterIncognito"
		local text = options.Text ~= nil and tostring(options.Text) or ""
		local buttons = { "OK" }
		if options.Buttons ~= nil then
			if type(options.Buttons) ~= "table" then
				error("Buttons must be a table", 2)
			end
			if #options.Buttons > 16 then
				error("too many buttons", 2)
			end
			buttons = {}
			for index = 1, #options.Buttons do
				local label = options.Buttons[index]
				if type(label) ~= "string" then
					error("button labels must be strings", 2)
				end
				buttons[index] = label
			end
			if #buttons == 0 then
				buttons[1] = "OK"
			end
		end

		local durationMs = 0
		if options.Duration ~= nil then
			if type(options.Duration) ~= "number" or options.Duration ~= options.Duration or options.Duration < 0 or options.Duration > 86400 then
				error("Duration must be between 0 and 86400 seconds", 2)
			end
			durationMs = math.floor(options.Duration * 1000 + 0.5)
		end

		local shouldYield = options.Yield == nil and true or (options.Yield and true or false)

		local icon = 0
		if options.Icon ~= nil then
			if type(options.Icon) == "string" then
				icon = iconPresets[options.Icon]
				if icon == nil then
					error("Icon must be Error, Question, Warning, or Information", 2)
				end
			elseif type(options.Icon) == "number" then
				local preset = math.floor(options.Icon)
				if preset < 1 or preset > 4 then
					error("unknown Icon preset", 2)
				end
				icon = preset
			else
				error("Icon must be a preset name or number", 2)
			end
		end

		local callback = nil
		if options.Callback ~= nil then
			if type(options.Callback) ~= "function" then
				error("Callback must be a function", 2)
			end
			callback = options.Callback
		end

		msgboxCounter += 1
		local boxId = tostring(msgboxCounter) .. "_" .. tostring(math.floor(os.clock() * 1000))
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
			deliver(type(body) == "string" and body ~= "" and body or "InternalError")
		end

		local methods = {}

		function methods:Show()
			if self ~= self then
				error("MessageBox expected", 2)
			end
			if started then
				error("message box is already showing", 2)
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
			if fn ~= nil and type(fn) ~= "function" then
				error("OnChoice expected function or nil", 2)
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
	if includetables ~= nil and type(includetables) ~= "boolean" then
		error("invalid argument #1 to 'getgc' (boolean expected)", 2)
	end
	local include = includetables == true
	local token = getgcservice:GenerateGUID(false)
	local compact = string.gsub(token, "%-", "")
	local marker = tonumber(string.sub(compact, 1, 5), 16) * 1048576 + tonumber(string.sub(compact, 6, 10), 16)
	local buffer = table.create(getgccapacity)
	buffer[1] = marker
	local body = bi.bridgePost("getgc", {
		capacity = getgccapacity,
		include_tables = include,
		token = token,
	}, 15)
	local count = tonumber(body)
	if type(count) ~= "number" or count ~= count or count < 0 or count > getgccapacity or count ~= math.floor(count) then
		error("getgc: invalid bridge response", 2)
	end
	local result = table.create(count)
	if count > 0 then
		table.move(buffer, 1, count, 1, result)
	end
	return setmetatable(result, getgcresultmt)
end)

bi.addfunc("queue_on_teleport", function(source)
	if type(source) ~= "string" then
		error("invalid argument #1 to 'queue_on_teleport' (string expected)", 2)
	end
	bi.bridgePost("queue_on_teleport", { script = source })
end, "queueonteleport")

bi.addfunc("clear_queue_on_teleport", function()
	bi.bridgePost("clear_teleport_queue", {})
end, "clearqueueonteleport", "clearteleportqueue", "clear_teleport_queue")



