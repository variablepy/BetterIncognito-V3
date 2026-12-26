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

local function blockedmethod(key)
	if type(key) ~= "string" then
		return false
	end
	local name = string.lower(key)
	return blockedmethods[name] == true or blockedgame[name] == true
end

for _, methods in pairs(blockedservices) do
	for _, method in ipairs(methods) do
		blockedmethods[string.lower(method)] = true
	end
end

local blockeddomains = { "roblox.com", "roproxy.com" }

function bi.datamodelblocked(key)
	return blockedmethod(key)
end

function bi.methodblocked(key)
	return blockedmethod(key)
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
