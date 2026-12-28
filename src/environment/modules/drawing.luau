do
local drawingCache = {}
local drawingIndex = {}
local mathabs = math.abs
local mathceil = math.ceil
local mathclamp = math.clamp
local mathfloor = math.floor
local mathmax = math.max
local mathmin = math.min
local mathsqrt = math.sqrt
local mathdeg = math.deg
local mathatan2 = math.atan2
local newinstance = env.rawnewinstance or Instance.new

local fonts = {
	[0] = Enum.Font.Arial,
	[1] = Enum.Font.BuilderSans,
	[2] = Enum.Font.Gotham,
	[3] = Enum.Font.RobotoMono
}

local drawingUi = nil
local validTypes = {
	Line = true,
	Square = true,
	Rectangle = true,
	Circle = true,
	Text = true,
	Image = true,
	Triangle = true,
	Quad = true,
}

local function ensureDrawingUi()
	if drawingUi and drawingUi.Parent then
		return drawingUi
	end

	local ok, service = pcall(function()
		return env.rs.CoreGui
	end)
	local parent = ok and service or nil
	assert(parent, "GUI parent unavailable")

	drawingUi = newinstance("ScreenGui")
	drawingUi.Name = "DrawingLib"
	drawingUi.DisplayOrder = 999999
	drawingUi.IgnoreGuiInset = true
	drawingUi.ResetOnSpawn = false
	drawingUi.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	drawingUi.Parent = parent
	return drawingUi
end

local function edgeX(a, b, y)
	local dy = b.Y - a.Y
	if mathabs(dy) < 1e-4 then
		return a.X
	end
	local t = mathclamp((y - a.Y) / dy, 0, 1)
	return a.X + (b.X - a.X) * t
end

local function drawSegment(frame, p1, p2, minX, minY, thickness, color, transparency)
	local dx = p2.X - p1.X
	local dy = p2.Y - p1.Y
	local length = mathsqrt(dx * dx + dy * dy)

	frame.Size = UDim2.fromOffset(length, thickness)
	frame.Position = UDim2.fromOffset((p1.X + p2.X) / 2 - minX, (p1.Y + p2.Y) / 2 - minY)
	frame.Rotation = mathdeg(mathatan2(dy, dx))
	frame.BackgroundColor3 = color
	frame.BackgroundTransparency = transparency
end

