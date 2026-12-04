# PBR Calibration Table & Material Recipes

---

## 1. Physically Accurate PBR Reference Ranges (`sRGB` / `0–255` Grayscale)

| Material Type | Albedo Range (sRGB) | Metalness | Roughness (`0`=mirror, `255`=matte) | Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Stylized Vibrant Grass** | `#2EE032 – #4FF542` (or realistic `#3D5A2C`) | `0` | `200 – 235` (`0.78–0.92`) | Soft broad specular prevents plastic sheen |
| **Dry Dirt / Soil** | `#6B3E26 – #8B5334` | `0` | `215 – 245` (`0.84–0.96`) | High roughness + warm undertones |
| **Wet Asphalt / Rainy Stone** | `#2B3038 – #3E4550` | `0` | `30 – 95` (`0.12–0.37`) | Puddle mask drives low roughness + darker albedo! |
| **Wood Planks (Stylized/Real)** | `#7C4E2B – #A66E3F` | `0` | `155 – 210` (`0.61–0.82`) | Slight lower roughness on worn edges |
| **Painted Metal / Armor** | Any color (`40–220`) | `0` (paint), `255` (chipped edges) | `80 – 130` (`0.31–0.51`) | Edge-wear metalness contrast looks phenomenal |
| **Polished Gold / Coins** | `#FFD766 – #F2B63D` | `255` | `38 – 78` (`0.15–0.31`) | Needs `Lighting.EnvironmentSpecularScale >= 0.6` to shine! |
| **Brushed Iron / Steel** | `#B8C0C8 – #CFD6DE` | `255` | `65 – 115` (`0.25–0.45`) | Subtle directional scratch roughness |
| **Fabric / Leather** | `#383C46 – #9A8672` | `0` | `205 – 245` (`0.80–0.96`) | Subtle woven micro-normal |
| **Glowing Crystal / Gem** | Vibrant hue + `Emission` / Neon accent | `0` | `20 – 65` (`0.08–0.25`) | Pair glossy shell with inner neon core |

---

## 2. Applying `MaterialVariant` in Luau (`--!strict`)
```lua
--!strict
local MaterialService = game:GetService("MaterialService")

local function registerStudVariant(name: string, base: Enum.Material, colorId: string, normalId: string, roughId: string)
	local existing = MaterialService:FindFirstChild(name)
	if existing then existing:Destroy() end

	local mv = Instance.new("MaterialVariant")
	mv.Name = name
	mv.BaseMaterial = base
	mv.ColorMap = colorId
	mv.NormalMap = normalId
	mv.RoughnessMap = roughId
	mv.StudsPerTile = 4
	mv.MaterialPattern = Enum.MaterialPattern.Regular
	mv.Parent = MaterialService
	return mv
end
```

---

## 3. `EditableImage` Wet/Damage Decal & Runtime Customization Tips
- Use `AssetService:CreateEditableImage({ Size = Vector2.new(256, 256) })` for lightweight dynamic patterns (flags, graffiti, live minimaps, procedural noise masks).
- Always pair `Content.fromObject(editableImage)` onto `ImageLabel.ImageContent` / `MeshPart.TextureContent` / `SurfaceAppearance.ColorMapContent`.
- Destroy unused `EditableImage` instances when players leave or canvases close — each `1024×1024` RGBA image consumes **4 MB** of uncompressed GPU memory!
