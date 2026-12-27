bi.addfunc("rconsolecreate", function()
	bi.bridgePost("rconsolecreate")
end, "consolecreate")

bi.addfunc("rconsoledestroy", function()
	bi.bridgePost("rconsoledestroy")
end, "consoledestroy")

bi.addfunc("rconsoleshow", function()
	bi.bridgePost("rconsoleshow")
end, "consoleshow")

bi.addfunc("rconsolehide", function()
	bi.bridgePost("rconsolehide")
end, "consolehide")

bi.addfunc("rconsolehidden", function()
	return bi.bridgePost("rconsolehidden") == "true"
end, "consolehidden")

bi.addfunc("rconsoleprint", function(text)
	assert(type(text) == "string", "rconsoleprint: expected string")
	bi.bridgePost("rconsoleprint", { text = text })
end, "consoleprint")

bi.addfunc("rconsoleinfo", function(text)
	assert(type(text) == "string", "rconsoleinfo: expected string")
	bi.bridgePost("rconsoleinfo", { text = text })
end, "consoleinfo")

bi.addfunc("rconsolewarn", function(text)
	assert(type(text) == "string", "rconsolewarn: expected string")
	bi.bridgePost("rconsolewarn", { text = text })
end, "consolewarn")

bi.addfunc("rconsoleerr", function(text)
	assert(type(text) == "string", "rconsoleerr: expected string")
	bi.bridgePost("rconsoleerr", { text = text })
end, "consoleerr", "rconsoleerror", "consoleerror")

bi.addfunc("rconsolesettitle", function(title)
	assert(type(title) == "string", "rconsolesettitle: expected string")
	bi.bridgePost("rconsolesettitle", { title = title })
end, "rconsolename", "consolesettitle")

bi.addfunc("rconsoleclear", function()
	bi.bridgePost("rconsoleclear")
end, "consoleclear")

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
end, "consoleinput")
