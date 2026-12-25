local chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

local function encode(data)
	data = tostring(data or "")
	local out = {}
	local i = 1
	while i <= #data do
		local a = string.byte(data, i) or 0
		local b = string.byte(data, i + 1) or 0
		local c = string.byte(data, i + 2) or 0
		local v = a * 65536 + b * 256 + c
		table.insert(out, string.sub(chars, math.floor(v / 262144) % 64 + 1, math.floor(v / 262144) % 64 + 1))
		table.insert(out, string.sub(chars, math.floor(v / 4096) % 64 + 1, math.floor(v / 4096) % 64 + 1))
		table.insert(out, i + 1 <= #data and string.sub(chars, math.floor(v / 64) % 64 + 1, math.floor(v / 64) % 64 + 1) or "=")
		table.insert(out, i + 2 <= #data and string.sub(chars, v % 64 + 1, v % 64 + 1) or "=")
		i = i + 3
	end
	return table.concat(out)
end

local lookup = {}
for index = 1, #chars do
	lookup[string.sub(chars, index, index)] = index - 1
end

local function decode(data)
	data = tostring(data or "")
	data = string.gsub(data, "=", "")
	local out = {}
	local i = 1
	while i <= #data do
		local a = lookup[string.sub(data, i, i)] or 0
		local b = lookup[string.sub(data, i + 1, i + 1)] or 0
		local c = lookup[string.sub(data, i + 2, i + 2)] or 0
		local d = lookup[string.sub(data, i + 3, i + 3)] or 0
		local v = a * 262144 + b * 4096 + c * 64 + d
		table.insert(out, string.char((v / 65536) % 256))
		if i + 2 <= #data then
			table.insert(out, string.char((v / 256) % 256))
		end
		if i + 3 <= #data then
			table.insert(out, string.char(v % 256))
		end
		i = i + 4
	end
	return table.concat(out)
end

bi.addfunc("base64encode", encode)
bi.addfunc("base64decode", decode)