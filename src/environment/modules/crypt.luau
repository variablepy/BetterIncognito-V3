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

local base64Table = { encode = base64Encode, decode = base64Decode }
local crypt = {
	base64encode = base64Encode,
	base64decode = base64Decode,
	base64_encode = base64Encode,
	base64_decode = base64Decode,
	base64 = base64Table,
}

local sha384KHi = {
	0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
	0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
	0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
	0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
	0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
	0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
	0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
	0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
	0xca273ece, 0xd186b8c7, 0xeada7dd6, 0xf57d4f7f, 0x06f067aa, 0x0a637dc5, 0x113f9804, 0x1b710b35,
	0x28db77f5, 0x32caab7b, 0x3c9ebe0a, 0x431d67c4, 0x4cc5d4be, 0x597f299c, 0x5fcb6fab, 0x6c44198c,
}
local sha384KLo = {
	0xd728ae22, 0x23ef65cd, 0xec4d3b2f, 0x8189dbbc, 0xf348b538, 0xb605d019, 0xaf194f9b, 0xda6d8118,
	0xa3030242, 0x45706fbe, 0x4ee4b28c, 0xd5ffb4e2, 0xf27b896f, 0x3b1696b1, 0x25c71235, 0xcf692694,
	0x9ef14ad2, 0x384f25e3, 0x8b8cd5b5, 0x77ac9c65, 0x592b0275, 0x6ea6e483, 0xbd41fbd4, 0x831153b5,
	0xee66dfab, 0x2db43210, 0x98fb213f, 0xbeef0ee4, 0x3da88fc2, 0x930aa725, 0xe003826f, 0x0a0e6e70,
	0x46d22ffc, 0x5c26c926, 0x5ac42aed, 0x9d95b3df, 0x8baf63de, 0x3c77b2a8, 0x47edaee6, 0x1482353b,
	0x4cf10364, 0xbc423001, 0xd0f89791, 0x0654be30, 0xd6ef5218, 0x5565a910, 0x5771202a, 0x32bbd1b8,
	0xb8d2d0c8, 0x5141ab53, 0xdf8eeb99, 0xe19b48a8, 0xc5c95a63, 0xe3418acb, 0x7763e373, 0xd6b2b8a3,
	0x5defb2fc, 0x43172f60, 0xa1f0ab72, 0x1a6439ec, 0x23631e28, 0xde82bde9, 0xb2c67915, 0xe372532b,
	0xea26619c, 0x21c0c207, 0xcde0eb1e, 0xee6ed178, 0x72176fba, 0xa2c898a6, 0xbef90dae, 0x131c471b,
	0x23047d84, 0x40c72493, 0x15c9bebc, 0x9c100d4c, 0xcb3e42b6, 0xfc657e2a, 0x3ad6faec, 0x4a475817,
}
local sha384_iv = {
	0xcbbb9d5d, 0xc1059ed8, 0x629a292a, 0x367cd507, 0x9159015a, 0x3070dd17, 0x152fecd8, 0xf70e5939,
	0x67332667, 0xffc00b31, 0x8eb44a87, 0x68581511, 0xdb0c2e0d, 0x64f98fa7, 0x47b5481d, 0xbefa4fa4,
}

local function sha384Add(high, low, other_high, other_low)
	local sum_low = low + other_low
	local sum_high = high + other_high
	if sum_low >= 4294967296 then
		sum_low -= 4294967296
		sum_high += 1
	end
	if sum_high >= 4294967296 then
		sum_high -= 4294967296
	end
	return sum_high, sum_low
end

local function sha384Rotate(high, low, amount)
	if amount == 32 then
		return low, high
	end
	if amount > 32 then
		amount = 64 - amount
		return bit32.bor(bit32.lshift(high, amount), bit32.rshift(low, 32 - amount)),
			bit32.bor(bit32.lshift(low, amount), bit32.rshift(high, 32 - amount))
	end
	return bit32.bor(bit32.rshift(high, amount), bit32.lshift(low, 32 - amount)),
		bit32.bor(bit32.rshift(low, amount), bit32.lshift(high, 32 - amount))
end

local function sha384Shift(high, low, amount)
	if amount == 0 then
		return high, low
	end
	if amount < 32 then
		return bit32.rshift(high, amount), bit32.bor(bit32.rshift(low, amount), bit32.lshift(high, 32 - amount))
	end
	if amount == 32 then
		return 0, high
	end
	return 0, bit32.rshift(high, amount - 32)
end

local function sha384Be32(value)
	return string.char(math.floor(value / 16777216) % 256, math.floor(value / 65536) % 256,
		math.floor(value / 256) % 256, value % 256)
end

