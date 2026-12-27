bi.addfunc("rconsolecreate", function()
	bi.bridgePost("rconsolecreate")
end)

bi.addfunc("rconsoledestroy", function()
	bi.bridgePost("rconsoledestroy")
end)

bi.addfunc("rconsoleshow", function()
	bi.bridgePost("rconsoleshow")
end)

bi.addfunc("rconsolehide", function()
	bi.bridgePost("rconsolehide")
end)

bi.addfunc("rconsolehidden", function()
	return bi.bridgePost("rconsolehidden") == "true"
end)

bi.addfunc("rconsoleprint", function(text)
	assert(type(text) == "string", "rconsoleprint: expected string")
	bi.bridgePost("rconsoleprint", { text = text })
end)

bi.addfunc("rconsoleinfo", function(text)
	assert(type(text) == "string", "rconsoleinfo: expected string")
	bi.bridgePost("rconsoleinfo", { text = text })
end)

bi.addfunc("rconsolewarn", function(text)
	assert(type(text) == "string", "rconsolewarn: expected string")
	bi.bridgePost("rconsolewarn", { text = text })
end)

bi.addfunc("rconsoleerr", function(text)
	assert(type(text) == "string", "rconsoleerr: expected string")
	bi.bridgePost("rconsoleerr", { text = text })
end)

bi.addfunc("rconsolesettitle", function(title)
	assert(type(title) == "string", "rconsolesettitle: expected string")
	bi.bridgePost("rconsolesettitle", { title = title })
end)

bi.addfunc("rconsoleclear", function()
	bi.bridgePost("rconsoleclear")
end)

bi.addfunc("rconsoleinput", function()
	local http = bi.rawgame:GetService("HttpService")
	local id = bi.bridgePost("rconsoleinput", { operation = "start" })
	while true do
		local result = http:JSONDecode(bi.bridgePost("rconsoleinput", { operation = "poll", id = id }))
		if result.error then
			error("rconsoleinput: " .. result.error, 2)
		end
		if result.ready then
			return result.text
		end
		task.wait(0.1)
	end
end)

bi.addfunc("rconsolename", bi.getfunc("rconsolesettitle"))
bi.addfunc("consoleinput", bi.getfunc("rconsoleinput"))
bi.addfunc("consolecreate", bi.getfunc("rconsolecreate"))
bi.addfunc("consoledestroy", bi.getfunc("rconsoledestroy"))
bi.addfunc("consoleshow", bi.getfunc("rconsoleshow"))
bi.addfunc("consolehide", bi.getfunc("rconsolehide"))
bi.addfunc("consolehidden", bi.getfunc("rconsolehidden"))
bi.addfunc("consoleprint", bi.getfunc("rconsoleprint"))
bi.addfunc("consoleinfo", bi.getfunc("rconsoleinfo"))
bi.addfunc("consolewarn", bi.getfunc("rconsolewarn"))
bi.addfunc("consoleerr", bi.getfunc("rconsoleerr"))
bi.addfunc("rconsoleerror", bi.getfunc("rconsoleerr"))
bi.addfunc("consoleerror", bi.getfunc("rconsoleerr"))
bi.addfunc("consolesettitle", bi.getfunc("rconsolesettitle"))
bi.addfunc("consoleclear", bi.getfunc("rconsoleclear"))
