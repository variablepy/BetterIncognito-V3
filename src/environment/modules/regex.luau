local Regex = {}

function Regex.new(pattern)
	assert(type(pattern) == "string", "Regex.new: expected string")
	local self = { pattern = pattern }
	function self:Match(text)
		assert(type(text) == "string", "Match: expected string")
		local body = bi.bridgePost("regex_match", { pattern = self.pattern, text = text })
		local ok, decoded = pcall(bi.jsonDecode, body)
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
		local body = bi.bridgePost("regex_replace", { pattern = self.pattern, text = text, replacement = replacement })
		return body
	end
	return self
end

function Regex.Escape(text)
	assert(type(text) == "string", "Regex.Escape: expected string")
	local body = bi.bridgePost("regex_escape", { text = text })
	return body
end

bi.addfunc("Regex", Regex)