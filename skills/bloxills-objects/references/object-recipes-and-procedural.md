# Roblox 3D Object Builders, `ProceduralModel` & `GeometryService` Recipes

---

## 1. Clean Multi-Part Object Builder Utility (`--!strict`)

Use this foundation for every Studio MCP `execute_luau` or runtime object generator. Builds parts relative to a local origin, sets properties before parenting, strips unneeded physics flags on trim, and anchors `WorldPivot` cleanly on the floor:

```lua
--!strict
export type PartSpec = {
	Name: string?,
	Size: Vector3,
	Offset: CFrame, -- relative to model bottom-center origin
	Color: Color3,
	Material: Enum.Material?,
	MaterialVariant: string?,
	Shape: Enum.PartType?,
	Transparency: number?,
	Collide: boolean?,
	CastShadow: boolean?,
}

local ObjectBuilder = {}

function ObjectBuilder.buildModel(name: string, worldPivot: CFrame, specs: { PartSpec }, tag: string?): Model
	local model = Instance.new("Model")
	model.Name = name
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic

	for i, spec in specs do
		local p = Instance.new("Part")
		p.Name = spec.Name or `Part_{i}`
		p.Size = spec.Size
		p.CFrame = worldPivot * spec.Offset
		p.Color = spec.Color
		p.Material = spec.Material or Enum.Material.SmoothPlastic
		if spec.MaterialVariant then
			p.MaterialVariant = spec.MaterialVariant
		end
		if spec.Shape then
			p.Shape = spec.Shape
		end
		p.Transparency = spec.Transparency or 0
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Anchored = true

		local collide = spec.Collide == true
		p.CanCollide = collide
		p.CanQuery = collide
		p.CanTouch = false
		p.CastShadow = if spec.CastShadow ~= nil then spec.CastShadow else collide
		p.Parent = model
	end

	model.WorldPivot = worldPivot
	if tag then
		model:AddTag(tag)
	end
	return model -- caller sets model.Parent last!
end

return ObjectBuilder
```

---

## 2. Example: Stylized Simulator Shop Stall with Striped Awning & Trigger Ring

