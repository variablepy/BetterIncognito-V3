local Regex = {}

function Regex.new(pattern)
	assert(type(pattern) == "string", "Regex.new: expected string")
	local self = { pattern = pattern }
	function self:Match(text)
		assert(type(text) == "string", "Match: expected string")
		local body, problem = bi.bridge("regex_match", { pattern = self.pattern, text = text })
		if body == nil then
			error(problem, 2)
		end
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
		local body, problem = bi.bridge("regex_replace", { pattern = self.pattern, text = text, replacement = replacement })
		if body == nil then
			error(problem, 2)
		end
		return body
	end
	return self
end

function Regex.Escape(text)
	assert(type(text) == "string", "Regex.Escape: expected string")
	local body, problem = bi.bridge("regex_escape", { text = text })
	if body == nil then
		error(problem, 2)
	end
	return body
end

bi.addfunc("Regex", Regex)