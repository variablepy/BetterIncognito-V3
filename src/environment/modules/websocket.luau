do
local sfind = string.find
local ssub = string.sub
local smatch = string.match
local slower = string.lower
local sgsub = string.gsub
local tclone = table.clone
local tfind = table.find
local tremove = table.remove
local tpack = table.pack
local tunpack = table.unpack
local typefn = type
local assertfn = assert
local errorfn = error
local pcallfn = pcall
local tostringfn = tostring
local tonumberfn = tonumber
local rawgetfn = rawget
local rawsetfn = rawset
local setmetatablefn = setmetatable
local taskfn = task
local coroutinefn = coroutine
local canyield = coroutine.isyieldable
local mmin = math.min
local mhuge = math.huge

local connections = {}
local connectionState = setmetatablefn({}, { __mode = "k" })
local signalState = setmetatablefn({}, { __mode = "k" })
local signalMeta = {}
signalMeta.__index = signalMeta

local function report(message)
	if typefn(warn) == "function" then
		warn(message)
	end
end

local function invokeCallback(callback, ...)
	local ok, problem = pcallfn(callback, ...)
	if not ok then
		report("WebSocket callback error: " .. tostringfn(problem))
	end
end

local function resumeWaiter(thread, ...)
	if taskfn ~= nil and taskfn.spawn ~= nil then
		local ok, problem = pcallfn(taskfn.spawn, thread, ...)
		if not ok then
			report("WebSocket waiter resume failed: " .. tostringfn(problem))
		end
	else
		pcallfn(coroutinefn.resume, thread, ...)
	end
end

local function getSignalState(self)
	local state = signalState[self]
	if state == nil then
		errorfn("invalid WebSocket signal", 2)
	end
	return state
end

local function removeWaiter(waiters, waiter)
	local index = tfind(waiters, waiter)
	if index ~= nil then
		tremove(waiters, index)
	end
end

