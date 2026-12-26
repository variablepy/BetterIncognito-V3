function bi.reachable(name)
	local ok, value = pcall(function()
		if name == "game" then
			return game
		elseif name == "workspace" then
			return workspace
		elseif name == "print" then
			return print
		elseif name == "warn" then
			return warn
		elseif name == "task" then
			return task
		elseif name == "Instance" then
			return Instance
		elseif name == "script" then
			return bi.protect(script)
		elseif name == "shared" then
			return shared
		elseif name == "Enum" then
			return Enum
		elseif name == "typeof" then
			return bi.getfunc("typeof") or typeof
		elseif name == "Vector3" then
			return Vector3
		elseif name == "CFrame" then
			return CFrame
		elseif name == "Color3" then
			return Color3
		elseif name == "UDim2" then
			return UDim2
		elseif name == "UDim" then
			return UDim
		elseif name == "Vector2" then
			return Vector2
		elseif name == "BrickColor" then
			return BrickColor
		elseif name == "TweenInfo" then
			return TweenInfo
		elseif name == "Random" then
			return Random
		elseif name == "DateTime" then
			return DateTime
		elseif name == "debug" then
			return debug
		elseif name == "os" then
			return os
		elseif name == "math" then
			return math
		elseif name == "string" then
			return string
		elseif name == "table" then
			return table
		elseif name == "coroutine" then
			return coroutine
		elseif name == "utf8" then
			return utf8
		elseif name == "bit32" then
			return bit32
		elseif name == "buffer" then
			return buffer
		elseif name == "tick" then
			return tick
		elseif name == "time" then
			return time
		elseif name == "spawn" then
			return spawn
		elseif name == "delay" then
			return delay
		elseif name == "wait" then
			return wait
		elseif name == "require" then
			return require
		elseif name == "loadstring" then
			return rawget(bi.store, "loadstring")
		elseif name == "HttpGet" or name == "HttpGetAsync" or name == "httpget" or name == "http_get" then
			return rawget(bi.store, name)
		end
		return nil
	end)
	if ok then
		return value
	end
	return nil
end

function bi.globalnames()
	return {
		"game", "workspace", "print", "warn", "task", "Instance", "script",
		"shared", "Enum", "typeof", "Vector3", "Vector2", "CFrame", "Color3",
		"UDim2", "UDim", "BrickColor", "TweenInfo", "Random", "DateTime",
		"debug", "os", "math", "string", "table", "coroutine", "utf8",
		"bit32", "buffer", "tick", "time", "spawn", "delay", "wait", "require",
		"HttpGet", "HttpGetAsync", "httpget", "http_get",
	}
end

function bi.buildgameenv()
	local gameenv = {
		_G = bi.gametable,
		shared = bi.sharedtable,
	}
	for _, name in ipairs(bi.globalnames()) do
		local value = bi.reachable(name)
		if value ~= nil then
			rawset(gameenv, name, value)
		end
	end
	setmetatable(gameenv, {
		__index = function(_, key)
			local value = bi.reachable(key)
			if value == nil then
				value = rawget(bi.realenv, key)
			end
			return value
		end,
		__newindex = function(_, key, value)
			rawset(bi.realenv, key, value)
		end,
	})
	return gameenv
end
