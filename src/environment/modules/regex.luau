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

local Regex = {}

function Regex.new(pattern)
	assert(type(pattern) == "string", "Regex.new: expected string")
	local self = { pattern = pattern }
	function self:Match(text)
		assert(type(text) == "string", "Match: expected string")
		local body, problem = bridgecall("regex_match", encodevalue({ pattern = self.pattern, text = text }))
		if body == nil then
			error(problem, 2)
		end
		local ok, decoded = pcall(function()
			return bi.rawgame:GetService("HttpService"):JSONDecode(body)
		end)
		if not ok or type(decoded) ~= "table" then
			error("regex: invalid response", 2)
		end
		if decoded.captures == nil then
			return nil
		end
		return { Captures = decoded.captures }
	end
	function self:Replace(text, replacement)
		assert(type(text) == "string", "Replace: expected string")
		assert(type(replacement) == "string", "Replace: expected string")
		local body, problem = bridgecall("regex_replace", encodevalue({ pattern = self.pattern, text = text, replacement = replacement }))
		if body == nil then
			error(problem, 2)
		end
		return body
	end
	return self
end

function Regex.Escape(text)
	assert(type(text) == "string", "Regex.Escape: expected string")
	local body, problem = bridgecall("regex_escape", encodevalue({ text = text }))
	if body == nil then
		error(problem, 2)
	end
	return body
end

bi.addfunc("Regex", Regex)