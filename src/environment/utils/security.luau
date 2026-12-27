local secType = type
local secTonumber = tonumber
local secIpairs = ipairs
local secFloor = math.floor
local secStringFind = string.find
local secStringLower = string.lower
local secStringMatch = string.match
local secStringSub = string.sub
local secStringGsub = string.gsub

local blockedmethods = {
	"AddCoreScriptLocal",
	"AddToBlockList",
	"BroadcastNotification",
	"Call",
	"CaptureScreenshot",
	"CloseBrowserWindow",
	"CreateAndSavePropertySet",
	"CreatePostAsync",
	"DeleteCapture",
	"DeleteCapturesAsync",
	"DeleteVideoCapture",
	"DeleteVideoCaptureAsync",
	"DetectUrl",
	"EmitHybridEvent",
	"EmoteHybridVideo",
	"EvaluateJavaScript",
	"ExecuteJavaScript",
	"ExecuteScript",
	"FetchAssetWithFormat",
	"GetAndClearLastPendingUrl",
	"GetApiV1",
	"GetAsync",
	"GetAsyncFullUrl",
	"GetBrowserCount",
	"GetCaptureFilePathAsync",
	"GetCaptureSizeAsync",
	"GetCaptureStorageSizeAsync",
	"GetCaptureUploadDataAsync",
	"GetCredentialsHeaders",
	"GetDeviceAccessToken",
	"GetDeviceIntegrityToken",
	"GetDeviceIntegrityTokenYield",
	"GetFailedRequests",
	"GetLast",
	"GetLastLuaUrl",
	"GetLocalFileContents",
	"GetMessageId",
	"GetProtocolMethodRequestMessageId",
	"GetProtocolMethodResponseMessageId",
	"GetRobuxBalance",
	"GetUserDataAsync",
	"GetUserSubscriptionDetailsInternalAsync",
	"GetUserSubscriptionPaymentHistoryAsync",
	"GetUserSubscriptionStatusAsync",
	"HttpRequestAsync",
	"InvokeAsync",
	"InvokeIrisInvite",
	"IsUrlRegistered",
	"ListAsync",
	"ListFilesInFolderAsync",
	"Load",
	"LoadLocalAsset",
	"MagicLogin",
	"MakeRequest",
	"MutateWindow",
	"NoPromptApplyProfileConfiguration",
	"NoPromptCreateOutfit",
	"NoPromptDeleteOutfit",
	"NoPromptRenameOutfit",
	"NoPromptSaveAvatar",
	"NoPromptSaveAvatarThumbnailCustomization",
	"NoPromptSetFavorite",
	"NoPromptUpdateOutfit",
	"OpenBrowserWindow",
	"OpenFileInWebBrowser",
	"OpenFolder",
	"OpenInBrowser_DONOTUSE",
	"OpenNativeOverlay",
	"OpenScreenshotsFolder",
	"OpenShop",
	"OpenUrl",
	"OpenVideosFolder",
	"OpenWeChatAuthWindow",
	"OpenWindow",
	"OpenWindowV2",
	"PerformBulkPurchase",
	"PerformCancelSubscription",
	"PerformCreateOutfitWithDescription",
	"PerformCreatorStorePurchase",
	"PerformDeleteOutfit",
	"PerformManagedUpdate",
	"PerformPurchase",
	"PerformPurchaseV2",
	"PerformRenameOutfit",
	"PerformSaveAvatarWithDescription",
	"PerformSetFavorite",
	"PerformSubscriptionPurchase",
	"PerformSubscriptionPurchaseV2",
	"PerformSubscriptionPurchaseV3Async",
	"PerformSubscriptionPurchaseWithRobuxAsync",
	"PerformUpdateOutfit",
	"PickFilesAsync",
	"PostAsync",
	"PostAsyncFullUrl",
	"PostToFeedAsync",
	"PrepareCollectiblesPurchase",
	"PromptAllowInventoryReadAccess",
	"PromptBulkPurchase",
	"PromptBundlePurchase",
	"PromptCancelSubscription",
	"PromptCollectiblesPurchase",
	"PromptCreateOutfit",
	"PromptDeleteOutfit",
	"PromptGamePassPurchase",
	"PromptImportFile",
	"PromptImportFiles",
	"PromptNativePurchase",
	"PromptNativePurchaseWithContext",
	"PromptNativePurchaseWithLocalPlayer",
	"PromptNativePurchaseWithLocalPlayerWithPaymentSessionId",
	"PromptNativePurchaseWithPaymentSessionId",
	"PromptPremiumPurchase",
	"PromptProductPurchase",
	"PromptPurchase",
	"PromptRenameOutfit",
	"PromptRobloxPurchase",
	"PromptRobloxSubscriptionPurchase",
	"PromptSaveAvatar",
	"PromptSaveCapturesToGallery",
	"PromptSetFavorite",
	"PromptShareCapture",
	"PromptSubscriptionPurchase",
	"PromptThirdPartyPurchase",
	"PromptUpdateOutfit",
	"PromptVIPServerPurchase",
	"Publish",
	"PublishProtocolMethodRequest",
	"PublishProtocolMethodResponse",
	"ReadAsync",
	"RedeemGamePassFreeTrial",
	"RegisterLuaUrl",
	"RegisterOpenCloud",
	"RegisterTestInterop",
	"RegisterUGCValidationFunction",
	"ReportAbuse",
	"ReportAbuseV3",
	"ReportAvatarAbuse",
	"ReportChatAbuse",
	"RequestAsync",
	"RequestInternal",
	"RequestLimitedAsync",
	"RetrieveCaptures",
	"ReturnToJavaScript",
	"RevealFileInFolder",
	"Run",
	"RunAsync",
	"SaveCaptureObjectToExternalStorage",
	"SaveCapturesToExternalStorageAsync",
	"SaveCaptureToExternalStorage",
	"SaveScreenshotCapture",
	"SaveScriptProfilingData",
	"SaveVideoCaptureToExternalStorage",
	"ScopeTime",
	"SendCommand",
	"SendUniverseChatMessageAsync",
	"SendUniverseChatPresetAsync",
	"SetAllowInventoryReadAccess",
	"SetBaseUrl",
	"SetBrowserSize",
	"SetBrowserVisible",
	"SetPermissions",
	"SetPurchasePromptIsShown",
	"SetRequestHandler",
	"SetUserDataAsync",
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
	"StartCall",
	"StartLuaUrlDelivery",
	"StartTestSession",
	"StopLuaUrlDelivery",
	"StopTestSession",
	"Subscribe",
	"SubscribeToProtocolMethodRequest",
	"SubscribeToProtocolMethodResponse",
	"SupportsSwitchToSettingsApp",
	"SwitchToSettingsApp",
	"TakeScreenshot",
	"TakeSnapshot",
	"ToggleRecording",
	"TryInstallPlugin",
	"UninstallPlugin",
	"UpdatePlayerBlocked",
	"UploadCaptureAndPostMoment",
	"UploadPostAsync",
	"WriteAsync",
}

