getgenv().eUNCDebug = {
    ["printindividualresults"] = true,
    ["printsubtests"] = true,
    ["printsubtestdetails"] = false,
    ["printtestdetails"] = false,
    ["delaybetweentests"] = 0,
    ["printtesttimetaken"] = false,
    ["savetodevice"] = false,
}

loadstring(game:HttpGet("https://raw.githubusercontent.com/EnhancedUNC/eUNC/main/src/main.lua"))()