local function sha512Core(data, iv, words)
	local length = #data
	local padding = (112 - (length + 1) % 128) % 128
	local bits = length * 8
	local message = data .. "\128" .. string.rep("\0", padding) .. "\0\0\0\0\0\0\0\0"
		.. sha384Be32(math.floor(bits / 4294967296)) .. sha384Be32(bits % 4294967296)

	local h1h, h1l = iv[1], iv[2]
	local h2h, h2l = iv[3], iv[4]
	local h3h, h3l = iv[5], iv[6]
	local h4h, h4l = iv[7], iv[8]
	local h5h, h5l = iv[9], iv[10]
	local h6h, h6l = iv[11], iv[12]
	local h7h, h7l = iv[13], iv[14]
	local h8h, h8l = iv[15], iv[16]

	local w_hi, w_lo = {}, {}

	for offset = 0, #message - 1, 128 do
		for index = 0, 15 do
			local base = offset + index * 8 + 1
			local b1, b2, b3, b4, b5, b6, b7, b8 = message:byte(base, base + 7)
			w_hi[index + 1] = b1 * 16777216 + b2 * 65536 + b3 * 256 + b4
			w_lo[index + 1] = b5 * 16777216 + b6 * 65536 + b7 * 256 + b8
		end
		for index = 17, 80 do
			local xh, xl = w_hi[index - 15], w_lo[index - 15]
			local a1h, a1l = sha384Rotate(xh, xl, 1)
			local a2h, a2l = sha384Rotate(xh, xl, 8)
			local a3h, a3l = sha384Shift(xh, xl, 7)
			local small0h, small0l = bit32.bxor(a1h, bit32.bxor(a2h, a3h)), bit32.bxor(a1l, bit32.bxor(a2l, a3l))

			xh, xl = w_hi[index - 2], w_lo[index - 2]
			a1h, a1l = sha384Rotate(xh, xl, 19)
			a2h, a2l = sha384Rotate(xh, xl, 61)
			a3h, a3l = sha384Shift(xh, xl, 6)
			local small1h, small1l = bit32.bxor(a1h, bit32.bxor(a2h, a3h)), bit32.bxor(a1l, bit32.bxor(a2l, a3l))

			local nh, nl = sha384Add(w_hi[index - 16], w_lo[index - 16], small0h, small0l)
			nh, nl = sha384Add(nh, nl, w_hi[index - 7], w_lo[index - 7])
			w_hi[index], w_lo[index] = sha384Add(nh, nl, small1h, small1l)
		end

		local ah, al = h1h, h1l
		local bh, bl = h2h, h2l
		local ch, cl = h3h, h3l
		local dh, dl = h4h, h4l
		local eh, el = h5h, h5l
		local fh, fl = h6h, h6l
		local gh, gl = h7h, h7l
		local hh, hl = h8h, h8l

		for index = 1, 80 do
			local a1h, a1l = sha384Rotate(eh, el, 14)
			local a2h, a2l = sha384Rotate(eh, el, 18)
			local a3h, a3l = sha384Rotate(eh, el, 41)
			local big1h, big1l = bit32.bxor(a1h, bit32.bxor(a2h, a3h)), bit32.bxor(a1l, bit32.bxor(a2l, a3l))
			local chh = bit32.bxor(bit32.band(eh, fh), bit32.band(bit32.bnot(eh), gh))
			local chl = bit32.bxor(bit32.band(el, fl), bit32.band(bit32.bnot(el), gl))

			local t1h, t1l = sha384Add(hh, hl, big1h, big1l)
			t1h, t1l = sha384Add(t1h, t1l, chh, chl)
			t1h, t1l = sha384Add(t1h, t1l, sha384KHi[index], sha384KLo[index])
			t1h, t1l = sha384Add(t1h, t1l, w_hi[index], w_lo[index])

			a1h, a1l = sha384Rotate(ah, al, 28)
			a2h, a2l = sha384Rotate(ah, al, 34)
			a3h, a3l = sha384Rotate(ah, al, 39)
			local big0h, big0l = bit32.bxor(a1h, bit32.bxor(a2h, a3h)), bit32.bxor(a1l, bit32.bxor(a2l, a3l))
			local majh = bit32.bxor(bit32.bxor(bit32.band(ah, bh), bit32.band(ah, ch)), bit32.band(bh, ch))
			local majl = bit32.bxor(bit32.bxor(bit32.band(al, bl), bit32.band(al, cl)), bit32.band(bl, cl))
			local t2h, t2l = sha384Add(big0h, big0l, majh, majl)

			hh, hl = gh, gl
			gh, gl = fh, fl
			fh, fl = eh, el
			eh, el = sha384Add(dh, dl, t1h, t1l)
			dh, dl = ch, cl
			ch, cl = bh, bl
			bh, bl = ah, al
			ah, al = sha384Add(t1h, t1l, t2h, t2l)
		end

		h1h, h1l = sha384Add(h1h, h1l, ah, al)
		h2h, h2l = sha384Add(h2h, h2l, bh, bl)
		h3h, h3l = sha384Add(h3h, h3l, ch, cl)
		h4h, h4l = sha384Add(h4h, h4l, dh, dl)
		h5h, h5l = sha384Add(h5h, h5l, eh, el)
		h6h, h6l = sha384Add(h6h, h6l, fh, fl)
		h7h, h7l = sha384Add(h7h, h7l, gh, gl)
		h8h, h8l = sha384Add(h8h, h8l, hh, hl)
	end

	local halves = { h1h, h1l, h2h, h2l, h3h, h3l, h4h, h4l, h5h, h5l, h6h, h6l, h7h, h7l, h8h, h8l }
	local output = table.create(words)
	for index = 1, words do
		output[index] = string.format("%08x", halves[index])
	end
	return table.concat(output)
end

local sha512_iv = {
	0x6a09e667, 0xf3bcc908, 0xbb67ae85, 0x84caa73b, 0x3c6ef372, 0xfe94f82b, 0xa54ff53a, 0x5f1d36f1,
	0x510e527f, 0xade682d1, 0x9b05688c, 0x2b3e6c1f, 0x1f83d9ab, 0xfb41bd6b, 0x5be0cd19, 0x137e2179,
}

local function sha384(data)
	return sha512Core(data, sha384_iv, 12)
end

local function sha512(data)
	return sha512Core(data, sha512_iv, 16)
end


local band = bit32.band
local bor = bit32.bor
local bxor = bit32.bxor
local bnot = bit32.bnot
local lshift = bit32.lshift
local rshift = bit32.rshift
local wordMask = 0xFFFFFFFF

local function add32(...)
	local total = 0
	for index = 1, select("#", ...) do
		total = total + select(index, ...)
	end
	return total % 4294967296
end

local function rotl32(value, shift)
	if shift == 0 then
		return value
	end
	return bor(band(lshift(value, shift), wordMask), rshift(value, 32 - shift))
end

