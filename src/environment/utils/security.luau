local blockedservices = {
	ScriptContext = { "AddCoreScriptLocal", "SaveScriptProfilingData" },
	ScriptProfilerService = { "SaveScriptProfilingData" },
	MarketplaceService = {
		"GetRobuxBalance",
		"GetUserSubscriptionDetailsInternalAsync",
		"GetUserSubscriptionStatusAsync",
		"GetUserSubscriptionPaymentHistoryAsync",
		"PerformBulkPurchase",
		"PerformCancelSubscription",
		"PerformPurchase",
		"PerformPurchaseV2",
		"PerformSubscriptionPurchase",
		"PerformSubscriptionPurchaseV2",
		"PerformSubscriptionPurchaseV3Async",
		"PerformSubscriptionPurchaseWithRobuxAsync",
		"PrepareCollectiblesPurchase",
		"PromptBulkPurchase",
		"PromptBundlePurchase",
		"PromptCancelSubscription",
		"PromptCollectiblesPurchase",
		"PromptGamePassPurchase",
		"PromptNativePurchase",
		"PromptNativePurchaseWithContext",
		"PromptNativePurchaseWithLocalPlayer",
		"PromptNativePurchaseWithLocalPlayerWithPaymentSessionId",
		"PromptNativePurchaseWithPaymentSessionId",
		"PromptPremiumPurchase",
		"PromptProductPurchase",
		"PromptPurchase",
		"PromptRobloxPurchase",
		"PromptRobloxSubscriptionPurchase",
		"PromptSubscriptionPurchase",
		"PromptThirdPartyPurchase",
		"PromptVIPServerPurchase",
		"RedeemGamePassFreeTrial",
		"OpenShop",
	},
	Players = { "ReportAbuse", "ReportAbuseV3", "ReportChatAbuse", "ReportAvatarAbuse" },
	Player = { "AddToBlockList", "UpdatePlayerBlocked" },
	BrowserService = {
		"OpenBrowserWindow",
		"ExecuteJavaScript",
		"ReturnToJavaScript",
		"SendCommand",
		"OpenNativeOverlay",
		"OpenWeChatAuthWindow",
		"EmitHybridEvent",
	},
	GuiService = {
		"OpenBrowserWindow",
		"OpenNativeOverlay",
		"BroadcastNotification",
		"SetPurchasePromptIsShown",
	},
	LinkingService = {
		"OpenUrl",
		"DetectUrl",
		"GetAndClearLastPendingUrl",
		"GetLastLuaUrl",
		"IsUrlRegistered",
		"RegisterLuaUrl",
		"StartLuaUrlDelivery",
		"StopLuaUrlDelivery",
		"SupportsSwitchToSettingsApp",
		"SwitchToSettingsApp",
	},
	CoreGui = { "TakeScreenshot", "ToggleRecording" },
	SafetyService = { "TakeScreenshot" },
	AppUpdateService = { "PerformManagedUpdate" },
	OmniRecommendationsService = { "MakeRequest" },
	UGCValidationService = { "FetchAssetWithFormat", "RegisterUGCValidationFunction" },
	OpenCloudService = { "HttpRequestAsync", "InvokeAsync", "GetApiV1", "RegisterOpenCloud" },
	ContentProvider = { "SetBaseUrl" },
	InsertService = { "GetLocalFileContents", "LoadLocalAsset" },
	FileManagerService = { "OpenFolder", "OpenFileInWebBrowser", "RevealFileInFolder", "ListFilesInFolderAsync" },
	FilePickerService = { "PickFilesAsync" },
	WebViewService = { "OpenWindow", "OpenWindowV2", "MutateWindow" },
	VirtualFileSystem = { "WriteAsync", "ReadAsync", "ListAsync" },
	CreatorStoreService = { "PerformCreatorStorePurchase" },
	PermissionsService = { "SetPermissions" },
	PlatformCloudStorageService = { "GetUserDataAsync", "SetUserDataAsync" },
	TextChatService = { "SendUniverseChatMessageAsync", "SendUniverseChatPresetAsync" },
	FriendsCallingService = { "StartCall" },
	SocialService = { "InvokeIrisInvite" },
	LogService = { "ExecuteScript" },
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
		"DeleteVideoCapture",
		"DeleteVideoCaptureAsync",
		"GetCaptureFilePathAsync",
		"GetCaptureSizeAsync",
		"GetCaptureStorageSizeAsync",
		"PromptSaveCapturesToGallery",
		"PromptShareCapture",
		"SaveCaptureToExternalStorage",
		"SaveCapturesToExternalStorageAsync",
		"GetCaptureUploadDataAsync",
		"PostToFeedAsync",
		"RetrieveCaptures",
		"SaveScreenshotCapture",
		"SaveVideoCaptureToExternalStorage",
		"SaveCaptureObjectToExternalStorage",
		"UploadPostAsync",
		"UploadCaptureAndPostMoment",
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
		"SetRequestHandler",
		"Subscribe",
		"SubscribeToProtocolMethodRequest",
		"SubscribeToProtocolMethodResponse",
	},
	AccountService = {
		"GetCredentialsHeaders",
		"GetDeviceAccessToken",
		"GetDeviceIntegrityToken",
		"GetDeviceIntegrityTokenYield",
		"MagicLogin",
	},
	AvatarEditorService = {
		"NoPromptApplyProfileConfiguration",
		"NoPromptCreateOutfit",
		"NoPromptDeleteOutfit",
		"NoPromptRenameOutfit",
		"NoPromptSaveAvatar",
		"NoPromptSaveAvatarThumbnailCustomization",
		"NoPromptSetFavorite",
		"NoPromptUpdateOutfit",
		"PromptAllowInventoryReadAccess",
		"SetAllowInventoryReadAccess",
		"SignalCreateOutfitFailed",
		"SignalCreateOutfitPermissionDenied",
		"SignalDeleteOutfitFailed",
		"SignalDeleteOutfitPermissionDenied",
		"SignalRenameOutfitFailed",
		"SignalRenameOutfitPermissionDenied",
		"SignalSaveAvatarPermissionDenied",
		"SignalSetFavoriteFailed",
		"SignalSetFavoritePermissionDenied",
		"SignalUpdateOutfitFailed",
		"SignalUpdateOutfitPermissionDenied",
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
	openscreenshotsfolder = true,
	openvideosfolder = true,
	load = true,
}

