local blockedservices = {
	ScriptContext = { "AddCoreScriptLocal", "SaveScriptProfilingData" },
	ScriptProfilerService = { "SaveScriptProfilingData" },
	MarketplaceService = {
		"GetRobuxBalance",
		"GetUserSubscriptionDetailsInternalAsync",
		"GetUserSubscriptionStatusAsync",
		"PerformBulkPurchase",
		"PerformCancelSubscription",
		"PerformPurchase",
		"PerformPurchaseV2",
		"PerformSubscriptionPurchase",
		"PerformSubscriptionPurchaseV2",
		"PrepareCollectiblesPurchase",
		"PromptBulkPurchase",
		"PromptBundlePurchase",
		"PromptCancelSubscription",
		"PromptCollectiblesPurchase",
		"PromptGamePassPurchase",
		"PromptNativePurchase",
		"PromptNativePurchaseWithLocalPlayer",
		"PromptPremiumPurchase",
		"PromptProductPurchase",
		"PromptPurchase",
		"PromptRobloxPurchase",
		"PromptSubscriptionPurchase",
		"PromptThirdPartyPurchase",
	},
	Players = { "ReportAbuse", "ReportAbuseV3" },
	CoreGui = { "TakeScreenshot", "ToggleRecording" },
	BrowserService = {
		"OpenBrowserWindow",
		"ExecuteJavaScript",
		"ReturnToJavaScript",
		"SendCommand",
		"OpenNativeOverlay",
		"OpenWeChatAuthWindow",
		"EmitHybridEvent",
	},
	GuiService = { "OpenBrowserWindow" },
	LinkingService = { "OpenUrl" },
	OpenCloudService = { "HttpRequestAsync" },
	HttpService = { "RequestInternal" },
	HttpRbxApiService = {
		"GetAsync",
		"GetAsyncFullUrl",
		"PostAsync",
		"PostAsyncFullUrl",
		"RequestAsync",
		"RequestLimitedAsync",
	},
	TestService = { "Run" },
	CaptureService = {
		"CaptureScreenshot",
		"CreatePostAsync",
		"DeleteCapture",
		"DeleteCapturesAsync",
		"GetCaptureFilePathAsync",
		"SaveCaptureToExternalStorage",
		"SaveCapturesToExternalStorageAsync",
		"GetCaptureUploadDataAsync",
		"PostToFeedAsync",
		"RetrieveCaptures",
		"SaveScreenshotCapture",
	},
	MessageBusService = {
		"Call",
		"GetLast",
		"GetMessageId",
		"GetProtocolMethodRequestMessageId",
		"GetProtocolMethodResponseMessageId",
		"MakeRequest",
		"Publish",
		"PublishProtocolMethodRequest",
		"PublishProtocolMethodResponse",
		"Subscribe",
		"SubscribeToProtocolMethodRequest",
		"SubscribeToProtocolMethodResponse",
	},
	AccountService = {
		"GetCredentialsHeaders",
		"GetDeviceAccessToken",
		"GetDeviceIntegrityToken",
		"GetDeviceIntegrityTokenYield",
	},
	AvatarEditorService = {
		"NoPromptCreateOutfit",
		"NoPromptDeleteOutfit",
		"NoPromptRenameOutfit",
		"NoPromptSaveAvatar",
		"NoPromptSaveAvatarThumbnailCustomization",
		"NoPromptSetFavorite",
		"NoPromptUpdateOutfit",
		"PerformCreateOutfitWithDescription",
		"PerformDeleteOutfit",
		"PerformRenameOutfit",
		"PerformSaveAvatarWithDescription",
		"PerformSetFavorite",
		"PerformUpdateOutfit",
		"PromptCreateOutfit",
		"PromptDeleteOutfit",
		"PromptRenameOutfit",
		"PromptSaveAvatar",
		"PromptSetFavorite",
		"PromptUpdateOutfit",
	},
	StudioService = {
		"OpenInBrowser_DONOTUSE",
		"TryInstallPlugin",
		"PromptImportFile",
		"PromptImportFiles",
		"UninstallPlugin",
	},
}

local blockedgame = {
	OpenScreenshotsFolder = true,
	OpenVideosFolder = true,
	Load = true,
}

local blockedsets = {}
local proxiedservices = { RunService = true, Workspace = true }
for name, methods in pairs(blockedservices) do
	local set = {}
	for _, method in ipairs(methods) do
		set[method] = true
	end
	blockedsets[name] = set
	proxiedservices[name] = true
end

local blockeddomains = { "roblox.com", "roproxy.com" }
local servicecache = setmetatable({}, { __mode = "k" })

function bi.datamodelblocked(key)
	return blockedgame[key] == true
end

function bi.blockservice(name)
	return proxiedservices[name] == true
end

function bi.blockedurl(url)
	if type(url) ~= "string" then
		return false
	end
	local host = string.match(url, "^%a+://([^/?#:]+)") or ""
	host = string.lower((string.gsub(host, "^.*@", "")))
	for _, domain in ipairs(blockeddomains) do
		if host == domain or string.sub(host, -(#domain + 1)) == "." .. domain then
			return true
		end
	end
	return false
end

function bi.serviceproxy(name, real, gameproxy)
	if servicecache[real] ~= nil then
		return servicecache[real]
	end
	local proxy = newproxy(true)
	local meta = getmetatable(proxy)
	local blocked = blockedsets[name] or {}
	meta.__index = function(_, key)
		if blocked[key] then
			return nil
		end
		if name == "RunService" and key == "IsStudio" then
			return function()
				return true
			end
		end
		local ok, value = pcall(function()
			return real[key]
		end)
		if not ok then
			return nil
		end
		if key == "Parent" and value == bi.rawgame then
			return gameproxy
		end
		if type(value) == "function" then
			return function(_, ...)
				return value(real, ...)
			end
		end
		return value
	end
	meta.__newindex = function(_, key, value)
		pcall(function()
			real[key] = value
		end)
	end
	meta.__tostring = function()
		return tostring(real)
	end
	servicecache[real] = proxy
	return proxy
end
