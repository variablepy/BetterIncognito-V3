local drawingCache = {}
local drawingObjects = {}

local fonts = {
	[0] = Enum.Font.Arial,
	[1] = Enum.Font.BuilderSans,
	[2] = Enum.Font.Gotham,
	[3] = Enum.Font.RobotoMono
}

local drawingUi

local function ensureDrawingUi()
	if drawingUi and drawingUi.Parent then
		return drawingUi
	end

	local ok, service = pcall(function()
		return bi.rawgame:GetService("CoreGui")
	end)
	local parent = ok and service or nil
	assert(parent, "GUI parent unavailable")

	drawingUi = Instance.new("ScreenGui")
	drawingUi.Name = "DrawingLib"
	drawingUi.DisplayOrder = 999999
	drawingUi.IgnoreGuiInset = true
	drawingUi.ResetOnSpawn = false
	drawingUi.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	drawingUi.Parent = parent
	return drawingUi
end

local function createScanlinePool(parent)
	local pool = {}
	local activeCount = 0

	local function acquire()
		activeCount += 1
		local frame = pool[activeCount]
		if not frame then
			frame = Instance.new("Frame")
			frame.BorderSizePixel = 0
			frame.Parent = parent
			pool[activeCount] = frame
		end
		frame.Visible = true
		return frame
	end

	local function reset()
		for i = 1, activeCount do
			pool[i].Visible = false
		end
		activeCount = 0
	end

	local function addTriangle(pA, pB, pC, minX, minY, color, transparency)
		local pts = { pA, pB, pC }
		table.sort(pts, function(a, b)
			return a.Y < b.Y
		end)
		local v1, v2, v3 = pts[1], pts[2], pts[3]
		local totalH = v3.Y - v1.Y
		if totalH < 0.5 then
			return
		end

		local yStart = math.floor(v1.Y)
		local yEnd = math.ceil(v3.Y)
		local step = totalH > 300 and math.ceil(totalH / 300) or 1

		local function edgeX(a, b, y)
			local dy = b.Y - a.Y
			if math.abs(dy) < 1e-4 then
				return a.X
			end
			local t = math.clamp((y - a.Y) / dy, 0, 1)
			return a.X + (b.X - a.X) * t
		end

		for y = yStart, yEnd, step do
			local x1 = edgeX(v1, v3, y)
			local x2 = (y < v2.Y) and edgeX(v1, v2, y) or edgeX(v2, v3, y)
			if x1 > x2 then
				x1, x2 = x2, x1
			end
			local w = math.max(1, math.ceil(x2 - x1))
			local h = math.min(step, yEnd - y + 1)
			if h > 0 then
				local slice = acquire()
				slice.Position = UDim2.fromOffset(math.floor(x1) - minX, y - minY)
				slice.Size = UDim2.fromOffset(w, h)
				slice.BackgroundColor3 = color
				slice.BackgroundTransparency = transparency
			end
		end
	end

	return {
		reset = reset,
		addTriangle = addTriangle,
	}
end

local drawing = {
	Fonts = {
		UI = 0,
		System = 1,
		Plex = 2,
		Monospace = 3
	}
}

