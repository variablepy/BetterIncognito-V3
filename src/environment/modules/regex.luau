do
local ssub = string.sub
local sconcat = table.concat
local mfloor = math.floor
local mhuge = math.huge
local typefn = type
local errorfn = error
local pcallfn = pcall
local tostringfn = tostring
local setmetatablefn = setmetatable
local pairsfn = pairs

local patternState = setmetatablefn({}, { __mode = "k" })
local patternMeta = {}
local flagOrder = { "i", "m", "s", "x", "a", "u" }
local flagAllowed = {
	i = true,
	m = true,
	s = true,
	x = true,
	a = true,
	u = true,
}

patternMeta.__metatable = "RegexPattern"
patternMeta.__index = function(self, key)
	local state = patternState[self]
	if state == nil then
		return nil
	end
	if key == "pattern" then
		return state.pattern
	elseif key == "flags" then
		return state.flags
	end
	return patternMeta[key]
end
patternMeta.__newindex = function(self, key)
	errorfn("RegexPattern." .. tostringfn(key) .. " is read-only", 2)
end
patternMeta.__tostring = function(self)
	local state = patternState[self]
	if state == nil then
		return "RegexPattern"
	end
	return "/" .. state.pattern .. "/" .. state.flags
end

local function getState(self, prefix)
	local state = patternState[self]
	if state == nil then
		errorfn(prefix .. ": invalid RegexPattern", 3)
	end
	return state
end

local function expectString(value, message)
	if typefn(value) ~= "string" then
		errorfn(message, 3)
	end
end

local function request(prefix, operation, payload)
	local ok, body, problem = pcallfn(env.bridgePost, operation, payload, 30, "soft")
	if not ok then
		errorfn(prefix .. ": " .. tostringfn(body), 3)
	end
	if body == nil then
		errorfn(prefix .. ": " .. tostringfn(problem), 3)
	end
	return body
end

local function decode(prefix, body)
	local ok, decoded = pcallfn(env.jsonDecode, body)
	if not ok or typefn(decoded) ~= "table" then
		errorfn(prefix .. ": invalid bridge response", 3)
	end
	return decoded
end

