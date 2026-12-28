do
local typefn = type
local errorfn = error
local tostringfn = tostring
local sfind = string.find
local sgsub = string.gsub
local smatch = string.match
local sgmatch = string.gmatch
local slower = string.lower
local ssub = string.sub

local blockedextensions = {
	"exe", "bat", "cmd", "com", "scr", "ps1", "vbs", "lnk",
	"msi", "js", "jse", "vbe", "wsf", "hta", "dll", "jar",
	"reg", "cpl", "application", "chm", "pyw", "jnlp", "vhd",
	"vhdx", "diagcab", "mst", "website", "xbap", "appref-ms",
	"settingcontent-ms", "library-ms", "searchconnector-ms",
}
local blockedlookup = {}
for index = 1, #blockedextensions do
	blockedlookup[blockedextensions[index]] = true
end
blockedextensions = nil

local function dangerouspath(path)
	if typefn(path) ~= "string" or path == "" then
		return true
	end
	if sfind(path, "\0", 1, true) or sfind(path, "..", 1, true) or sfind(path, ":", 1, true) then
		return true
	end
	local last = ssub(path, -1)
	local cleaned = (last == "." or last == " ") and sgsub(path, "[%. ]+$", "") or path
	local ext = smatch(cleaned, "%.([^./\\]+)$")
	return ext ~= nil and blockedlookup[slower(ext)] == true
end

env.register("readfile", function(path)
	return env.base64decode(env.bridgePost("readfile", { path = path }))
end)

env.register("writefile", function(path, data)
	if dangerouspath(path) then
		errorfn("writefile blocked: unsafe path or file type", 2)
	end
	env.bridgePost("writefile?path=" .. env.urlEncode(path), tostringfn(data or ""))
end)

env.register("appendfile", function(path, data)
	if dangerouspath(path) then
		errorfn("appendfile blocked: unsafe path or file type", 2)
	end
	env.bridgePost("appendfile?path=" .. env.urlEncode(path), tostringfn(data or ""))
end)

env.register("isfile", function(path)
	return env.bridgePost("isfile", { path = path }, nil, true) == "true"
end)

env.register("isfolder", function(path)
	return env.bridgePost("isfolder", { path = path }, nil, true) == "true"
end)

env.register("makefolder", function(path)
	env.bridgePost("makefolder", { path = path })
end)

env.register("delfile", function(path)
	env.bridgePost("delfile", { path = path })
end)

env.register("delfolder", function(path)
	env.bridgePost("delfolder", { path = path })
end)

env.register("listfiles", function(path, recursive)
	local body = env.bridgePost("listfiles", { path = path, recursive = recursive == true }, nil, true)
	if body == nil or body == "" then
		return {}
	end
	local files = {}
	for piece in sgmatch(body, "[^\n]+") do
		files[#files + 1] = piece
	end
	return files
end)

env.register("getcustomasset", function(path)
	return env.bridgePost("getcustomasset", { path = path })
end)

env.register("loadfile", function(path)
	local source = env.getfunc("readfile")(path)
	if typefn(source) ~= "string" then
		return nil, "loadfile could not read " .. tostringfn(path)
	end
	local chunk, problem = env.getfunc("loadstring")(source, "=" .. tostringfn(path))
	if typefn(chunk) ~= "function" then
		return nil, problem or ("loadfile could not compile " .. tostringfn(path))
	end
	return chunk
end)

env.register("dofile", function(path)
	local chunk, problem = env.getfunc("loadfile")(path)
	if typefn(chunk) ~= "function" then
		errorfn(problem or ("dofile could not load " .. tostringfn(path)), 2)
	end
	return chunk()
end)

env.register("renamefile", function(oldpath, newpath)
	if dangerouspath(newpath) then
		errorfn("renamefile blocked: unsafe path or file type", 2)
	end
	env.bridgePost("renamefile", { old = oldpath, new = newpath })
end)

env.register("movefile", function(oldpath, newpath)
	if dangerouspath(newpath) then
		errorfn("movefile blocked: unsafe path or file type", 2)
	end
	env.bridgePost("movefile", { old = oldpath, new = newpath })
end)
end
