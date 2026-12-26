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