drawing.new = function(drawingType)
	if type(drawingType) ~= "string" then
		error("argument must be a string, got " .. type(drawingType), 2)
	end

	local validTypes = {
		Line = true,
		Square = true,
		Rectangle = true,
		Circle = true,
		Text = true,
		Image = true,
		Triangle = true,
		Quad = true
	}

	if not validTypes[drawingType] then
		error("invalid drawing type '" .. drawingType .. "'", 2)
	end

	local ui = ensureDrawingUi()
	local drawingObj = Instance.new("Frame")
	drawingObj.BackgroundTransparency = 1
	drawingObj.BorderSizePixel = 0
	drawingObj.Size = UDim2.fromOffset(0, 0)
	drawingObj.Position = UDim2.fromOffset(0, 0)
	drawingObj.Visible = false
	drawingObj.Parent = ui

	local properties = {
		Visible = false,
		Color = Color3.new(1, 1, 1),
		Transparency = 1,
		ZIndex = 1
	}

	local self = newproxy(true)
	local mt = getmetatable(self)

	local removed = false

	mt.__index = function(_, key)
		if key == "__OBJECT_EXISTS" then
			return not removed
		end
		return properties[key]
	end

	mt.__newindex = function(_, key, value)
		if removed then return end

		if key == "__OBJECT_EXISTS" then
			return
		end

		if key == "Thickness" and type(value) ~= "number" then
			error("Thickness must be a number", 2)
		end

		properties[key] = value

		if key == "Visible" then
			drawingObj.Visible = value
		elseif key == "Color" then
			drawingObj.BackgroundColor3 = value
		elseif key == "Transparency" then
			properties[key] = math.clamp(value, 0, 1)
			drawingObj.BackgroundTransparency = 1 - properties[key]
		elseif key == "ZIndex" then
			drawingObj.ZIndex = value
		end
	end

	mt.__tostring = function()
		return "Drawing"
	end

	mt.__metatable = "The metatable is locked"

	properties.Remove = function()
		if removed then return end

		removed = true
		properties.Visible = false

		if drawingObj and drawingObj.Parent then
			drawingObj:Destroy()
		end

		for i, obj in ipairs(drawingCache) do
			if obj.proxy == self then
				table.remove(drawingCache, i)
				break
			end
		end

		drawingObjects[self] = nil
	end

	properties.Destroy = properties.Remove

	table.insert(drawingCache, {proxy = self, instance = drawingObj})
	drawingObjects[self] = true

	if drawingType == "Line" then
		drawingObj.AnchorPoint = Vector2.new(0.5, 0.5)

		properties.From = Vector2.zero
		properties.To = Vector2.zero
		properties.Thickness = 1

		local updateLine = function()
			if removed then return end

			local from = properties.From
			local to = properties.To
			local dx = to.X - from.X
			local dy = to.Y - from.Y
			local length = math.sqrt(dx * dx + dy * dy)

			drawingObj.Size = UDim2.fromOffset(length, properties.Thickness)
			drawingObj.Position = UDim2.fromOffset((from.X + to.X) / 2, (from.Y + to.Y) / 2)
			drawingObj.Rotation = math.deg(math.atan2(dy, dx))
			drawingObj.BackgroundTransparency = 1 - properties.Transparency
			drawingObj.BackgroundColor3 = properties.Color
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k == "From" or k == "To" or k == "Thickness" then
				updateLine()
			end
		end

	elseif drawingType == "Square" or drawingType == "Rectangle" then
		local stroke = Instance.new("UIStroke")
		stroke.Parent = drawingObj
		stroke.Thickness = 1
		stroke.Color = Color3.new(1, 1, 1)

		properties.Size = Vector2.zero
		properties.Position = Vector2.zero
		properties.Filled = false
		properties.Thickness = 1

		local updateSquare = function()
			if removed then return end

			drawingObj.Size = UDim2.fromOffset(properties.Size.X, properties.Size.Y)
			drawingObj.Position = UDim2.fromOffset(properties.Position.X, properties.Position.Y)

			if properties.Filled then
				drawingObj.BackgroundTransparency = 1 - properties.Transparency
				drawingObj.BackgroundColor3 = properties.Color
				stroke.Enabled = false
			else
				drawingObj.BackgroundTransparency = 1
				stroke.Enabled = true
				stroke.Color = properties.Color
				stroke.Thickness = properties.Thickness
				stroke.Transparency = 1 - properties.Transparency
			end
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k == "Size" or k == "Position" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" then
				updateSquare()
			end
		end

	elseif drawingType == "Circle" then
		local stroke = Instance.new("UIStroke")
		stroke.Parent = drawingObj
		stroke.Thickness = 1

		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = drawingObj

		local edgePool = {}
		local fillPool = createScanlinePool(drawingObj)

		properties.Radius = 50
		properties.Position = Vector2.zero
		properties.Filled = false
		properties.Thickness = 1
		properties.NumSides = 64

		local function hideEdges()
			for _, edge in ipairs(edgePool) do
				edge.Visible = false
			end
		end

		local updateCircle = function()
			if removed then return end

			local sides = math.max(3, math.floor(tonumber(properties.NumSides) or 64))
			local radius = properties.Radius
			local diameter = radius * 2
			local pos = properties.Position
			local transp = 1 - properties.Transparency

			drawingObj.Size = UDim2.fromOffset(diameter, diameter)
			drawingObj.Position = UDim2.fromOffset(pos.X - radius, pos.Y - radius)

			if sides >= 32 then
				hideEdges()
				fillPool.reset()
				corner.CornerRadius = UDim.new(1, 0)
				if properties.Filled then
					drawingObj.BackgroundTransparency = transp
					drawingObj.BackgroundColor3 = properties.Color
					stroke.Enabled = false
				else
					drawingObj.BackgroundTransparency = 1
					stroke.Enabled = true
					stroke.Color = properties.Color
					stroke.Thickness = properties.Thickness
					stroke.Transparency = transp
				end
			else
				corner.CornerRadius = UDim.new(0, 0)
				drawingObj.BackgroundTransparency = 1
				stroke.Enabled = false

				local verts = table.create(sides)
				local stepAngle = (math.pi * 2) / sides
				for i = 1, sides do
					local angle = (i - 1) * stepAngle - math.pi / 2
					verts[i] = Vector2.new(pos.X + math.cos(angle) * radius, pos.Y + math.sin(angle) * radius)
				end

				if properties.Filled then
					hideEdges()
					fillPool.reset()
					local minX, minY = pos.X - radius, pos.Y - radius
					for i = 2, sides - 1 do
						fillPool.addTriangle(verts[1], verts[i], verts[i + 1], minX, minY, properties.Color, transp)
					end
				else
					fillPool.reset()
					local minX, minY = pos.X - radius, pos.Y - radius
					for i = 1, sides do
						local p1 = verts[i]
						local p2 = verts[(i % sides) + 1]
						local edge = edgePool[i]
						if not edge then
							edge = Instance.new("Frame")
							edge.AnchorPoint = Vector2.new(0.5, 0.5)
							edge.BorderSizePixel = 0
							edge.Parent = drawingObj
							edgePool[i] = edge
						end
						local dx = p2.X - p1.X
						local dy = p2.Y - p1.Y
						local len = math.sqrt(dx * dx + dy * dy)
						edge.Visible = true
						edge.Size = UDim2.fromOffset(len, properties.Thickness)
						edge.Position = UDim2.fromOffset((p1.X + p2.X) / 2 - minX, (p1.Y + p2.Y) / 2 - minY)
						edge.Rotation = math.deg(math.atan2(dy, dx))
						edge.BackgroundColor3 = properties.Color
						edge.BackgroundTransparency = transp
					end
					for i = sides + 1, #edgePool do
						edgePool[i].Visible = false
					end
				end
			end
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k == "Radius" or k == "Position" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" or k == "NumSides" then
				updateCircle()
			end
		end

	elseif drawingType == "Triangle" then
		drawingObj:Destroy()

		drawingObj = Instance.new("Frame")
		drawingObj.BackgroundTransparency = 1
		drawingObj.BorderSizePixel = 0
		drawingObj.Size = UDim2.fromOffset(100, 100)
		drawingObj.Visible = false
		drawingObj.Parent = ui

		local point1Frame = Instance.new("Frame")
		point1Frame.AnchorPoint = Vector2.new(0.5, 0.5)
		point1Frame.BackgroundColor3 = Color3.new(1, 1, 1)
		point1Frame.BorderSizePixel = 0
		point1Frame.Parent = drawingObj

		local point2Frame = Instance.new("Frame")
		point2Frame.AnchorPoint = Vector2.new(0.5, 0.5)
		point2Frame.BackgroundColor3 = Color3.new(1, 1, 1)
		point2Frame.BorderSizePixel = 0
		point2Frame.Parent = drawingObj

		local point3Frame = Instance.new("Frame")
		point3Frame.AnchorPoint = Vector2.new(0.5, 0.5)
		point3Frame.BackgroundColor3 = Color3.new(1, 1, 1)
		point3Frame.BorderSizePixel = 0
		point3Frame.Parent = drawingObj

		local fillPool = createScanlinePool(drawingObj)

		properties.PointA = Vector2.zero
		properties.PointB = Vector2.new(50, 100)
		properties.PointC = Vector2.new(100, 0)
		properties.Filled = false
		properties.Thickness = 1

		local updateTriangle = function()
			if removed then return end

			local pA = properties.PointA
			local pB = properties.PointB
			local pC = properties.PointC

			local minX = math.min(pA.X, pB.X, pC.X)
			local minY = math.min(pA.Y, pB.Y, pC.Y)
			local maxX = math.max(pA.X, pB.X, pC.X)
			local maxY = math.max(pA.Y, pB.Y, pC.Y)

			drawingObj.Position = UDim2.fromOffset(minX, minY)
			drawingObj.Size = UDim2.fromOffset(maxX - minX, maxY - minY)
			drawingObj.BackgroundTransparency = 1

			local function drawLine(frame, p1, p2)
				local dx = p2.X - p1.X
				local dy = p2.Y - p1.Y
				local length = math.sqrt(dx * dx + dy * dy)

				frame.Size = UDim2.fromOffset(length, properties.Thickness)
				frame.Position = UDim2.fromOffset((p1.X + p2.X) / 2 - minX, (p1.Y + p2.Y) / 2 - minY)
				frame.Rotation = math.deg(math.atan2(dy, dx))
				frame.BackgroundColor3 = properties.Color
				frame.BackgroundTransparency = 1 - properties.Transparency
			end

			if properties.Filled then
				point1Frame.Visible = false
				point2Frame.Visible = false
				point3Frame.Visible = false
				fillPool.reset()
				fillPool.addTriangle(pA, pB, pC, minX, minY, properties.Color, 1 - properties.Transparency)
			else
				fillPool.reset()
				point1Frame.Visible = true
				point2Frame.Visible = true
				point3Frame.Visible = true

				drawLine(point1Frame, pA, pB)
				drawLine(point2Frame, pB, pC)
				drawLine(point3Frame, pC, pA)
			end
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k == "PointA" or k == "PointB" or k == "PointC" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" then
				updateTriangle()
			end
		end

	elseif drawingType == "Quad" then
		drawingObj:Destroy()

		drawingObj = Instance.new("Frame")
		drawingObj.BackgroundTransparency = 1
		drawingObj.BorderSizePixel = 0
		drawingObj.Size = UDim2.fromOffset(100, 100)
		drawingObj.Visible = false
		drawingObj.Parent = ui

		local line1 = Instance.new("Frame")
		line1.AnchorPoint = Vector2.new(0.5, 0.5)
		line1.BackgroundColor3 = Color3.new(1, 1, 1)
		line1.BorderSizePixel = 0
		line1.Parent = drawingObj

		local line2 = Instance.new("Frame")
		line2.AnchorPoint = Vector2.new(0.5, 0.5)
		line2.BackgroundColor3 = Color3.new(1, 1, 1)
		line2.BorderSizePixel = 0
		line2.Parent = drawingObj

		local line3 = Instance.new("Frame")
		line3.AnchorPoint = Vector2.new(0.5, 0.5)
		line3.BackgroundColor3 = Color3.new(1, 1, 1)
		line3.BorderSizePixel = 0
		line3.Parent = drawingObj

		local line4 = Instance.new("Frame")
		line4.AnchorPoint = Vector2.new(0.5, 0.5)
		line4.BackgroundColor3 = Color3.new(1, 1, 1)
		line4.BorderSizePixel = 0
		line4.Parent = drawingObj

		local fillPool = createScanlinePool(drawingObj)

		properties.PointA = Vector2.zero
		properties.PointB = Vector2.new(100, 0)
		properties.PointC = Vector2.new(100, 100)
		properties.PointD = Vector2.new(0, 100)
		properties.Filled = false
		properties.Thickness = 1

		local updateQuad = function()
			if removed then return end

			local pA = properties.PointA
			local pB = properties.PointB
			local pC = properties.PointC
			local pD = properties.PointD

			local minX = math.min(pA.X, pB.X, pC.X, pD.X)
			local minY = math.min(pA.Y, pB.Y, pC.Y, pD.Y)
			local maxX = math.max(pA.X, pB.X, pC.X, pD.X)
			local maxY = math.max(pA.Y, pB.Y, pC.Y, pD.Y)

			drawingObj.Position = UDim2.fromOffset(minX, minY)
			drawingObj.Size = UDim2.fromOffset(maxX - minX, maxY - minY)
			drawingObj.BackgroundTransparency = 1

			local function drawLine(frame, p1, p2)
				local dx = p2.X - p1.X
				local dy = p2.Y - p1.Y
				local length = math.sqrt(dx * dx + dy * dy)

				frame.Size = UDim2.fromOffset(length, properties.Thickness)
				frame.Position = UDim2.fromOffset((p1.X + p2.X) / 2 - minX, (p1.Y + p2.Y) / 2 - minY)
				frame.Rotation = math.deg(math.atan2(dy, dx))
				frame.BackgroundColor3 = properties.Color
				frame.BackgroundTransparency = 1 - properties.Transparency
			end

			if properties.Filled then
				line1.Visible = false
				line2.Visible = false
				line3.Visible = false
				line4.Visible = false
				local transp = 1 - properties.Transparency
				fillPool.reset()
				fillPool.addTriangle(pA, pB, pC, minX, minY, properties.Color, transp)
				fillPool.addTriangle(pA, pC, pD, minX, minY, properties.Color, transp)
			else
				fillPool.reset()
				line1.Visible = true
				line2.Visible = true
				line3.Visible = true
				line4.Visible = true

				drawLine(line1, pA, pB)
				drawLine(line2, pB, pC)
				drawLine(line3, pC, pD)
				drawLine(line4, pD, pA)
			end
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k == "PointA" or k == "PointB" or k == "PointC" or k == "PointD" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" then
				updateQuad()
			end
		end

	elseif drawingType == "Text" then
		drawingObj:Destroy()

		drawingObj = Instance.new("TextLabel")
		drawingObj.BackgroundTransparency = 1
		drawingObj.BorderSizePixel = 0
		drawingObj.TextColor3 = Color3.new(1, 1, 1)
		drawingObj.TextSize = 13
		drawingObj.Font = Enum.Font.Code
		drawingObj.Text = ""
		drawingObj.AutomaticSize = Enum.AutomaticSize.XY
		drawingObj.Visible = false
		drawingObj.Parent = ui

		properties.Text = ""
		properties.Size = 13
		properties.Center = false
		properties.Outline = false
		properties.OutlineColor = Color3.new(0, 0, 0)
		properties.Position = Vector2.zero
		properties.Font = 2
		properties.TextBounds = Vector2.zero

		local TextService = bi.rawgame:GetService("TextService")

		local updateText = function()
			if removed then return end

			local textStr = tostring(properties.Text)
			local fontEnum = fonts[properties.Font] or Enum.Font.Code

			drawingObj.BackgroundTransparency = 1
			drawingObj.Text = textStr
			drawingObj.TextSize = properties.Size
			drawingObj.Position = UDim2.fromOffset(properties.Position.X, properties.Position.Y)
			drawingObj.TextColor3 = properties.Color
			drawingObj.TextTransparency = 1 - properties.Transparency
			drawingObj.Font = fontEnum

			if properties.Center then
				drawingObj.AnchorPoint = Vector2.new(0.5, 0.5)
				drawingObj.TextXAlignment = Enum.TextXAlignment.Center
				drawingObj.TextYAlignment = Enum.TextYAlignment.Center
			else
				drawingObj.AnchorPoint = Vector2.zero
				drawingObj.TextXAlignment = Enum.TextXAlignment.Left
				drawingObj.TextYAlignment = Enum.TextYAlignment.Top
			end

			if properties.Outline then
				drawingObj.TextStrokeTransparency = 0
				drawingObj.TextStrokeColor3 = properties.OutlineColor
			else
				drawingObj.TextStrokeTransparency = 1
			end

			local okBounds, bounds = pcall(function()
				return TextService:GetTextSize(textStr, properties.Size, fontEnum, Vector2.new(100000, 100000))
			end)
			if okBounds and typeof(bounds) == "Vector2" then
				properties.TextBounds = bounds
			else
				properties.TextBounds = drawingObj.TextBounds
			end
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k ~= "TextBounds" then
				updateText()
			end
		end

	elseif drawingType == "Image" then
		drawingObj:Destroy()

		drawingObj = Instance.new("ImageLabel")
		drawingObj.BackgroundTransparency = 1
		drawingObj.BorderSizePixel = 0
		drawingObj.Visible = false
		drawingObj.Parent = ui

		local imageCorner = Instance.new("UICorner")
		imageCorner.CornerRadius = UDim.new(0, 0)
		imageCorner.Parent = drawingObj

		properties.Data = ""
		properties.Size = Vector2.zero
		properties.Position = Vector2.zero
		properties.Rounding = 0

		local updateImage = function()
			if removed then return end

			drawingObj.BackgroundTransparency = 1
			drawingObj.Image = properties.Data
			drawingObj.Size = UDim2.fromOffset(properties.Size.X, properties.Size.Y)
			drawingObj.Position = UDim2.fromOffset(properties.Position.X, properties.Position.Y)
			drawingObj.ImageTransparency = 1 - properties.Transparency
			drawingObj.ImageColor3 = properties.Color
			imageCorner.CornerRadius = UDim.new(0, tonumber(properties.Rounding) or 0)
		end

		local oldNewindex = mt.__newindex
		mt.__newindex = function(t, k, v)
			oldNewindex(t, k, v)
			if k == "Data" or k == "Size" or k == "Position" or k == "Transparency" or k == "Color" or k == "Rounding" then
				updateImage()
			end
		end
	end

	return self
end

bi.addfunc("Drawing", drawing)

bi.addfunc("isrenderobj", function(obj)
	if type(obj) ~= "userdata" then
		return false
	end

	local success, exists = pcall(function()
		return obj.__OBJECT_EXISTS
	end)

	return success and exists == true
end)

bi.addfunc("cleardrawcache", function()
	for i = #drawingCache, 1, -1 do
		local data = drawingCache[i]
		if data and data.proxy then
			pcall(function()
				data.proxy:Remove()
			end)
		end
	end

	drawingCache = {}
	drawingObjects = {}
end)

bi.addfunc("getrenderproperty", function(obj, prop)
	if not bi.getfunc("isrenderobj")(obj) then
		return nil
	end
	return obj[prop]
end)

bi.addfunc("setrenderproperty", function(obj, prop, value)
	if not bi.getfunc("isrenderobj")(obj) then
		return
	end
	obj[prop] = value
end)