local function normalizeFlags(flags)
	if flags == nil then
		return ""
	end
	if typefn(flags) ~= "string" then
		errorfn("Regex.new: flags must be a string", 3)
	end
	local seen = {}
	for index = 1, #flags do
		local flag = ssub(flags, index, index)
		if not flagAllowed[flag] then
			errorfn("Regex.new: unknown flag '" .. flag .. "' (expected i, m, s, x, a, u)", 3)
		end
		seen[flag] = true
	end
	if seen.a and seen.u then
		errorfn("Regex.new: flags 'a' and 'u' are mutually exclusive", 3)
	end
	local result = {}
	for index = 1, #flagOrder do
		local flag = flagOrder[index]
		if seen[flag] then
			result[#result + 1] = flag
		end
	end
	return sconcat(result)
end

local function normalizeCount(value, prefix, label)
	if value == nil then
		return 0
	end
	if typefn(value) ~= "number" or value ~= value or value == mhuge or value == -mhuge or value < 0 or mfloor(value) ~= value then
		errorfn(prefix .. ": " .. label .. " must be a non-negative integer", 3)
	end
	return value
end

local function decodeMatch(raw)
	if typefn(raw) ~= "table" then
		return nil, "invalid match response"
	end
	if raw.matched == false then
		return nil
	end
	if raw.matched ~= true then
		return nil, "invalid match response"
	end
	local captures = raw.captures
	if typefn(captures) ~= "table" or #captures < 1 then
		return nil, "invalid match response"
	end
	local cleanCaptures = {}
	for index = 1, #captures do
		local value = captures[index]
		if typefn(value) ~= "string" then
			return nil, "invalid match response"
		end
		cleanCaptures[index] = value
	end
	local startValue = raw.start
	local endValue = raw["end"]
	if typefn(startValue) ~= "number" or typefn(endValue) ~= "number" then
		return nil, "invalid match response"
	end
	local groups = {}
	if raw.groups ~= nil then
		if typefn(raw.groups) ~= "table" then
			return nil, "invalid match response"
		end
		for name, value in pairsfn(raw.groups) do
			if typefn(name) ~= "string" or typefn(value) ~= "string" then
				return nil, "invalid match response"
			end
			groups[name] = value
		end
	end
	return {
		Captures = cleanCaptures,
		Groups = groups,
		Value = cleanCaptures[1],
		Start = startValue,
		End = endValue,
	}
end

function patternMeta:Match(text)
	local state = getState(self, "Regex:Match")
	expectString(text, "Regex:Match: text must be a string")
	local decoded = decode("Regex:Match", request("Regex:Match", "regex_match", {
		pattern = state.pattern,
		flags = state.flags,
		text = text,
	}))
	local match, problem = decodeMatch(decoded)
	if problem ~= nil then
		errorfn("Regex:Match: invalid bridge response", 2)
	end
	return match
end

function patternMeta:MatchAll(text, limit)
	local state = getState(self, "Regex:MatchAll")
	expectString(text, "Regex:MatchAll: text must be a string")
	local maxMatches = normalizeCount(limit, "Regex:MatchAll", "limit")
	local decoded = decode("Regex:MatchAll", request("Regex:MatchAll", "regex_matchall", {
		pattern = state.pattern,
		flags = state.flags,
		text = text,
		limit = maxMatches,
	}))
	if typefn(decoded.matches) ~= "table" then
		errorfn("Regex:MatchAll: invalid bridge response", 2)
	end
	local matches = {}
	for index = 1, #decoded.matches do
		local match, problem = decodeMatch(decoded.matches[index])
		if problem ~= nil or match == nil then
			errorfn("Regex:MatchAll: invalid bridge response", 2)
		end
		matches[index] = match
	end
	return matches
end

function patternMeta:Replace(text, replacement, count)
	local state = getState(self, "Regex:Replace")
	expectString(text, "Regex:Replace: text must be a string")
	expectString(replacement, "Regex:Replace: replacement must be a string")
	local maxCount = normalizeCount(count, "Regex:Replace", "count")
	local body = request("Regex:Replace", "regex_replace", {
		pattern = state.pattern,
		flags = state.flags,
		text = text,
		replacement = replacement,
		count = maxCount,
	})
	if typefn(body) ~= "string" then
		errorfn("Regex:Replace: invalid bridge response", 2)
	end
	return body
end

function patternMeta:Split(text, limit)
	local state = getState(self, "Regex:Split")
	expectString(text, "Regex:Split: text must be a string")
	local maxSplits = normalizeCount(limit, "Regex:Split", "limit")
	local decoded = decode("Regex:Split", request("Regex:Split", "regex_split", {
		pattern = state.pattern,
		flags = state.flags,
		text = text,
		limit = maxSplits,
	}))
	local parts = decoded.parts
	if typefn(parts) ~= "table" then
		errorfn("Regex:Split: invalid bridge response", 2)
	end
	for index = 1, #parts do
		if typefn(parts[index]) ~= "string" then
			errorfn("Regex:Split: invalid bridge response", 2)
		end
	end
	return parts
end

function patternMeta:Test(text)
	local state = getState(self, "Regex:Test")
	expectString(text, "Regex:Test: text must be a string")
	local decoded = decode("Regex:Test", request("Regex:Test", "regex_match", {
		pattern = state.pattern,
		flags = state.flags,
		text = text,
	}))
	if typefn(decoded.matched) ~= "boolean" then
		errorfn("Regex:Test: invalid bridge response", 2)
	end
	return decoded.matched
end

patternMeta.FindAll = patternMeta.MatchAll
patternMeta.IsMatch = patternMeta.Test

local function newPattern(pattern, flags)
	expectString(pattern, "Regex.new: pattern must be a string")
	local normalized = normalizeFlags(flags)
	local decoded = decode("Regex.new", request("Regex.new", "regex_compile", {
		pattern = pattern,
		flags = normalized,
	}))
	if typefn(decoded.groups) ~= "number" then
		errorfn("Regex.new: invalid bridge response", 2)
	end
	local self = setmetatablefn({}, patternMeta)
	patternState[self] = {
		pattern = pattern,
		flags = normalized,
	}
	return self
end

local regex = {}
regex.new = newPattern
function regex.Escape(text)
	expectString(text, "Regex.Escape: text must be a string")
	local body = request("Regex.Escape", "regex_escape", { text = text })
	if typefn(body) ~= "string" then
		errorfn("Regex.Escape: invalid bridge response", 2)
	end
	return body
end

env.register("Regex", regex)
end
