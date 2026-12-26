local base64Alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local base64Values = {}
for index = 1, #base64Alphabet do
	base64Values[base64Alphabet:byte(index)] = index - 1
end

local function base64Encode(data)
	assert(type(data) == "string", "base64_encode: expected string")

	local output = table.create(math.ceil(#data / 3))
	for index = 1, #data, 3 do
		local first, second, third = data:byte(index, index + 2)
		local value = first * 65536 + (second or 0) * 256 + (third or 0)
		local a = math.floor(value / 262144) % 64 + 1
		local b = math.floor(value / 4096) % 64 + 1
		local c = math.floor(value / 64) % 64 + 1
		local d = value % 64 + 1
		output[#output + 1] = base64Alphabet:sub(a, a) .. base64Alphabet:sub(b, b) .. (second and base64Alphabet:sub(c, c) or "=") .. (third and base64Alphabet:sub(d, d) or "=")
	end
	return table.concat(output)
end

local function base64Decode(data)
	assert(type(data) == "string", "expected string")
	data = data:gsub("%s", "")
	assert(#data % 4 == 0, "invalid length")
	if data == "" then
		return ""
	end

	local output = table.create(#data / 4)
	for index = 1, #data, 4 do
		local first, second, third, fourth = data:byte(index, index + 3)
		local a, b = base64Values[first], base64Values[second]
		local pad_c, pad_d = third == 61, fourth == 61
		local c, d = base64Values[third], base64Values[fourth]
		assert(a ~= nil and b ~= nil and (c ~= nil or pad_c) and (d ~= nil or pad_d), "invalid character")
		assert(not pad_c or pad_d, "invalid padding")
		assert((not pad_c and not pad_d) or index + 3 == #data, "misplaced padding")
		assert(not pad_c or b % 16 == 0, "invalid padding bits")
		assert(not pad_d or pad_c or c % 4 == 0, "invalid padding bits")

		local value = a * 262144 + b * 4096 + (c or 0) * 64 + (d or 0)
		local decoded = string.char(math.floor(value / 65536))
		if not pad_c then
			decoded ..= string.char(math.floor(value / 256) % 256)
		end
		if not pad_d then
			decoded ..= string.char(value % 256)
		end
		output[#output + 1] = decoded
	end
	return table.concat(output)
end

bi.base64encode = base64Encode
bi.base64decode = base64Decode

bi.addfunc("base64encode", base64Encode)
bi.addfunc("base64decode", base64Decode)