function signalMeta:Connect(callback)
	local state = getSignalState(self)
	if state.destroyed then
		errorfn("WebSocket signal has been destroyed", 2)
	end
	assertfn(typefn(callback) == "function", "WebSocket: expected function")
	local entry = { callback = callback, active = true }
	state.handlers[#state.handlers + 1] = entry
	return {
		Disconnect = function()
			if not entry.active then
				return
			end
			entry.active = false
			local index = tfind(state.handlers, entry)
			if index ~= nil then
				tremove(state.handlers, index)
			end
		end,
	}
end

function signalMeta:Once(callback)
	assertfn(typefn(callback) == "function", "WebSocket: expected function")
	local handle
	local wrapper = function(...)
		if handle ~= nil then
			handle.Disconnect()
		end
		callback(...)
	end
	handle = self:Connect(wrapper)
	return handle
end

function signalMeta:Wait(timeout)
	local state = getSignalState(self)
	if state.destroyed then
		errorfn("WebSocket signal has been destroyed", 2)
	end
	if typefn(canyield) == "function" and not canyield() then
		errorfn("WebSocketSignal:Wait: cannot yield from this thread", 2)
	end
	local waitfor = nil
	if timeout ~= nil then
		waitfor = tonumberfn(timeout)
		if waitfor == nil or waitfor ~= waitfor or waitfor < 0 or waitfor == mhuge then
			errorfn("WebSocketSignal:Wait: invalid timeout", 2)
		end
	end
	local waiter = { thread = coroutinefn.running(), active = true }
	state.waiters[#state.waiters + 1] = waiter
	local timer = nil
	if waitfor ~= nil then
		if taskfn == nil or taskfn.delay == nil then
			removeWaiter(state.waiters, waiter)
			errorfn("WebSocketSignal:Wait: timeout unavailable", 2)
		end
		timer = taskfn.delay(waitfor, function()
			if not waiter.active then
				return
			end
			waiter.active = false
			removeWaiter(state.waiters, waiter)
			resumeWaiter(waiter.thread)
		end)
	end
	local results = tpack(coroutinefn.yield())
	waiter.active = false
	if timer ~= nil then
		pcallfn(taskfn.cancel, timer)
	end
	removeWaiter(state.waiters, waiter)
	return tunpack(results, 1, results.n)
end

function signalMeta:Fire(...)
	local state = getSignalState(self)
	if state.destroyed then
		return
	end
	local pending = state.waiters
	state.waiters = {}
	for index = 1, #pending do
		local waiter = pending[index]
		if waiter.active then
			waiter.active = false
			resumeWaiter(waiter.thread, ...)
		end
	end
	local snapshot = tclone(state.handlers)
	for index = 1, #snapshot do
		local entry = snapshot[index]
		if entry.active then
			if taskfn ~= nil and taskfn.spawn ~= nil then
				taskfn.spawn(invokeCallback, entry.callback, ...)
			else
				invokeCallback(entry.callback, ...)
			end
		end
	end
end

function signalMeta:DisconnectAll()
	local state = getSignalState(self)
	local handlers = state.handlers
	for index = 1, #handlers do
		handlers[index].active = false
	end
	state.handlers = {}
end

function signalMeta:Destroy()
	local state = getSignalState(self)
	if state.destroyed then
		return
	end
	state.destroyed = true
	self:DisconnectAll()
	local waiters = state.waiters
	state.waiters = {}
	for index = 1, #waiters do
		local waiter = waiters[index]
		if waiter.active then
			waiter.active = false
			resumeWaiter(waiter.thread)
		end
	end
end

local function newWsSignal()
	local signal = setmetatablefn({}, signalMeta)
	signalState[signal] = { handlers = {}, waiters = {}, destroyed = false }
	return signal
end

local function decodeWsRecords(body)
	if typefn(body) ~= "string" then
		return nil, "invalid record body"
	end
	local records = {}
	local position = 1
	local total = #body
	while position <= total do
		local kindEnd = sfind(body, "\n", position, true)
		if kindEnd == nil then
			return nil, "truncated record header"
		end
		local lengthEnd = sfind(body, "\n", kindEnd + 1, true)
		if lengthEnd == nil then
			return nil, "truncated record header"
		end
		local kindText = ssub(body, position, kindEnd - 1)
		local lengthText = ssub(body, kindEnd + 1, lengthEnd - 1)
		if not smatch(kindText, "^%d+$") or not smatch(lengthText, "^%d+$") then
			return nil, "invalid record header"
		end
		local kind = tonumberfn(kindText)
		local length = tonumberfn(lengthText)
		if kind == nil or length == nil or kind < 0 or length < 0 then
			return nil, "invalid record header"
		end
		local dataStart = lengthEnd + 1
		local remaining = total - lengthEnd
		if length > remaining then
			return nil, "truncated record payload"
		end
		local data = ""
		if length > 0 then
			data = ssub(body, dataStart, dataStart + length - 1)
		end
		records[#records + 1] = { kind = kind, data = data }
		position = dataStart + length
	end
	return records
end

local function wsCall(operation, payload, timeout)
	local body, code = env.httpPost("/fs/" .. operation, payload, timeout)
	if body == nil then
		return nil, tostringfn(code), nil
	end
	if code ~= 200 then
		return nil, body ~= "" and body or ("the bridge returned " .. tostringfn(code)), code
	end
	return body, nil, 200
end

local function validateUrl(url)
	assertfn(typefn(url) == "string" and #url > 0, "WebSocket.connect: url expected")
	if sfind(url, "[%c%s]") then
		errorfn("WebSocket.connect: invalid url", 2)
	end
	local scheme = smatch(url, "^([%a][%w%+%-%.]*)://")
	if scheme == nil then
		errorfn("WebSocket.connect: a ws:// or wss:// url is expected", 2)
	end
	local lowered = slower(scheme)
	if lowered ~= "ws" and lowered ~= "wss" then
		errorfn("WebSocket.connect: a ws:// or wss:// url is expected", 2)
	end
	local rest = ssub(url, #scheme + 4)
	local authority = smatch(rest, "^([^/?#]*)")
	if authority == nil or authority == "" then
		errorfn("WebSocket.connect: the url has no host", 2)
	end
	local probe = (lowered == "wss" and "https://" or "http://") .. rest
	if typefn(env.blockedurl) == "function" and env.blockedurl(probe) then
		errorfn("WebSocket.connect: the url is blocked", 2)
	end
	return url
end

local connectionMeta = {
	__index = function(self, key)
		local state = connectionState[self]
		if state == nil then
			return nil
		end
		if key == "Id" then
			return state.id
		elseif key == "Closed" then
			return state.finalized
		elseif key == "OnMessage" then
			return state.onmessage
		elseif key == "OnClose" then
			return state.onclose
		elseif key == "OnError" then
			return state.onerror
		elseif key == "Send" then
			return state.send
		elseif key == "Close" then
			return state.close
		end
		return rawgetfn(self, key)
	end,
	__newindex = function(self, key, value)
		if key == "Id" or key == "Closed" or key == "OnMessage" or key == "OnClose" or key == "OnError" or key == "Send" or key == "Close" then
			errorfn("WebSocketConnection." .. tostringfn(key) .. " is read-only", 2)
		end
		rawsetfn(self, key, value)
	end,
}

local function closeRemote(id, wait)
	if wait then
		pcallfn(wsCall, "ws_close", id, 30)
	elseif taskfn ~= nil and taskfn.spawn ~= nil then
		taskfn.spawn(function()
			pcallfn(wsCall, "ws_close", id, 30)
		end)
	else
		pcallfn(wsCall, "ws_close", id, 30)
	end
end

local function finalize(state, errorMessage, waitClose, skipRemote)
	if state.finalized then
		return false
	end
	state.finalized = true
	if connections[state.id] == state then
		connections[state.id] = nil
	end
	if errorMessage ~= nil then
		state.onerror:Fire(tostringfn(errorMessage))
	end
	state.onclose:Fire()
	if not skipRemote then
		closeRemote(state.id, waitClose)
	end
	return true
end

local function pollOnce(state)
	if state.finalized then
		return
	end
	if connections[state.id] ~= state then
		finalize(state, "WebSocket: the connection was superseded", false, true)
		return
	end
	local body, problem, status = wsCall("ws_poll", state.id, 30)
	if state.finalized then
		return
	end
	if connections[state.id] ~= state then
		finalize(state, "WebSocket: the connection was superseded", false, true)
		return
	end
	if body == nil then
		if status == 404 then
			finalize(state, problem or "WebSocket: the connection is not open", false)
			return
		end
		state.pollFailures += 1
		if state.pollFailures == 1 then
			state.onerror:Fire(tostringfn(problem or "the bridge request failed"))
		end
		if state.pollFailures >= 5 then
			finalize(state, nil, false)
			return
		end
		state.pollDelay = mmin(state.pollDelay * 2, 1)
		return
	end
	state.pollFailures = 0
	state.pollDelay = 0.05
	if #body == 0 then
		return
	end
	local records, decodeProblem = decodeWsRecords(body)
	if records == nil then
		finalize(state, "WebSocket: " .. tostringfn(decodeProblem), false)
		return
	end
	for index = 1, #records do
		if state.finalized then
			return
		end
		local record = records[index]
		if record.kind == 1 or record.kind == 2 then
			state.onmessage:Fire(record.data)
		elseif record.kind == 3 then
			finalize(state, nil, false)
			return
		elseif record.kind == 4 then
			local message = record.data ~= "" and record.data or "WebSocket: the connection failed"
			finalize(state, message, false)
			return
		end
	end
end

local function startPolling(state)
	if state.polling or state.finalized then
		return
	end
	if taskfn == nil or taskfn.spawn == nil or taskfn.wait == nil then
		errorfn("WebSocket: task scheduler unavailable", 2)
	end
	state.polling = true
	taskfn.spawn(function()
		local ok, problem = pcallfn(function()
			while not state.finalized do
				taskfn.wait(state.pollDelay)
				if state.finalized then
					break
				end
				pollOnce(state)
			end
		end)
		state.polling = false
		if not ok and not state.finalized then
			finalize(state, "WebSocket: poll failed: " .. tostringfn(problem), false)
		end
	end)
end

local function websocketConnect(url)
	validateUrl(url)
	local id, problem = wsCall("ws_connect", url, 45)
	if id == nil then
		errorfn("WebSocket.connect: " .. tostringfn(problem), 2)
	end
	id = sgsub(tostringfn(id), "%s+$", "")
	if not smatch(id, "^%d+$") then
		errorfn("WebSocket.connect: invalid connection id", 2)
	end
	local state = {
		id = id,
		finalized = false,
		polling = false,
		pollFailures = 0,
		pollDelay = 0.05,
		onmessage = newWsSignal(),
		onclose = newWsSignal(),
		onerror = newWsSignal(),
	}
	state.send = function(selfOrData, data)
		if selfOrData == nil or connectionState[selfOrData] ~= state then
			if data ~= nil then
				errorfn("WebSocket:Send: invalid receiver", 2)
			end
			data = selfOrData
		end
		assertfn(typefn(data) == "string", "WebSocket:Send: string expected")
		if state.finalized then
			errorfn("WebSocket:Send: the connection is not open", 2)
		end
		local ok, sendProblem = wsCall("ws_send", state.id .. "\n" .. data, 30)
		if ok == nil then
			errorfn(tostringfn(sendProblem), 2)
		end
	end
	state.close = function()
		if state.finalized then
			return
		end
		finalize(state, nil, true)
	end
	local prior = connections[id]
	if prior ~= nil and prior ~= state then
		finalize(prior, "WebSocket: the connection was superseded", false, true)
	end
	local connection = setmetatablefn({}, connectionMeta)
	connectionState[connection] = state
	connections[id] = state
	local started, startProblem = pcallfn(startPolling, state)
	if not started then
		finalize(state, "WebSocket.connect: " .. tostringfn(startProblem), false)
		errorfn("WebSocket.connect: " .. tostringfn(startProblem), 2)
	end
	return connection
end

local websocket = {}
websocket.connect = websocketConnect
websocket.Connect = websocketConnect

env.register("WebSocket", websocket, "websocket")
end