local function createScanlinePool(parent)
	local pool = {}
	local activeCount = 0

	local function acquire()
		activeCount += 1
		local frame = pool[activeCount]
		if not frame then
			frame = newinstance("Frame")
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
		local v1, v2, v3 = pA, pB, pC
		if v1.Y > v2.Y then
			v1, v2 = v2, v1
		end
		if v2.Y > v3.Y then
			v2, v3 = v3, v2
		end
		if v1.Y > v2.Y then
			v1, v2 = v2, v1
		end
		local totalH = v3.Y - v1.Y
		if totalH < 0.5 then
			return
		end

		local yStart = mathfloor(v1.Y)
		local yEnd = mathceil(v3.Y)
		local step = totalH > 300 and mathceil(totalH / 300) or 1

		for y = yStart, yEnd, step do
			local x1 = edgeX(v1, v3, y)
			local x2 = (y < v2.Y) and edgeX(v1, v2, y) or edgeX(v2, v3, y)
			if x1 > x2 then
				x1, x2 = x2, x1
			end
			local w = mathmax(1, mathceil(x2 - x1))
			local h = mathmin(step, yEnd - y + 1)
			if h > 0 then
				local slice = acquire()
				slice.Position = UDim2.fromOffset(mathfloor(x1) - minX, y - minY)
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
	if not validTypes[drawingType] then
		error("invalid drawing type '" .. drawingType .. "'", 2)
	end

	local ui = ensureDrawingUi()
	local isText = drawingType == "Text"
	local isImage = drawingType == "Image"
	local isPoly = drawingType == "Triangle" or drawingType == "Quad"
	local drawingObj = newinstance(isText and "TextLabel" or (isImage and "ImageLabel" or "Frame"))
	drawingObj.BackgroundTransparency = 1
	drawingObj.BorderSizePixel = 0
	if not isText and not isImage then
		if isPoly then
			drawingObj.Size = UDim2.fromOffset(100, 100)
		else
			drawingObj.Size = UDim2.fromOffset(0, 0)
			drawingObj.Position = UDim2.fromOffset(0, 0)
		end
	end
	drawingObj.Visible = false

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

	local function baseNewindex(_, key, value)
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
			properties[key] = mathclamp(value, 0, 1)
			drawingObj.BackgroundTransparency = 1 - properties[key]
		elseif key == "ZIndex" then
			drawingObj.ZIndex = value
		end
	end
	mt.__newindex = baseNewindex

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

		local index = drawingIndex[self]
		if index ~= nil then
			local lastIndex = #drawingCache
			local last = drawingCache[lastIndex]
			if index ~= lastIndex and last ~= nil then
				drawingCache[index] = last
				drawingIndex[last.proxy] = index
			end
			drawingCache[lastIndex] = nil
			drawingIndex[self] = nil
		end
	end

	properties.Destroy = properties.Remove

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
			local length = mathsqrt(dx * dx + dy * dy)

			drawingObj.Size = UDim2.fromOffset(length, properties.Thickness)
			drawingObj.Position = UDim2.fromOffset((from.X + to.X) / 2, (from.Y + to.Y) / 2)
			drawingObj.Rotation = mathdeg(mathatan2(dy, dx))
			drawingObj.BackgroundTransparency = 1 - properties.Transparency
			drawingObj.BackgroundColor3 = properties.Color
		end

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k == "From" or k == "To" or k == "Thickness" then
				updateLine()
			end
		end

	elseif drawingType == "Square" or drawingType == "Rectangle" then
		local stroke = newinstance("UIStroke")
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

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k == "Size" or k == "Position" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" then
				updateSquare()
			end
		end

	elseif drawingType == "Circle" then
		local stroke = newinstance("UIStroke")
		stroke.Parent = drawingObj
		stroke.Thickness = 1

		local corner = newinstance("UICorner")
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

			local sides = mathmax(3, mathfloor(tonumber(properties.NumSides) or 64))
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
							edge = newinstance("Frame")
							edge.AnchorPoint = Vector2.new(0.5, 0.5)
							edge.BorderSizePixel = 0
							edge.Parent = drawingObj
							edgePool[i] = edge
						end
						local dx = p2.X - p1.X
						local dy = p2.Y - p1.Y
						local len = mathsqrt(dx * dx + dy * dy)
						edge.Visible = true
						edge.Size = UDim2.fromOffset(len, properties.Thickness)
						edge.Position = UDim2.fromOffset((p1.X + p2.X) / 2 - minX, (p1.Y + p2.Y) / 2 - minY)
						edge.Rotation = mathdeg(mathatan2(dy, dx))
						edge.BackgroundColor3 = properties.Color
						edge.BackgroundTransparency = transp
					end
					for i = sides + 1, #edgePool do
						edgePool[i].Visible = false
					end
				end
			end
		end

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k == "Radius" or k == "Position" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" or k == "NumSides" then
				updateCircle()
			end
		end

	elseif drawingType == "Triangle" then
		local point1Frame = newinstance("Frame")
		point1Frame.AnchorPoint = Vector2.new(0.5, 0.5)
		point1Frame.BackgroundColor3 = Color3.new(1, 1, 1)
		point1Frame.BorderSizePixel = 0
		point1Frame.Parent = drawingObj

		local point2Frame = newinstance("Frame")
		point2Frame.AnchorPoint = Vector2.new(0.5, 0.5)
		point2Frame.BackgroundColor3 = Color3.new(1, 1, 1)
		point2Frame.BorderSizePixel = 0
		point2Frame.Parent = drawingObj

		local point3Frame = newinstance("Frame")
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

			local minX = mathmin(pA.X, pB.X, pC.X)
			local minY = mathmin(pA.Y, pB.Y, pC.Y)
			local maxX = mathmax(pA.X, pB.X, pC.X)
			local maxY = mathmax(pA.Y, pB.Y, pC.Y)

			drawingObj.Position = UDim2.fromOffset(minX, minY)
			drawingObj.Size = UDim2.fromOffset(maxX - minX, maxY - minY)
			drawingObj.BackgroundTransparency = 1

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

				local thickness = properties.Thickness
				local color = properties.Color
				local transparency = 1 - properties.Transparency
				drawSegment(point1Frame, pA, pB, minX, minY, thickness, color, transparency)
				drawSegment(point2Frame, pB, pC, minX, minY, thickness, color, transparency)
				drawSegment(point3Frame, pC, pA, minX, minY, thickness, color, transparency)
			end
		end

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k == "PointA" or k == "PointB" or k == "PointC" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" then
				updateTriangle()
			end
		end

	elseif drawingType == "Quad" then
		local line1 = newinstance("Frame")
		line1.AnchorPoint = Vector2.new(0.5, 0.5)
		line1.BackgroundColor3 = Color3.new(1, 1, 1)
		line1.BorderSizePixel = 0
		line1.Parent = drawingObj

		local line2 = newinstance("Frame")
		line2.AnchorPoint = Vector2.new(0.5, 0.5)
		line2.BackgroundColor3 = Color3.new(1, 1, 1)
		line2.BorderSizePixel = 0
		line2.Parent = drawingObj

		local line3 = newinstance("Frame")
		line3.AnchorPoint = Vector2.new(0.5, 0.5)
		line3.BackgroundColor3 = Color3.new(1, 1, 1)
		line3.BorderSizePixel = 0
		line3.Parent = drawingObj

		local line4 = newinstance("Frame")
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

			local minX = mathmin(pA.X, pB.X, pC.X, pD.X)
			local minY = mathmin(pA.Y, pB.Y, pC.Y, pD.Y)
			local maxX = mathmax(pA.X, pB.X, pC.X, pD.X)
			local maxY = mathmax(pA.Y, pB.Y, pC.Y, pD.Y)

			drawingObj.Position = UDim2.fromOffset(minX, minY)
			drawingObj.Size = UDim2.fromOffset(maxX - minX, maxY - minY)
			drawingObj.BackgroundTransparency = 1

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

				local thickness = properties.Thickness
				local color = properties.Color
				local transparency = 1 - properties.Transparency
				drawSegment(line1, pA, pB, minX, minY, thickness, color, transparency)
				drawSegment(line2, pB, pC, minX, minY, thickness, color, transparency)
				drawSegment(line3, pC, pD, minX, minY, thickness, color, transparency)
				drawSegment(line4, pD, pA, minX, minY, thickness, color, transparency)
			end
		end

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k == "PointA" or k == "PointB" or k == "PointC" or k == "PointD" or k == "Filled" or k == "Thickness" or k == "Color" or k == "Transparency" then
				updateQuad()
			end
		end

	elseif drawingType == "Text" then
		drawingObj.TextColor3 = Color3.new(1, 1, 1)
		drawingObj.TextSize = 13
		drawingObj.Font = Enum.Font.Code
		drawingObj.Text = ""
		drawingObj.AutomaticSize = Enum.AutomaticSize.XY

		properties.Text = ""
		properties.Size = 13
		properties.Center = false
		properties.Outline = false
		properties.OutlineColor = Color3.new(0, 0, 0)
		properties.Position = Vector2.zero
		properties.Font = 2
		properties.TextBounds = Vector2.zero


		local updateText = function(needsBounds)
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

			if needsBounds then
				local okBounds, bounds = pcall(function()
					return env.rs.TextService:GetTextSize(textStr, properties.Size, fontEnum, Vector2.new(100000, 100000))
				end)
				if okBounds and typeof(bounds) == "Vector2" then
					properties.TextBounds = bounds
				else
					properties.TextBounds = drawingObj.TextBounds
				end
			end
		end

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k ~= "TextBounds" then
				updateText(k == "Text" or k == "Size" or k == "Font")
			end
		end

	elseif drawingType == "Image" then
		local imageCorner = newinstance("UICorner")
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

		mt.__newindex = function(t, k, v)
			baseNewindex(t, k, v)
			if k == "Data" or k == "Size" or k == "Position" or k == "Transparency" or k == "Color" or k == "Rounding" then
				updateImage()
			end
		end
	end

	drawingObj.Parent = ui
	drawingIndex[self] = #drawingCache + 1
	drawingCache[#drawingCache + 1] = { proxy = self, instance = drawingObj }

	return self
end

env.register("Drawing", drawing)

local function renderExists(obj)
	return obj.__OBJECT_EXISTS
end

local function isrenderobj(obj)
	if type(obj) ~= "userdata" then
		return false
	end
	local success, exists = pcall(renderExists, obj)
	return success and exists == true
end

env.register("isrenderobj", isrenderobj)

env.register("cleardrawcache", function()
	while #drawingCache > 0 do
		local data = drawingCache[#drawingCache]
		if data and data.proxy then
			pcall(function()
				data.proxy:Remove()
			end)
		else
			drawingCache[#drawingCache] = nil
		end
	end

	drawingCache = {}
	table.clear(drawingIndex)
end)

env.register("getrenderproperty", function(obj, prop)
	if not isrenderobj(obj) then
		return nil
	end
	return obj[prop]
end)

env.register("setrenderproperty", function(obj, prop, value)
	if not isrenderobj(obj) then
		return
	end
	obj[prop] = value
end)
end