local function rotr32(value, shift)
	if shift == 0 then
		return value
	end
	return bor(rshift(value, shift), band(lshift(value, 32 - shift), wordMask))
end

local function padLe(message, bit_length)
	local padding = string.rep("\0", (55 - #message) % 64)
	local length_bytes = {}
	for index = 1, 8 do
		length_bytes[index] = string.char(bit_length % 256)
		bit_length = math.floor(bit_length / 256)
	end
	return message .. "\128" .. padding .. table.concat(length_bytes)
end

local function padBe(message, bit_length)
	local padding = string.rep("\0", (55 - #message) % 64)
	local high = math.floor(bit_length / 4294967296)
	local low = bit_length % 4294967296
	local length_bytes = {}
	for index = 8, 1, -1 do
		length_bytes[index] = string.char(low % 256)
		low = math.floor(low / 256)
	end
	for index = 4, 1, -1 do
		length_bytes[index] = string.char(high % 256)
		high = math.floor(high / 256)
	end
	return message .. "\128" .. padding .. table.concat(length_bytes)
end

local md5Shifts = {
	7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22,
	5, 9, 14, 20, 5, 9, 14, 20, 5, 9, 14, 20, 5, 9, 14, 20,
	4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23,
	6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21,
}
local md5Constants = {}
for index = 1, 64 do
	md5Constants[index] = math.floor(math.abs(math.sin(index)) * 4294967296) % 4294967296
end

local function md5(message)
	local bit_length = #message * 8
	message = padLe(message, bit_length)

	local a0, b0, c0, d0 = 0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476
	local words = {}

	for chunk = 1, #message, 64 do
		for index = 0, 15 do
			local first, second, third, fourth = message:byte(chunk + index * 4, chunk + index * 4 + 3)
			words[index + 1] = bor(first, lshift(second, 8), lshift(third, 16), lshift(fourth, 24))
		end

		local a, b, c, d = a0, b0, c0, d0
		for index = 0, 63 do
			local f, group
			if index < 16 then
				f = bor(band(b, c), band(bnot(b), d))
				group = index
			elseif index < 32 then
				f = bor(band(d, b), band(bnot(d), c))
				group = (5 * index + 1) % 16
			elseif index < 48 then
				f = bxor(b, bxor(c, d))
				group = (3 * index + 5) % 16
			else
				f = bxor(c, bor(b, bnot(d)))
				group = (7 * index) % 16
			end

			local rotated = rotl32(add32(f, a, md5Constants[index + 1], words[group + 1]), md5Shifts[index + 1])
			a, b, c, d = d, add32(b, rotated), b, c
		end

		a0, b0, c0, d0 = add32(a0, a), add32(b0, b), add32(c0, c), add32(d0, d)
	end

	local bytes = {}
	for _, value in ipairs({ a0, b0, c0, d0 }) do
		for shift = 0, 24, 8 do
			bytes[#bytes + 1] = rshift(value, shift) % 256
		end
	end
	return string.char(table.unpack(bytes))
end

local function sha1(message)
	message = padBe(message, #message * 8)

	local h0, h1, h2, h3, h4 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0
	local words = {}

	for chunk = 1, #message, 64 do
		for index = 0, 15 do
			local first, second, third, fourth = message:byte(chunk + index * 4, chunk + index * 4 + 3)
			words[index + 1] = bor(lshift(first, 24), lshift(second, 16), lshift(third, 8), fourth)
		end
		for index = 17, 80 do
			words[index] = rotl32(bxor(words[index - 16], words[index - 8], words[index - 3], words[index - 14]), 1)
		end

		local a, b, c, d, e = h0, h1, h2, h3, h4
		for index = 1, 80 do
			local f, k
			if index <= 20 then
				f = bor(band(b, c), band(bnot(b), d))
				k = 0x5A827999
			elseif index <= 40 then
				f = bxor(b, bxor(c, d))
				k = 0x6ED9EBA1
			elseif index <= 60 then
				f = bor(band(b, c), band(d, bor(b, c)))
				k = 0x8F1BBCDC
			else
				f = bxor(b, bxor(c, d))
				k = 0xCA62C1D6
			end

			local temp = add32(rotl32(a, 5), f, e, k, words[index])
			a, b, c, d, e = temp, a, rotl32(b, 30), c, d
		end

		h0, h1, h2, h3, h4 = add32(h0, a), add32(h1, b), add32(h2, c), add32(h3, d), add32(h4, e)
	end

	local bytes = {}
	for _, value in ipairs({ h0, h1, h2, h3, h4 }) do
		for shift = 24, 0, -8 do
			bytes[#bytes + 1] = rshift(value, shift) % 256
		end
	end
	return string.char(table.unpack(bytes))
end

local sha256Constants = {
	0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
	0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
	0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
	0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
	0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
	0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
	0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
	0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
}

local function sha256(message)
	message = padBe(message, #message * 8)

	local h1, h2, h3, h4, h5, h6, h7, h8 =
		0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
	local words = {}

	for chunk = 1, #message, 64 do
		for index = 0, 15 do
			local first, second, third, fourth = message:byte(chunk + index * 4, chunk + index * 4 + 3)
			words[index + 1] = bor(lshift(first, 24), lshift(second, 16), lshift(third, 8), fourth)
		end
		for index = 17, 64 do
			local s0 = bxor(rotr32(words[index - 15], 7), rotr32(words[index - 15], 18), rshift(words[index - 15], 3))
			local s1 = bxor(rotr32(words[index - 2], 17), rotr32(words[index - 2], 19), rshift(words[index - 2], 10))
			words[index] = add32(words[index - 16], s0, words[index - 7], s1)
		end

		local a, b, c, d, e, f, g, h = h1, h2, h3, h4, h5, h6, h7, h8
		for index = 1, 64 do
			local s1 = bxor(rotr32(e, 6), rotr32(e, 11), rotr32(e, 25))
			local ch = bxor(band(e, f), band(bnot(e), g))
			local temp1 = add32(h, s1, ch, sha256Constants[index], words[index])
			local s0 = bxor(rotr32(a, 2), rotr32(a, 13), rotr32(a, 22))
			local maj = bxor(band(a, b), band(a, c), band(b, c))
			local temp2 = add32(s0, maj)
			h, g, f, e, d, c, b, a = g, f, e, add32(d, temp1), c, b, a, add32(temp1, temp2)
		end

		h1, h2, h3, h4, h5, h6, h7, h8 =
			add32(h1, a), add32(h2, b), add32(h3, c), add32(h4, d),
			add32(h5, e), add32(h6, f), add32(h7, g), add32(h8, h)
	end

	local bytes = {}
	for _, value in ipairs({ h1, h2, h3, h4, h5, h6, h7, h8 }) do
		for shift = 24, 0, -8 do
			bytes[#bytes + 1] = rshift(value, shift) % 256
		end
	end
	return string.char(table.unpack(bytes))
end

local function toHex(text)
	return (text:gsub(".", function(char) return string.format("%02x", char:byte()) end))
end

local function fromHex(text)
	return (text:gsub("..", function(pair) return string.char(tonumber(pair, 16)) end))
end

local keccakRho = {
	0, 1, 62, 28, 27,
	36, 44, 6, 55, 20,
	3, 10, 43, 25, 39,
	41, 45, 15, 21, 8,
	18, 2, 61, 56, 14,
}

local keccakRcHigh = {
	0, 0, 2147483648, 2147483648, 0, 0,
	2147483648, 2147483648, 0, 0, 0, 0,
	0, 2147483648, 2147483648, 2147483648, 2147483648, 2147483648,
	0, 2147483648, 2147483648, 2147483648, 0, 2147483648,
}

local keccakRcLow = {
	1, 32898, 32906, 2147516416, 32907, 2147483649,
	2147516545, 32777, 138, 136, 2147516425, 2147483658,
	2147516555, 139, 32905, 32771, 32770, 128,
	32778, 2147483658, 2147516545, 32896, 2147483649, 2147516424,
}

local function keccakPermute(high, low)
	for round = 1, 24 do
		local cap_high, cap_low = {}, {}
		for x = 0, 4 do
			local acc_high, acc_low = 0, 0
			for y = 0, 4 do
				local index = x + 5 * y + 1
				acc_high = bit32.bxor(acc_high, high[index])
				acc_low = bit32.bxor(acc_low, low[index])
			end
			cap_high[x + 1], cap_low[x + 1] = acc_high, acc_low
		end
		for x = 0, 4 do
			local previous = ((x + 4) % 5) + 1
			local next = ((x + 1) % 5) + 1

			local rot_high, rot_low = sha384Rotate(cap_high[next], cap_low[next], 63)
			local flip_high = bit32.bxor(cap_high[previous], rot_high)
			local flip_low = bit32.bxor(cap_low[previous], rot_low)
			for y = 0, 4 do
				local index = x + 5 * y + 1
				high[index] = bit32.bxor(high[index], flip_high)
				low[index] = bit32.bxor(low[index], flip_low)
			end
		end

		local body_high, body_low = {}, {}
		for x = 0, 4 do
			for y = 0, 4 do
				local source = x + 5 * y + 1
				local target = y + 5 * ((2 * x + 3 * y) % 5) + 1
				local amount = keccakRho[source]
				if amount == 0 then
					body_high[target], body_low[target] = high[source], low[source]
				else
					body_high[target], body_low[target] = sha384Rotate(high[source], low[source], 64 - amount)
				end
			end
		end

		for y = 0, 4 do
			local base = 5 * y + 1
			for x = 0, 4 do
				local index = base + x
				local one = base + ((x + 1) % 5)
				local two = base + ((x + 2) % 5)
				high[index] = bit32.bxor(body_high[index], bit32.band(bit32.bnot(body_high[one]), body_high[two]))
				low[index] = bit32.bxor(body_low[index], bit32.band(bit32.bnot(body_low[one]), body_low[two]))
			end
		end

		high[1] = bit32.bxor(high[1], keccakRcHigh[round])
		low[1] = bit32.bxor(low[1], keccakRcLow[round])
	end
end

local function keccak(data, rate, size, suffix)
	local high, low = {}, {}
	for index = 1, 25 do
		high[index], low[index] = 0, 0
	end

	local padded = data .. string.char(suffix)
	local zeros = (rate - #padded % rate) % rate
	if zeros == 0 then
		padded = padded:sub(1, #padded - 1) .. string.char(bit32.bor(padded:byte(#padded), 128))
	else
		padded = padded .. string.rep("\0", zeros - 1) .. "\128"
	end

	for offset = 0, #padded - 1, rate do
		for lane = 0, rate // 8 - 1 do
			local base = offset + lane * 8 + 1
			local first, second, third, fourth, fifth, sixth, seventh, eighth = padded:byte(base, base + 7)
			local index = lane + 1
			low[index] = bit32.bxor(low[index], first + second * 256 + third * 65536 + fourth * 16777216)
			high[index] = bit32.bxor(high[index], fifth + sixth * 256 + seventh * 65536 + eighth * 16777216)
		end
		keccakPermute(high, low)
	end

	local bytes = {}
	local lane, shift = 1, 0
	for _ = 1, size do
		local half = shift < 32 and low[lane] or high[lane]
		bytes[#bytes + 1] = rshift(half, shift % 32) % 256
		shift += 8
		if shift == 64 then
			shift = 0
			lane += 1
		end
	end
	return string.char(table.unpack(bytes))
end

local algorithms = {
	md5 = { digest = md5, block = 64 },
	sha1 = { digest = sha1, block = 64 },
	sha256 = { digest = sha256, block = 64 },
	sha384 = { digest = function(data) return fromHex(sha384(data)) end, block = 128 },
	sha512 = { digest = function(data) return fromHex(sha512(data)) end, block = 128 },

	sha3224 = { digest = function(data) return keccak(data, 144, 28, 0x06) end, block = 144 },
	sha3256 = { digest = function(data) return keccak(data, 136, 32, 0x06) end, block = 136 },
	sha3384 = { digest = function(data) return keccak(data, 104, 48, 0x06) end, block = 104 },
	sha3512 = { digest = function(data) return keccak(data, 72, 64, 0x06) end, block = 72 },
	keccak256 = { digest = function(data) return keccak(data, 136, 32, 0x01) end, block = 136 },
}

local function resolve_algorithm(value, context, position)
	assert(type(value) == "string", "invalid argument #" .. (position or "2") .. " to '" .. context .. "' (string expected, got " .. type(value) .. ")")
	local normalized = value:lower():gsub("[_-]", "")
	local entry = algorithms[normalized]
	assert(entry, context .. ": unsupported algorithm '" .. tostring(value) .. "'")
	return normalized, entry
end

function crypt.hash(data, algorithm)
	assert(type(data) == "string", "invalid argument #1 to 'hash' (string expected, got " .. type(data) .. ")")
	local _, entry = resolve_algorithm(algorithm, "hash")
	return toHex(entry.digest(data))
end

function crypt.hmac(key, message, algorithm)
	assert(type(key) == "string", "invalid argument #1 to 'hmac' (string expected, got " .. type(key) .. ")")
	assert(type(message) == "string", "invalid argument #2 to 'hmac' (string expected, got " .. type(message) .. ")")
	local _, entry = resolve_algorithm(algorithm, "hmac")

	local block = entry.block
	if #key > block then
		key = entry.digest(key)
	end
	key = key .. string.rep("\0", block - #key)

	local inner_key = key:gsub(".", function(char) return string.char(bxor(char:byte(), 0x36)) end)
	local outer_key = key:gsub(".", function(char) return string.char(bxor(char:byte(), 0x5c)) end)
	return base64Encode(entry.digest(outer_key .. entry.digest(inner_key .. message)))
end

do

	math.randomseed(os.time() + math.floor(os.clock() * 1000000))
	for _ = 1, 16 do
		math.random(0, 255)
	end
end

function crypt.random(size)
	size = tonumber(size)
	assert(type(size) == "number", "invalid argument #1 to 'random' (number expected, got " .. type(size) .. ")")
	assert(size >= 0 and size % 1 == 0, "invalid argument #1 to 'random' (non-negative integer expected)")
	local bytes = table.create(size)
	for index = 1, size do
		bytes[index] = string.char(math.random(0, 255))
	end
	return table.concat(bytes)
end

function crypt.generatebytes(size)
	size = tonumber(size)
	assert(type(size) == "number", "invalid argument #1 to 'generatebytes' (number expected, got " .. type(size) .. ")")
	assert(size >= 0 and size % 1 == 0, "invalid argument #1 to 'generatebytes' (non-negative integer expected)")
	return base64Encode(crypt.random(size))
end

function crypt.generatekey()
	return crypt.generatebytes(32)
end

function crypt.generateblocksize(algorithm)
	local _, entry = resolve_algorithm(algorithm, "generateblocksize", "1")
	return entry.block
end

local function gfXtime(value)
	local shifted = bit32.band(bit32.lshift(value, 1), 0xFF)
	if bit32.band(value, 0x80) ~= 0 then
		shifted = bit32.bxor(shifted, 0x1B)
	end
	return shifted
end

local aesExp, aesLog, aesSbox, aesInvSbox, aesRcon = {}, {}, table.create(256), table.create(256), table.create(11)
do
	local power = 1
	for index = 0, 254 do
		aesExp[index] = power
		aesLog[power] = index
		power = bit32.bxor(gfXtime(power), power)
	end

	aesSbox[0] = 0x63
	for value = 1, 255 do
		local inverse = aesExp[(255 - aesLog[value]) % 255]

		local mixed = bit32.bxor(inverse, 0x63)
		for shift = 1, 4 do
			mixed = bit32.bxor(mixed, bit32.bor(bit32.lshift(inverse, shift), bit32.rshift(inverse, 8 - shift)))
		end
		aesSbox[value] = bit32.band(mixed, 0xFF)
	end
	for value = 0, 255 do
		aesInvSbox[aesSbox[value]] = value
	end

	aesRcon[1] = 1
	for index = 2, 10 do
		aesRcon[index] = gfXtime(aesRcon[index - 1])
	end
end

local function gfMultiply(first, second)
	if first == 0 or second == 0 then
		return 0
	end
	return aesExp[(aesLog[first] + aesLog[second]) % 255]
end

local function aesExpandKey(key)
	local length = #key
	assert(length == 16 or length == 24 or length == 32,
		"invalid argument #1 to 'encrypt' (AES key must be 16, 24 or 32 bytes)")

	local columns = length / 4
	local rounds = columns + 6
	local total = (rounds + 1) * 4
	local words = table.create(total * 4)

	for index = 0, length - 1 do
		words[index + 1] = key:byte(index + 1)
	end

	for word = columns, total - 1 do
		local offset = word * 4

		local a, b, c, d = words[offset - 3], words[offset - 2], words[offset - 1], words[offset]
		if word % columns == 0 then

			a, b, c, d = bit32.bxor(aesSbox[b], aesRcon[word // columns]), aesSbox[c], aesSbox[d], aesSbox[a]
		elseif columns > 6 and word % columns == 4 then
			a, b, c, d = aesSbox[a], aesSbox[b], aesSbox[c], aesSbox[d]
		end
		local base = (word - columns) * 4
		words[offset + 1] = bit32.bxor(words[base + 1], a)
		words[offset + 2] = bit32.bxor(words[base + 2], b)
		words[offset + 3] = bit32.bxor(words[base + 3], c)
		words[offset + 4] = bit32.bxor(words[base + 4], d)
	end

	return words, rounds
end

local function aesXorBlock(block, offset, words)
	for index = 0, 15 do
		block[index + 1] = bit32.bxor(block[index + 1], words[offset + index + 1])
	end
end

local function aesSubBytes(block, box)
	for index = 1, 16 do
		block[index] = box[block[index]]
	end
end

local function aesShiftRows(block, inverse)
	local moved = {}
	for row = 0, 3 do
		for column = 0, 3 do
			local from = inverse and (column + 4 - row) % 4 or (column + row) % 4
			moved[row + column * 4 + 1] = block[row + from * 4 + 1]
		end
	end
	for index = 1, 16 do
		block[index] = moved[index]
	end
end

local function aesMixColumns(block, inverse)
	for column = 0, 3 do
		local a0, a1, a2, a3 = block[column * 4 + 1], block[column * 4 + 2], block[column * 4 + 3], block[column * 4 + 4]
		if inverse then
			block[column * 4 + 1] = bit32.bxor(gfMultiply(a0, 0x0E), gfMultiply(a1, 0x0B), gfMultiply(a2, 0x0D), gfMultiply(a3, 0x09))
			block[column * 4 + 2] = bit32.bxor(gfMultiply(a0, 0x09), gfMultiply(a1, 0x0E), gfMultiply(a2, 0x0B), gfMultiply(a3, 0x0D))
			block[column * 4 + 3] = bit32.bxor(gfMultiply(a0, 0x0D), gfMultiply(a1, 0x09), gfMultiply(a2, 0x0E), gfMultiply(a3, 0x0B))
			block[column * 4 + 4] = bit32.bxor(gfMultiply(a0, 0x0B), gfMultiply(a1, 0x0D), gfMultiply(a2, 0x09), gfMultiply(a3, 0x0E))
		else
			block[column * 4 + 1] = bit32.bxor(gfMultiply(a0, 2), gfMultiply(a1, 3), a2, a3)
			block[column * 4 + 2] = bit32.bxor(a0, gfMultiply(a1, 2), gfMultiply(a2, 3), a3)
			block[column * 4 + 3] = bit32.bxor(a0, a1, gfMultiply(a2, 2), gfMultiply(a3, 3))
			block[column * 4 + 4] = bit32.bxor(gfMultiply(a0, 3), a1, a2, gfMultiply(a3, 2))
		end
	end
end

local function aesCryptBlock(block, words, rounds, decrypt)
	if decrypt then
		aesXorBlock(block, rounds * 16, words)
		for round = rounds - 1, 1, -1 do
			aesShiftRows(block, true)
			aesSubBytes(block, aesInvSbox)
			aesXorBlock(block, round * 16, words)
			aesMixColumns(block, true)
		end
		aesShiftRows(block, true)
		aesSubBytes(block, aesInvSbox)
		aesXorBlock(block, 0, words)
		return block
	end

	aesXorBlock(block, 0, words)
	for round = 1, rounds - 1 do
		aesSubBytes(block, aesSbox)
		aesShiftRows(block, false)
		aesMixColumns(block, false)
		aesXorBlock(block, round * 16, words)
	end
	aesSubBytes(block, aesSbox)
	aesShiftRows(block, false)
	aesXorBlock(block, rounds * 16, words)
	return block
end

local function blockOf(text, offset)
	local block = table.create(16)
	for index = 1, 16 do
		block[index] = text:byte(offset + index) or 0
	end
	return block
end

local function pad(text, padding)
	if padding == "none" then
		assert(#text % 16 == 0, "padding 'none' needs a multiple of 16 bytes")
		return text
	end
	if padding == "iso7816" then
		text = text .. "\128"
		while #text % 16 ~= 0 do
			text = text .. "\0"
		end
		return text
	end
	local count = 16 - (#text % 16)
	return text .. string.rep(string.char(count), count)
end

local function unpad(text, padding)
	if padding == "none" then
		return text
	end
	if padding == "iso7816" then
		local end_index = #text
		while end_index > 0 and text:byte(end_index) == 0 do
			end_index -= 1
		end
		if end_index > 0 and text:byte(end_index) == 128 then
			return text:sub(1, end_index - 1)
		end
		return text
	end
	local count = text:byte(#text) or 0
	if count < 1 or count > 16 or #text < count then
		return text
	end
	return text:sub(1, #text - count)
end

local function increaseCounter(counter)
	for index = 16, 1, -1 do
		local value = counter[index] + 1
		counter[index] = value % 256
		if value < 256 then
			return counter
		end
	end
	return counter
end

local function aesTransform(data, words, rounds, mode, vector, encrypting)
	local output = {}

	if mode == "ECB" or mode == "CBC" then
		local previous = vector
		for offset = 1, #data, 16 do
			local block = blockOf(data, offset - 1)
			local carried

			if encrypting then
				if mode == "CBC" then
					for index = 1, 16 do
						block[index] = bit32.bxor(block[index], previous[index])
					end
				end
				aesCryptBlock(block, words, rounds, false)
				carried = block
			else
				local cipher = { table.unpack(block) }
				aesCryptBlock(block, words, rounds, true)
				if mode == "CBC" then
					for index = 1, 16 do
						block[index] = bit32.bxor(block[index], previous[index])
					end
				end
				carried = cipher
			end

			previous = carried
			output[#output + 1] = string.char(table.unpack(block))
		end
		return table.concat(output)
	end

	local feedback = { table.unpack(vector) }
	for offset = 1, #data, 16 do

		local stream = aesCryptBlock({ table.unpack(feedback) }, words, rounds, false)

		local produced = {}
		for index = 1, 16 do
			local byte = data:byte(offset + index - 1)
			if byte == nil then
				break
			end
			produced[#produced + 1] = bit32.bxor(byte, stream[index])
		end
		output[#output + 1] = string.char(table.unpack(produced))

		if mode == "CTR" then
			increaseCounter(feedback)
		elseif mode == "CFB" then
			local fed = {}
			for index = 1, 16 do
				fed[index] = encrypting and (produced[index] or 0) or (data:byte(offset + index - 1) or 0)
			end
			feedback = fed
		else
			feedback = stream
		end
	end
	return table.concat(output)
end

local function aesResolveMode(mode)
	local normalized = string.upper(tostring(mode or "cbc"):gsub("[%-_ ]", ""))
	assert(normalized == "ECB" or normalized == "CBC" or normalized == "CFB" or normalized == "OFB" or normalized == "CTR",
		"invalid cipher mode '" .. tostring(mode) .. "'")
	return normalized
end

local function aesResolvePadding(padding)
	local normalized = string.lower(tostring(padding or "pkcs7"):gsub("[%-_ ]", ""))
	if normalized == "pkcs" or normalized == "pkcspadding" or normalized == "" then
		normalized = "pkcs7"
	end
	assert(normalized == "pkcs7" or normalized == "none" or normalized == "iso7816",
		"invalid padding '" .. tostring(padding) .. "'")
	return normalized
end

local function vectorBlock(vector)
	if vector == nil or vector == "" then
		return { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 }
	end
	return blockOf(vector, 0)
end

local function base64Bytes(value)
	if #value % 4 ~= 0 then
		return nil
	end
	local ok, decoded = pcall(base64Decode, value)
	return ok and decoded or nil
end

local function aesKeyBytes(value, context)
	value = tostring(value)
	local function key_sized(candidate)
		local length = #candidate
		return length == 16 or length == 24 or length == 32
	end
	local decoded = base64Bytes(value)
	if decoded and key_sized(decoded) then
		return decoded
	end
	if key_sized(value) then
		return value
	end
	error("invalid argument to '" .. context .. "' (AES key must be 16, 24 or 32 bytes, or that many in base64)", 3)
end

local function aesIvBytes(value, context)
	if value == nil or value == "" then
		return nil
	end
	value = tostring(value)
	local decoded = base64Bytes(value)
	local source = (decoded and #decoded >= 16) and decoded or value
	if #source < 16 then
		error("invalid argument to '" .. context .. "' (the initialization vector must be at least 16 bytes)", 3)
	end
	return source:sub(1, 16)
end

local function aesCipher(data, key, vector, mode, padding, encrypting, context)
	assert(type(data) == "string", "invalid argument #1 to '" .. context .. "' (string expected, got " .. type(data) .. ")")
	local resolved = aesResolveMode(mode)
	local expanded, rounds = aesExpandKey(aesKeyBytes(key, context))
	local block_modes = resolved == "ECB" or resolved == "CBC"

	local used, body = nil, data
	if not encrypting then
		body = base64Bytes(data) or data
	end
	if resolved ~= "ECB" then
		used = aesIvBytes(vector, context)
		if encrypting and not used then
			used = crypt.random(16)
		end
	end

	if block_modes and encrypting then
		body = pad(body, padding)
	elseif block_modes and #body % 16 ~= 0 then
		error("invalid argument to '" .. context .. "' (the " .. resolved .. " mode needs a multiple of 16 bytes, got " .. #body .. ")", 3)
	end
	local result = aesTransform(body, expanded, rounds, resolved, vectorBlock(used), encrypting)
	if block_modes and not encrypting then
		result = unpad(result, padding)
	end
	return result, used
end

function crypt.encrypt(data, key, vector, mode)
	local cipher, used = aesCipher(data, key, vector, mode, "pkcs7", true, "encrypt")
	cipher = base64Encode(cipher)
	if used == nil then
		return cipher
	end
	return cipher, base64Encode(used)
end

function crypt.decrypt(data, key, vector, mode)
	return (aesCipher(data, key, vector, mode, "pkcs7", false, "decrypt"))
end

local function cryptEncryptLegacy(key, vector, mode, padding, data)
	local resolved = aesResolveMode(mode)
	local used = nil
	if resolved ~= "ECB" then
		used = aesIvBytes(vector, "cryptencrypt") or crypt.random(16)
	end
	local expanded, rounds = aesExpandKey(aesKeyBytes(key, "cryptencrypt"))
	local body = base64Decode(tostring(data))
	if resolved == "ECB" or resolved == "CBC" then
		body = pad(body, aesResolvePadding(padding))
	end
	local cipher = base64Encode(aesTransform(body, expanded, rounds, resolved, vectorBlock(used), true))
	if used == nil then
		return cipher
	end
	return cipher, base64Encode(used)
end

local function cryptDecryptLegacy(key, vector, mode, padding, data)
	local resolved = aesResolveMode(mode)
	local used = nil
	if resolved ~= "ECB" then
		used = aesIvBytes(vector, "cryptdecrypt")
	end
	local expanded, rounds = aesExpandKey(aesKeyBytes(key, "cryptdecrypt"))
	local body = aesTransform(base64Decode(tostring(data)), expanded, rounds, resolved, vectorBlock(used), false)
	if resolved == "ECB" or resolved == "CBC" then
		body = unpad(body, aesResolvePadding(padding))
	end
	return body
end

local function lz4EmitExtra(output, value)
	local remaining = value
	while remaining >= 255 do
		output[#output + 1] = string.char(255)
		remaining -= 255
	end
	output[#output + 1] = string.char(remaining)
end

local function lz4EmitSequence(output, literals, offset, matchLength)
	local literalLength = #literals
	local matchCode = matchLength and (matchLength - 4) or 0
	local token = math.min(literalLength, 15) * 16 + math.min(matchCode, 15)
	output[#output + 1] = string.char(token)
	if literalLength >= 15 then
		lz4EmitExtra(output, literalLength - 15)
	end
	output[#output + 1] = literals
	if offset then
		output[#output + 1] = string.char(offset % 256, math.floor(offset / 256) % 256)
		if matchCode >= 15 then
			lz4EmitExtra(output, matchCode - 15)
		end
	end
end

local function lz4Hash(data, position)
	local first, second, third, fourth = data:byte(position, position + 3)
	return ((((first * 31 + second) * 31 + third) * 31 + fourth) % 4096)
end

local function lz4Compress(data)
	assert(type(data) == "string" and #data <= 10 * 1024 * 1024, "expected string up to 10Mb")
	local length = #data
	if length == 0 then
		return ""
	end
	local output = {}
	if length < 13 then
		lz4EmitSequence(output, data, nil, nil)
		return table.concat(output)
	end
	local positions = {}
	local anchor = 1
	local index = 1
	local lastStart = length - 11
	while index <= lastStart do
		local hash = lz4Hash(data, index)
		local candidate = positions[hash]
		positions[hash] = index
		if candidate ~= nil and candidate < index and index - candidate <= 65535 and data:sub(candidate, candidate + 3) == data:sub(index, index + 3) then
			local matchLength = 4
			local maxMatch = length - 5 - index + 1
			while matchLength < maxMatch and data:byte(candidate + matchLength) == data:byte(index + matchLength) do
				matchLength += 1
			end
			lz4EmitSequence(output, data:sub(anchor, index - 1), index - candidate, matchLength)
			index += matchLength
			anchor = index
			for position = index - 2, index - 1 do
				if position >= 1 and position + 3 <= length then
					positions[lz4Hash(data, position)] = position
				end
			end
		else
			index += 1
		end
	end
	lz4EmitSequence(output, data:sub(anchor, length), nil, nil)
	return table.concat(output)
end

local function lz4Decompress(data, size)
	assert(type(data) == "string", "expected string")
	assert(type(size) == "number" and size >= 0 and size <= 10 * 1024 * 1024 and size % 1 == 0, "expected uncompressed size up to 10 MiB")
	local output = {}
	local position = 1
	while position <= #data do
		local token = data:byte(position)
		position += 1
		local literalLength = bit32.rshift(token, 4)
		if literalLength == 15 then
			while true do
				local extra = data:byte(position)
				position += 1
				assert(extra ~= nil, "lz4decompress: corrupt data")
				literalLength += extra
				if extra ~= 255 then
					break
				end
			end
		end
		for index = 0, literalLength - 1 do
			output[#output + 1] = string.char(data:byte(position + index))
		end
		position += literalLength
		if position > #data then
			break
		end
		local first, second = data:byte(position, position + 1)
		assert(first ~= nil and second ~= nil, "lz4decompress: corrupt data")
		local offset = first + second * 256
		position += 2
		local matchLength = bit32.band(token, 15) + 4
		if bit32.band(token, 15) == 15 then
			while true do
				local extra = data:byte(position)
				position += 1
				assert(extra ~= nil, "lz4decompress: corrupt data")
				matchLength += extra
				if extra ~= 255 then
					break
				end
			end
		end
		assert(offset >= 1 and offset <= #output, "lz4decompress: corrupt data")
		local start = #output - offset + 1
		for index = 0, matchLength - 1 do
			output[#output + 1] = output[start + index]
		end
	end
	assert(#output == size, "lz4decompress: corrupt data")
	return table.concat(output)
end

crypt.lz4compress = lz4Compress
crypt.lz4decompress = lz4Decompress
crypt.l4zcompress = lz4Compress
crypt.l4zdecompress = lz4Decompress
crypt.lz4 = { compress = lz4Compress, decompress = lz4Decompress }

bi.addfunc("crypt", crypt)
bi.addfunc("base64", base64Table)
bi.addfunc("base64encode", base64Encode)
bi.addfunc("base64_encode", base64Encode)
bi.addfunc("base64decode", base64Decode)
bi.addfunc("base64_decode", base64Decode)
bi.addfunc("lz4compress", lz4Compress)
bi.addfunc("lz4decompress", lz4Decompress)
bi.addfunc("cryptencrypt", cryptEncryptLegacy)
bi.addfunc("cryptdecrypt", cryptDecryptLegacy)

bi.addfunc("getscripthash", function(script)
	local oksource, source = pcall(function()
		return script.Source
	end)
	if oksource and type(source) == "string" and source ~= "" then
		return sha384(source)
	end
	local getbytecode = bi.getfunc("getscriptbytecode")
	local bytecode = nil
	if type(getbytecode) == "function" then
		bytecode = getbytecode(script)
		if (bytecode == nil or bytecode == "") and script ~= nil then
			local okparent, parent = pcall(function()
				return script.Parent
			end)
			local okclass, kind = pcall(function()
				return script.ClassName
			end)
			if okparent and okclass and parent == nil and (kind == "LocalScript" or kind == "ModuleScript") then
				local okname, originalName = pcall(function()
					return script.Name
				end)
				local unique = "bihash" .. string.gsub(tostring(os.clock()), "%.", "") .. tostring(math.random(100000, 999999))
				local okplace = pcall(function()
					script.Name = unique
					script.Parent = game:GetService("Workspace")
				end)
				if okplace then
					local okbyte, tempbytecode = pcall(getbytecode, script)
					if okbyte then
						bytecode = tempbytecode
					end
				end
				pcall(function()
					script.Parent = nil
				end)
				if okname then
					pcall(function()
						script.Name = originalName
					end)
				end
			end
		end
	end
	if bytecode ~= nil and bytecode ~= "" then
		return sha384(bytecode)
	end
	return nil
end)