-- Shared denials apply regardless of which protected object exposes the method.
local blockedmethods = {
	closebrowserwindow = true,
	createandsavepropertyset = true,
	emotehybridvideo = true,
	evaluatejavascript = true,
	getbrowsercount = true,
	getfailedrequests = true,
	registertestinterop = true,
	runasync = true,
	scopetime = true,
	setbrowsersize = true,
	setbrowservisible = true,
	starttestsession = true,
	stoptestsession = true,
	takesnapshot = true,
}

local function blockedmethod(key, methods)
	if type(key) ~= "string" then
		return false
	end
	local name = string.lower(key)
	return blockedmethods[name] == true or methods[name] == true
end

local blockedsets = {}
local proxiedservices = { RunService = true, Stats = true, UserSettings = true, UserGameSettings = true }
for name, methods in pairs(blockedservices) do
	local set = {}
	for _, method in ipairs(methods) do
		set[string.lower(method)] = true
	end
	blockedsets[name] = set
	proxiedservices[name] = true
end

local blockeddomains = { "roblox.com", "roproxy.com" }
local servicecache = setmetatable({}, { __mode = "k" })
local _BLOCKED = newproxy(false)

function bi.datamodelblocked(key)
	return blockedmethod(key, blockedgame)
end

function bi.blockservice(name)
	return proxiedservices[name] == true
end

function bi.blockedurl(url)
	if type(url) ~= "string" or url == "" then
		return true
	end
	if not string.match(url, "^https?://") then
		return true
	end
	local host = string.match(url, "^%a+://([^/?#:]+)") or ""
	host = string.lower((string.gsub(host, "^.*@", "")))
	if host == "" or host == "localhost" or host == "127.0.0.1" or host == "::1" then
		return true
	end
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
	meta._cache = {}
	meta.__index = function(_, key)
		local cached = meta._cache[key]
		if cached ~= nil then
			if cached == _BLOCKED then
				error("This method is disabled for security reasons", 2)
			end
			return cached
		end
		local result = nil
		if blockedmethod(key, blocked) then
			meta._cache[key] = _BLOCKED
			error("This method is disabled for security reasons", 2)
		elseif name == "RunService" and key == "IsStudio" then
			result = function()
				return true
			end
		else
			local ok, value = pcall(function()
				return real[key]
			end)
			if not ok then
				result = nil
			elseif key == "Parent" then
				result = gameproxy
			elseif name == "Players" and key == "LocalPlayer" and type(value) ~= "nil" then
				if servicecache[value] == nil then
					local playerproxy = newproxy(true)
					local playermeta = getmetatable(playerproxy)
					local playerblocked = blockedsets["Player"] or {}
					playermeta._cache = {}
					playermeta.__index = function(_, playerkey)
						local pcached = playermeta._cache[playerkey]
						if pcached ~= nil then
							if pcached == _BLOCKED then
								error("This method is disabled for security reasons", 2)
							end
							return pcached
						end
						local playerresult = nil
						if blockedmethod(playerkey, playerblocked) then
							playermeta._cache[playerkey] = _BLOCKED
							error("This method is disabled for security reasons", 2)
						else
							local ok2, playervalue = pcall(function()
								return value[playerkey]
							end)
							if not ok2 then
								playerresult = nil
							elseif type(playervalue) == "function" then
								playerresult = function(_, ...)
									return playervalue(value, ...)
								end
							else
								playerresult = playervalue
							end
						end
						playermeta._cache[playerkey] = playerresult
						return playerresult
					end
					playermeta.__tostring = function()
						return tostring(value)
					end
					servicecache[value] = playerproxy
				end
				result = servicecache[value]
			elseif type(value) == "function" then
				result = function(_, ...)
					return value(real, ...)
				end
			else
				result = value
			end
		end
		meta._cache[key] = result
		return result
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
