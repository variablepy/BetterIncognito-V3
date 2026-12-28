do
local pcallfn = pcall
local rawgetfn = rawget
local rawsetfn = rawset

local fetchers = {
	game = function() return game end,
	workspace = function() return workspace end,
	print = function() return print end,
	warn = function() return warn end,
	task = function() return task end,
	Instance = function() return Instance end,
	script = function() return env.protect(script) end,
	shared = function() return shared end,
	Enum = function() return Enum end,
	typeof = function() return env.getfunc("typeof") or typeof end,
	Vector3 = function() return Vector3 end,
	CFrame = function() return CFrame end,
	Color3 = function() return Color3 end,
	UDim2 = function() return UDim2 end,
	UDim = function() return UDim end,
	Vector2 = function() return Vector2 end,
	BrickColor = function() return BrickColor end,
	TweenInfo = function() return TweenInfo end,
	Random = function() return Random end,
	DateTime = function() return DateTime end,
	debug = function() return debug end,
	os = function() return os end,
	math = function() return math end,
	string = function() return string end,
	table = function() return table end,
	coroutine = function() return coroutine end,
	utf8 = function() return utf8 end,
	bit32 = function() return bit32 end,
	buffer = function() return buffer end,
	tick = function() return tick end,
	time = function() return time end,
	spawn = function() return spawn end,
	delay = function() return delay end,
	wait = function() return wait end,
	require = function() return require end,
	loadstring = function() return env.getfunc("loadstring") end,
	HttpGet = function() return env.getfunc("HttpGet") end,
	HttpGetAsync = function() return env.getfunc("HttpGetAsync") end,
	httpget = function() return env.getfunc("httpget") end,
	http_get = function() return env.getfunc("http_get") end,
}

local globalnames = {
	"game", "workspace", "print", "warn", "task", "Instance", "script",
	"shared", "Enum", "typeof", "Vector3", "Vector2", "CFrame", "Color3",
	"UDim2", "UDim", "BrickColor", "TweenInfo", "Random", "DateTime",
	"debug", "os", "math", "string", "table", "coroutine", "utf8",
	"bit32", "buffer", "tick", "time", "spawn", "delay", "wait", "require",
	"loadstring", "HttpGet", "HttpGetAsync", "httpget", "http_get",
}

function env.reachable(name)
	if name == nil then
		return nil
	end
	local fetcher = fetchers[name]
	if fetcher == nil then
		return nil
	end
	local ok, value = pcallfn(fetcher)
	if ok then
		return value
	end
	return nil
end

function env.globalnames()
	return globalnames
end

function env.buildgameenv()
	local gameenv = {
		_G = env.gametable,
		shared = env.sharedtable,
	}
	for index = 1, #globalnames do
		local name = globalnames[index]
		local value = env.reachable(name)
		if value ~= nil then
			rawsetfn(gameenv, name, value)
		end
	end
	setmetatable(gameenv, {
		__index = function(_, key)
			local value = env.reachable(key)
			if value == nil then
				value = rawgetfn(env.realenv, key)
			end
			return value
		end,
		__newindex = function(_, key, value)
			rawsetfn(env.realenv, key, value)
		end,
	})
	return gameenv
end
end