```lua
--!strict
local ObjectBuilder = require(script.Parent.ObjectBuilder)

local function createShopStall(title: string, stripeColor: Color3, origin: CFrame): Model
	local woodDark = Color3.fromRGB(110, 62, 32)
	local woodLight = Color3.fromRGB(158, 96, 52)
	local white = Color3.fromRGB(242, 245, 250)

	local specs = {
		-- Main counter & collision hull
		{ Name = "CounterBody", Size = Vector3.new(12, 4, 6), Offset = CFrame.new(0, 2, 0), Color = woodLight, Material = Enum.Material.WoodPlanks, Collide = true },
		{ Name = "CounterTop", Size = Vector3.new(12.8, 0.5, 6.8), Offset = CFrame.new(0, 4.25, 0), Color = woodDark, Material = Enum.Material.Wood, Collide = true },
		-- Corner support posts
		{ Name = "PostFL", Size = Vector3.new(0.8, 9, 0.8), Offset = CFrame.new(-5.4, 4.5, 2.4), Color = woodDark, Material = Enum.Material.Wood, Collide = true },
		{ Name = "PostFR", Size = Vector3.new(0.8, 9, 0.8), Offset = CFrame.new(5.4, 4.5, 2.4), Color = woodDark, Material = Enum.Material.Wood, Collide = true },
		{ Name = "PostBL", Size = Vector3.new(0.8, 9.6, 0.8), Offset = CFrame.new(-5.4, 4.8, -2.4), Color = woodDark, Material = Enum.Material.Wood, Collide = true },
		{ Name = "PostBR", Size = Vector3.new(0.8, 9.6, 0.8), Offset = CFrame.new(5.4, 4.8, -2.4), Color = woodDark, Material = Enum.Material.Wood, Collide = true },
		-- Signboard marquee
		{ Name = "SignBoard", Size = Vector3.new(10.5, 2.4, 0.6), Offset = CFrame.new(0, 10.6, 2.5), Color = woodDark, Material = Enum.Material.Wood, Collide = false, CastShadow = true },
		-- Glowing ground trigger pad in front of counter
		{ Name = "TriggerPad", Size = Vector3.new(0.15, 7, 7), Offset = CFrame.new(0, 0.08, 6.5) * CFrame.Angles(0, 0, math.rad(90)), Color = stripeColor, Material = Enum.Material.Neon, Shape = Enum.PartType.Cylinder, Transparency = 0.35, Collide = false, CastShadow = false },
	}

	-- Alternating striped slanted awning slats (decorative: Collide = false)
	local numStripes = 7
	local totalW = 13.4
	local slatW = totalW / numStripes
	for i = 0, numStripes - 1 do
		local x = -totalW * 0.5 + slatW * (i + 0.5)
		table.insert(specs, {
			Name = `Awning_{i + 1}`,
			Size = Vector3.new(slatW + 0.02, 0.4, 8.2),
			Offset = CFrame.new(x, 8.9, 0.4) * CFrame.Angles(math.rad(14), 0, 0),
			Color = if i % 2 == 0 then stripeColor else white,
			Material = Enum.Material.SmoothPlastic,
			Collide = false,
			CastShadow = true,
		})
	end

	local model = ObjectBuilder.buildModel(title, origin, specs, "ShopStall")
	model:SetAttribute("ShopTitle", title)

	-- Add crisp SurfaceGui on SignBoard + ProximityPrompt on CounterBody
	local signPart = model:FindFirstChild("SignBoard") :: BasePart
	local sg = Instance.new("SurfaceGui")
	sg.Face = Enum.NormalId.Front
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = 40
	sg.LightInfluence = 0

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.FredokaOne
	lbl.Text = string.upper(title)
	lbl.TextColor3 = Color3.fromRGB(255, 224, 72)
	lbl.TextScaled = true
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 4
	stroke.Color = Color3.fromRGB(18, 22, 34)
	stroke.Parent = lbl
	lbl.Parent = sg
	sg.Parent = signPart

	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Open"
	prompt.ObjectText = title
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt.Parent = model:FindFirstChild("CounterBody")

	return model
end

return createShopStall
```

---

## 3. Destructible Object Shattering (`GeometryService:FragmentAsync`)
Use rate-limited server-side Voronoi shattering for battlegrounds pillars, breakable crates, and boss walls:

```lua
--!strict
local Debris = game:GetService("Debris")
local GeometryService = game:GetService("GeometryService")

local function shatterPart(target: BasePart, impactPos: Vector3, pieceCount: number?)
	local count = math.clamp(pieceCount or 8, 3, 14) -- keep piece count mobile-safe!
	local ok, fragments = pcall(function()
		local sites = GeometryService:GenerateFragmentSites(target, count)
		return GeometryService:FragmentAsync(target, sites, {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Performance,
		})
	end)
	if not ok or not fragments then
		return
	end

	local parent = target.Parent
	target:Destroy()

	for _, frag in fragments do
		if frag:IsA("BasePart") then
			frag.Anchored = false
			frag.CanTouch = false
			frag.CanQuery = false
			frag.CollisionGroup = "Debris"
			frag.Parent = parent
			local dir = (frag.Position - impactPos)
			local push = if dir.Magnitude > 0.01 then dir.Unit else Vector3.yAxis
			frag:ApplyImpulse((push + Vector3.new(0, 0.5, 0)) * frag.AssemblyMass * 32)
			Debris:AddItem(frag, 5)
		end
	end
end

return shatterPart
```

---

## 4. `ProceduralModel` Generator Pattern (Studio 2026)
For edit-time + runtime parametric props (fences, modular bridges, staircases, arches):
- Create a `ProceduralModel` instance with custom `Attributes` (e.g., `Length: number`, `PostSpacing: number`, `WoodColor: Color3`).
- Attach a generator `ModuleScript` implementing `OnGenerate(params, targetContainer)` that deterministically builds snapped geometry inside `targetContainer` (keeping all decorative trim `CanCollide/CanQuery/CanTouch = false`).
- Works seamlessly with Studio Undo/Redo, Team Create, and MCP `generate_procedural_model`!