local blockedlookup = {}
for _, method in secIpairs(blockedmethods) do
	blockedlookup[secStringLower(method)] = true
end

local nulbyte = string.char(0)

local function blockedmethod(key)
	if secType(key) ~= "string" then
		return false
	end
	if secStringFind(key, nulbyte, 1, true) then
		return true
	end
	return blockedlookup[secStringLower(key)] == true
end

local blockeddomains = { "roblox.com", "roproxy.com" }

local function parseipv4(host)
	local parts = {}
	local cursor = 1
	while true do
		local dot = secStringFind(host, ".", cursor, true)
		if dot == nil then
			parts[#parts + 1] = secStringSub(host, cursor)
			break
		end
		parts[#parts + 1] = secStringSub(host, cursor, dot - 1)
		if #parts >= 4 then
			return nil
		end
		cursor = dot + 1
	end
	if #parts < 1 or #parts > 4 then
		return nil
	end
	local values = {}
	for index = 1, #parts do
		local part = parts[index]
		if part == "" then
			return nil
		end
		local value = nil
		if secStringMatch(part, "^0[xX]%x+$") then
			value = secTonumber(secStringSub(part, 3), 16)
		elseif secStringMatch(part, "^%d+$") then
			if #part > 1 and secStringSub(part, 1, 1) == "0" then
				if not secStringMatch(part, "^0[0-7]+$") then
					return nil
				end
				value = secTonumber(secStringSub(part, 2), 8)
			else
				value = secTonumber(part, 10)
			end
		else
			return nil
		end
		if value == nil then
			return nil
		end
		values[index] = value
	end
	for index = 1, #values - 1 do
		if values[index] > 255 then
			return nil
		end
	end
	local limit = 256 ^ (5 - #values) - 1
	if values[#values] > limit then
		return nil
	end
	local total = values[#values]
	for index = 1, #values - 1 do
		total = total + values[index] * (256 ^ (4 - index))
	end
	return total
end

local function blockedipv4(value)
	local first = secFloor(value / 16777216) % 256
	local second = secFloor(value / 65536) % 256
	if first == 0 or first == 10 or first == 127 then
		return true
	end
	if first == 100 and second >= 64 and second <= 127 then
		return true
	end
	if first == 169 and second == 254 then
		return true
	end
	if first == 172 and second >= 16 and second <= 31 then
		return true
	end
	if first == 192 and second == 168 then
		return true
	end
	if first >= 224 then
		return true
	end
	return false
end

local function parseipv6(host)
	if not secStringFind(host, ":", 1, true) then
		return nil
	end
	local double = secStringFind(host, "::", 1, true)
	if double ~= nil and secStringFind(host, "::", double + 1, true) ~= nil then
		return nil
	end
	local function parseside(side)
		local groups = {}
		if side == "" then
			return groups
		end
		local cursor = 1
		while true do
			local colon = secStringFind(side, ":", cursor, true)
			local piece = colon and secStringSub(side, cursor, colon - 1) or secStringSub(side, cursor)
			if piece == "" then
				return nil
			end
			if secStringFind(piece, ".", 1, true) then
				local value = parseipv4(piece)
				if value == nil then
					return nil
				end
				groups[#groups + 1] = secFloor(value / 65536) % 65536
				groups[#groups + 1] = value % 65536
			else
				if not secStringMatch(piece, "^%x%x?%x?%x?$") then
					return nil
				end
				groups[#groups + 1] = secTonumber(piece, 16)
			end
			if colon == nil then
				break
			end
			cursor = colon + 1
		end
		return groups
	end
	if double ~= nil then
		local left = parseside(secStringSub(host, 1, double - 1))
		local right = parseside(secStringSub(host, double + 2))
		if left == nil or right == nil or #left + #right > 8 then
			return nil
		end
		local groups = {}
		for index = 1, #left do
			groups[#groups + 1] = left[index]
		end
		for _ = 1, 8 - #left - #right do
			groups[#groups + 1] = 0
		end
		for index = 1, #right do
			groups[#groups + 1] = right[index]
		end
		return groups
	end
	local groups = parseside(host)
	if groups == nil or #groups ~= 8 then
		return nil
	end
	return groups
end

local function blockedipv6(groups)
	local allzero = true
	for index = 1, 8 do
		if groups[index] ~= 0 then
			allzero = false
			break
		end
	end
	if allzero then
		return true
	end
	local loopback = true
	for index = 1, 7 do
		if groups[index] ~= 0 then
			loopback = false
			break
		end
	end
	if loopback and groups[8] == 1 then
		return true
	end
	local first = groups[1]
	if (first >= 0xfc00 and first <= 0xfdff) or (first >= 0xfe80 and first <= 0xfebf) or first >= 0xff00 then
		return true
	end
	if groups[1] == 0 and groups[2] == 0 and groups[3] == 0 and groups[4] == 0 and groups[5] == 0 and (groups[6] == 0 or groups[6] == 0xffff) then
		local value = groups[7] * 65536 + groups[8]
		if blockedipv4(value) then
			return true
		end
	end
	return false
end

local function blockedhost(host)
	if host == "" then
		return true
	end
	if secStringFind(host, "%", 1, true) then
		return true
	end
	host = secStringLower(host)
	host = secStringGsub(host, "%.+$", "")
	if host == "" then
		return true
	end
	if secStringFind(host, ":", 1, true) then
		local groups = parseipv6(host)
		if groups == nil then
			return true
		end
		return blockedipv6(groups)
	end
	local ipv4 = parseipv4(host)
	if ipv4 ~= nil then
		return blockedipv4(ipv4)
	end
	if host == "localhost" or host == "localhost.localdomain" or host == "ip6-localhost" or host == "ip6-loopback" then
		return true
	end
	if secStringSub(host, -10) == ".localhost" then
		return true
	end
	if secStringSub(host, -6) == ".local" then
		return true
	end
	if secStringSub(host, -12) == ".localdomain" then
		return true
	end
	for _, domain in secIpairs(blockeddomains) do
		if host == domain or secStringSub(host, -(#domain + 1)) == "." .. domain then
			return true
		end
	end
	return false
end

function bi.datamodelblocked(key)
	return blockedmethod(key)
end

function bi.methodblocked(key)
	return blockedmethod(key)
end

function bi.blockedurl(url)
	if secType(url) ~= "string" or url == "" then
		return true
	end
	if secStringFind(url, nulbyte, 1, true) then
		return true
	end
	if secStringFind(url, "[%c%s]") or secStringFind(url, "\\", 1, true) then
		return true
	end
	local scheme, authority = secStringMatch(url, "^([%a][%w%+%-%.]*)://([^/?#]*)")
	if scheme == nil or authority == nil then
		return true
	end
	scheme = secStringLower(scheme)
	if scheme ~= "http" and scheme ~= "https" then
		return true
	end
	authority = secStringGsub(authority, "^.*@", "")
	if authority == "" then
		return true
	end
	local host = nil
	if secStringSub(authority, 1, 1) == "[" then
		local inside, rest = secStringMatch(authority, "^%[([^%]]+)%](.*)$")
		if inside == nil then
			return true
		end
		if rest ~= "" and not secStringMatch(rest, "^:%d+$") then
			return true
		end
		host = inside
	else
		if secStringFind(authority, "[%[%]]") then
			return true
		end
		local colon = secStringFind(authority, ":", 1, true)
		if colon ~= nil then
			host = secStringSub(authority, 1, colon - 1)
			local rest = secStringSub(authority, colon + 1)
			if not secStringMatch(rest, "^%d+$") then
				return true
			end
		else
			host = authority
		end
		if host == nil or host == "" then
			return true
		end
	end
	return blockedhost(host)
end
