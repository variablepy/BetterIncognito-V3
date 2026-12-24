function bi.jsonescape(value)
	if type(value) ~= "string" then
		error("invalid argument (string expected)", 3)
	end
	local text = string.gsub(value, "\\", "\\\\")
	text = string.gsub(text, '"', '\\"')
	text = string.gsub(text, "\n", "\\n")
	text = string.gsub(text, "\r", "\\r")
	text = string.gsub(text, "\t", "\\t")
	return text
end

function bi.jsonfield(name, value)
	return '"' .. name .. '":"' .. bi.jsonescape(value) .. '"'
end

function bi.jsonobject(pairs)
	local parts = {}
	for index = 1, #pairs, 2 do
		table.insert(parts, bi.jsonfield(pairs[index], pairs[index + 1]))
	end
	return "{" .. table.concat(parts, ",") .. "}"
end

function bi.split(text, pattern)
	local found = {}
	if type(text) ~= "string" or text == "" then
		return found
	end
	for piece in string.gmatch(text, pattern) do
		table.insert(found, piece)
	end
	return found
end
