local websocketConnections = {}

local function newWsSignal()
	local handlers = {}
	local waiters = {}
	local signal = {}

	function signal.Connect(_, callback)
		assert(type(callback) == "function", "WebSocket: expected function")
		local entry = { callback = callback, active = true }
		table.insert(handlers, entry)
		return {
			Disconnect = function()
				if not entry.active then
					return
				end
				entry.active = false
				local index = table.find(handlers, entry)
				if index then
					table.remove(handlers, index)
				end
			end,
		}
	end

	function signal.Once(_, callback)
		assert(type(callback) == "function", "WebSocket: expected function")
		local handle
		handle = signal.Connect(nil, function(...)
			handle.Disconnect()
			callback(...)
		end)
		return handle
	end

	function signal.Wait(_)
		local waiter = { thread = coroutine.running() }
		table.insert(waiters, waiter)
		return coroutine.yield()
	end

	function signal.Fire(_, ...)
		local pendingWaiters = waiters
		waiters = {}
		for _, waiter in ipairs(pendingWaiters) do
			task.spawn(waiter.thread, ...)
		end
		for _, entry in ipairs(table.clone(handlers)) do
			if entry.active then
				pcall(entry.callback, ...)
			end
		end
	end

	return signal
end

local function decodeWsRecords(body)
	local records = {}
	local position = 1
	while position <= #body do
		local kindEnd = string.find(body, "\n", position, true)
		if not kindEnd then
			break
		end
		local lengthEnd = string.find(body, "\n", kindEnd + 1, true)
		if not lengthEnd then
			break
		end
		local kind = tonumber(string.sub(body, position, kindEnd - 1)) or 0
		local length = tonumber(string.sub(body, kindEnd + 1, lengthEnd - 1)) or 0
		local data = string.sub(body, lengthEnd + 1, lengthEnd + length)
		position = lengthEnd + length + 1
		table.insert(records, { kind = kind, data = data })
	end
	return records
end

local function wsCall(operation, payload, timeout)
	local body, code = bi.httpPost("/fs/" .. operation, payload, timeout)
	if body == nil then
		return nil, tostring(code)
	end
	if code ~= 200 then
		return nil, body ~= "" and body or ("the bridge returned " .. tostring(code))
	end
	return body
end

local websocket = {}

local function websocketConnect(url)
	assert(type(url) == "string" and #url > 0, "WebSocket.connect: url expected")

	local id, problem = wsCall("ws_connect", url, 15)
	if id == nil then
		error("WebSocket.connect: " .. tostring(problem), 2)
	end
	id = string.gsub(tostring(id), "%s+$", "")

	local connection = {
		Id = id,
		OnMessage = newWsSignal(),
		OnClose = newWsSignal(),
		OnError = newWsSignal(),
	}

	function connection.Send(selfOrData, data)
		local target = selfOrData
		if data == nil and type(selfOrData) == "string" then
			data = selfOrData
			target = connection
		end
		assert(type(data) == "string", "WebSocket:Send: string expected")
		if rawget(connection, "_biClosed") or target ~= connection then
			error("WebSocket:Send: the connection is not open", 2)
		end
		local ok, sendProblem = wsCall("ws_send", target.Id .. "\n" .. data, 8)
		if ok == nil then
			error(tostring(sendProblem), 2)
		end
	end

	function connection.Close(self)
		if rawget(connection, "_biClosed") then
			return
		end
		rawset(connection, "_biClosed", true)
		websocketConnections[id] = nil
		connection.OnClose.Fire(connection.OnClose)
		wsCall("ws_close", id, 8)
	end

	websocketConnections[id] = connection
	ensurePollLoop()
	return connection
end

websocket.connect = websocketConnect
websocket.Connect = websocketConnect

bi.addfunc("WebSocket", websocket)
bi.addfunc("websocket", websocket)

local polling = false

function ensurePollLoop()
	if polling then
		return
	end
	polling = true
	task.spawn(function()
		while next(websocketConnections) ~= nil do
			task.wait(0.05)
			local ids = {}
			for id in pairs(websocketConnections) do
				table.insert(ids, id)
			end
			for _, id in ipairs(ids) do
				local connection = websocketConnections[id]
				if connection ~= nil then
					local body, problem = wsCall("ws_poll", id, 8)
					if body == nil then
						if websocketConnections[id] == connection then
							websocketConnections[id] = nil
							rawset(connection, "_biClosed", true)
							connection.OnError.Fire(connection.OnError, tostring(problem))
							connection.OnClose.Fire(connection.OnClose)
						end
						wsCall("ws_close", id, 8)
					elseif #body > 0 then
						local finished = false
						for _, record in ipairs(decodeWsRecords(body)) do
							if record.kind == 1 or record.kind == 2 then
								connection.OnMessage.Fire(connection.OnMessage, record.data)
							elseif record.kind == 3 then
								finished = true
								rawset(connection, "_biClosed", true)
								connection.OnClose.Fire(connection.OnClose)
							elseif record.kind == 4 then
								finished = true
								rawset(connection, "_biClosed", true)
								connection.OnError.Fire(connection.OnError, record.data)
								connection.OnClose.Fire(connection.OnClose)
							end
						end
						if finished then
							websocketConnections[id] = nil
							wsCall("ws_close", id, 8)
						end
					end
				end
			end
		end
		polling = false
	end)
end
