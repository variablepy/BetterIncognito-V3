do
local sbyte = string.byte
local schar = string.char
local ssub = string.sub
local srep = string.rep
local sgsub = string.gsub
local tconcat = table.concat
local tcreate = table.create
local mceil = math.ceil
local assertfn = assert
local typefn = type
local lshift = bit32.lshift
local rshift = bit32.rshift
local band = bit32.band
local bor = bit32.bor

local alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local characters = table.create(64)
local values = {}
for index = 1, #alphabet do
	local character = ssub(alphabet, index, index)
	characters[index - 1] = character
	values[sbyte(character)] = index - 1
end

local function encode(data)
	assertfn(typefn(data) == "string", "base64_encode: expected string")
	local length = #data
	if length == 0 then
		return ""
	end

	local output = tcreate(mceil(length / 3) * 4)
	local out = 0
	local index = 1
	local limit = length - 2
	while index <= limit do
		local first, second, third = sbyte(data, index, index + 2)
		output[out + 1] = characters[rshift(first, 2)]
		output[out + 2] = characters[band(bor(lshift(first, 4), rshift(second, 4)), 63)]
		output[out + 3] = characters[band(bor(lshift(second, 2), rshift(third, 6)), 63)]
		output[out + 4] = characters[band(third, 63)]
		out += 4
		index += 3
	end

	local remainder = length - index + 1
	if remainder == 1 then
		local first = sbyte(data, index)
		output[out + 1] = characters[rshift(first, 2)]
		output[out + 2] = characters[band(lshift(first, 4), 63)]
		output[out + 3] = "="
		output[out + 4] = "="
	elseif remainder == 2 then
		local first, second = sbyte(data, index, index + 1)
		output[out + 1] = characters[rshift(first, 2)]
		output[out + 2] = characters[band(bor(lshift(first, 4), rshift(second, 4)), 63)]
		output[out + 3] = characters[band(lshift(second, 2), 63)]
		output[out + 4] = "="
	end
	return tconcat(output)
end

local function decode(data)
	assertfn(typefn(data) == "string", "base64_decode: expected string")
	data = sgsub(data, "%s", "")
	local length = #data
	if length == 0 then
		return ""
	end

	local remainder = length % 4
	assertfn(remainder ~= 1, "base64_decode: invalid length")
	if remainder > 0 then
		local padding = 4 - remainder
		data ..= srep("=", padding)
		length += padding
	end

	local output = tcreate(length // 4)
	local out = 0
	for index = 1, length, 4 do
		local first, second, third, fourth = sbyte(data, index, index + 3)
		local a, b = values[first], values[second]
		local padc, padd = third == 61, fourth == 61
		local c, d = values[third], values[fourth]
		assertfn(a ~= nil and b ~= nil and (c ~= nil or padc) and (d ~= nil or padd), "base64_decode: invalid character")
		assertfn(not padc or padd, "base64_decode: invalid padding")
		assertfn((not padc and not padd) or index + 3 == length, "base64_decode: misplaced padding")
		assertfn(not padc or b % 16 == 0, "base64_decode: invalid padding bits")
		assertfn(not padd or padc or c % 4 == 0, "base64_decode: invalid padding bits")

		local value1 = bor(lshift(a, 2), rshift(b, 4))
		local value2 = band(bor(lshift(b, 4), rshift(c or 0, 2)), 255)
		local value3 = band(bor(lshift(c or 0, 6), d or 0), 255)
		if padc then
			output[out + 1] = schar(value1)
		elseif padd then
			output[out + 1] = schar(value1, value2)
		else
			output[out + 1] = schar(value1, value2, value3)
		end
		out += 1
	end
	return tconcat(output)
end

env.base64encode = encode
env.base64decode = decode

env.register("base64encode", encode)
env.register("base64decode", decode)
end
