# Responsive Layouts, Native StyleSheets & UI Frameworks

---

## 1. Cross-Device Safe Layout Rules

| Device Target | Viewport Shape | Mandatory Constraints |
| :--- | :--- | :--- |
| **Phone Landscape** (Primary Roblox audience) | ~19.5:9 (e.g., 844×390) | Keep modal height <= `0.86` Scale; side rails compact (`UIScale`); bottom-left/right clear for thumbstick & jump. |
| **Phone Portrait** (if supported) | ~9:19.5 | Reflow multi-column grids (`UIGridLayout` cell count 2–3 max); stack side panels vertically. |
| **Tablet (iPad)** | 4:3 | Use `UIAspectRatioConstraint` on centered modals so 16:9 modals don't clip horizontally off 4:3 edges (`DominantAxis = FitWithinMaxSize` / `UISizeConstraint`). |
| **Console (Xbox/PS)** | 16:9 10-foot TV | Minimum body font >= 18px equivalent; set `Selectable = true`, `SelectionGroup = true`, `SelectionBehaviorLeft/Right/Up/Down = Enum.SelectionBehavior.Stop` inside modals; bind `ButtonB` to close. |
| **Desktop 1080p / 4K** | 16:9 / 21:9 | Clamp `UIScale` max (`<= 1.35`) so HUD doesn't become cartoonishly huge on ultrawide/4K displays. |

### Adaptive Root `UIScale` Controller (`--!strict`)
```lua
--!strict
local REFERENCE_HEIGHT = 1080
local MIN_SCALE = 0.52
local MAX_SCALE = 1.30

local function bindViewportScale(uiScale: UIScale): () -> ()
	local camera = workspace.CurrentCamera
	local function update()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local y = cam.ViewportSize.Y
		uiScale.Scale = math.clamp(y / REFERENCE_HEIGHT, MIN_SCALE, MAX_SCALE)
	end
	update()
	local conn = camera:GetPropertyChangedSignal("ViewportSize"):Connect(update)
	return function()
		conn:Disconnect()
	end
end

return bindViewportScale
```

---

## 2. Roblox Native UI Styling (`StyleSheet`, `StyleRule`, `StyleLink`)

For Studio-authored UI trees, decouple appearance from layout using Roblox's native CSS-like styling engine:
1. Create a `StyleSheet` (e.g., `ReplicatedStorage.UI.MainTheme`) with **Attribute Tokens**:
   - `SurfaceColor = Color3.fromRGB(24, 29, 44)`
   - `PrimaryAccent = Color3.fromRGB(54, 198, 255)`
   - `StrokeDark = Color3.fromRGB(16, 20, 32)`
   - `CornerRadius = UDim.new(0, 14)`
2. Add child `StyleRule` instances using selectors:
   - Tag selector: `.ModalCard` → `BackgroundColor3 = $SurfaceColor`
   - Pseudo-state selector: `.PrimaryBtn:hover`, `.PrimaryBtn:press`, `.PrimaryBtn:noninteractable`
   - Modifier child selector: `.ModalCard::UICorner` → `CornerRadius = $CornerRadius`, `.ModalCard::UIStroke` → `Color = $StrokeDark`, `Thickness = 3`
3. Parent a `StyleLink` under each root `ScreenGui` pointing `StyleLink.StyleSheet = MainTheme`.
4. Swap themes live (e.g., Dark/Light or Winter Event skin) simply by swapping `StyleDerive` or updating token attributes on the `StyleSheet`!

---

## 3. Framework Selection Guide

| Stack | When to Pick It | Key Pattern |
| :--- | :--- | :--- |
| **Studio Tree + Native `StyleSheet` + Binder Modules** | Fast visual iteration, stylized simulator UI with artist-crafted gradients/9-slices | Tag widgets with `CollectionService`, bind reactive controllers + `Janitor` cleanup |
| **Vide** (2025/2026 favorite for lean Luau) | Performance-critical HUDs, strict Luau typing, fine-grained reactivity without VDOM diffing | `source()`, `derive()`, `effect()`, `spring()`, `indexes()` for large inventories |
| **Fusion 0.3+** | Scoped cleanup (`scoped`), built-in physical `Spring` and `Tween` objects | `scope:New "Frame"`, `scope:Spring(target, speed, damping)`, `scope:doCleanup()` |
| **React-Lua** | Large teams, complex multi-pane RPG/MMO menus, storybook-style reusable component libraries | Memoized functional components (`React.memo`), context themes, `useBinding` for 60 FPS animations (NEVER `useState` per frame!) |

---

## 4. `ViewportFrame` Auto-Framing Helper (`--!strict`)
```lua
--!strict
local function mountViewportModel(viewport: ViewportFrame, sourceModel: Model, yawDeg: number?): (Model, Camera)
	local worldModel = viewport:FindFirstChildOfClass("WorldModel") or Instance.new("WorldModel")
	worldModel.Parent = viewport
	worldModel:ClearAllChildren()

	local clone = sourceModel:Clone()
	clone.Parent = worldModel

	local cf, size = clone:GetBoundingBox()
	local radius = size.Magnitude * 0.5
	local fov = 35
	local dist = (radius / math.sin(math.rad(fov * 0.5))) * 1.15

	local cam = viewport.CurrentCamera or Instance.new("Camera")
	cam.FieldOfView = fov
	local angle = CFrame.Angles(math.rad(-14), math.rad(yawDeg or 32), 0)
	cam.CFrame = CFrame.new(cf.Position) * angle * CFrame.new(0, 0, dist)
	cam.Parent = viewport
	viewport.CurrentCamera = cam

	viewport.Ambient = Color3.fromRGB(190, 195, 210)
	viewport.LightColor = Color3.fromRGB(255, 250, 240)
	viewport.LightDirection = Vector3.new(-1, -1.5, -1).Unit

	return clone, cam
end

return mountViewportModel
```
