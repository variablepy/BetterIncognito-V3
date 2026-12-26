bi.addfunc("readfile", function(path)
	return bi.base64decode(bi.bridgePost("readfile", { path = path }))
end)

local blockedextensions = {
	"exe", "bat", "cmd", "com", "scr", "ps1", "vbs", "lnk",
	"msi", "js", "jse", "vbe", "wsf", "hta", "dll", "jar",
	"reg", "cpl", "application", "chm", "pyw", "jnlp", "vhd",
	"vhdx", "diagcab", "mst", "website", "xbap", "appref-ms",
	"settingcontent-ms", "library-ms", "searchconnector-ms",
}

local function dangerouspath(path)
	if type(path) ~= "string" or path == "" then
		return true
	end
	if string.find(path, "\0", 1, true) or string.find(path, "..", 1, true) or string.find(path, ":", 1, true) then
		return true
	end
	local cleaned = string.gsub(path, "[%. ]+$", "")
	local ext = string.match(cleaned, "%.([^./\\]+)$")
	if ext and table.find(blockedextensions, string.lower(ext)) then
		return true
	end
	return false
end

bi.addfunc("writefile", function(path, data)
	if dangerouspath(path) then
		error("writefile blocked: unsafe path or file type", 2)
	end
	bi.bridgePost("writefile?path=" .. bi.urlEncode(path), tostring(data or ""))
end)

bi.addfunc("appendfile", function(path, data)
	if dangerouspath(path) then
		error("appendfile blocked: unsafe path or file type", 2)
	end
	bi.bridgePost("appendfile?path=" .. bi.urlEncode(path), tostring(data or ""))
end)

bi.addfunc("isfile", function(path)
	return bi.bridge("isfile", { path = path }) == "true"
end)

bi.addfunc("isfolder", function(path)
	return bi.bridge("isfolder", { path = path }) == "true"
end)

bi.addfunc("makefolder", function(path)
	bi.bridgePost("makefolder", { path = path })
end)

bi.addfunc("delfile", function(path)
	bi.bridgePost("delfile", { path = path })
end)

bi.addfunc("delfolder", function(path)
	bi.bridgePost("delfolder", { path = path })
end)

bi.addfunc("listfiles", function(path, recursive)
	local body = bi.bridge("listfiles", { path = path, recursive = recursive == true })
	if body == nil or body == "" then
		return {}
	end
	return bi.split(body, "[^\n]+")
end)

bi.addfunc("getcustomasset", function(path)
	return bi.bridgePost("getcustomasset", { path = path })
end)

bi.addfunc("loadfile", function(path)
	local source = bi.getfunc("readfile")(path)
	if type(source) ~= "string" then
		return nil, "loadfile could not read " .. tostring(path)
	end
	local chunk, problem = bi.getfunc("loadstring")(source, "=" .. tostring(path))
	if type(chunk) ~= "function" then
		return nil, problem or ("loadfile could not compile " .. tostring(path))
	end
	return chunk
end)

bi.addfunc("dofile", function(path)
	local chunk, problem = bi.getfunc("loadfile")(path)
	if type(chunk) ~= "function" then
		error(problem or ("dofile could not load " .. tostring(path)), 2)
	end
	return chunk()
end)

bi.addfunc("renamefile", function(oldpath, newpath)
	if dangerouspath(newpath) then
		error("renamefile blocked: unsafe path or file type", 2)
	end
	bi.bridgePost("renamefile", { old = oldpath, new = newpath })
end)

bi.addfunc("movefile", function(oldpath, newpath)
	if dangerouspath(newpath) then
		error("movefile blocked: unsafe path or file type", 2)
	end
	bi.bridgePost("movefile", { old = oldpath, new = newpath })
end)
