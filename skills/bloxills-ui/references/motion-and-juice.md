# Roblox UI Motion, Transitions & Jelly Physics Library (`--!strict`)

Complete production animation toolkit covering **Popup**, **Popout**, **Fade In / Fade Out (`CanvasGroup` + fallback)**, **Slide In / Slide Out (all 4 directions)**, **Staggered Cascades**, **Error Shake**, and **Volume-Preserving Jelly Squash-and-Stretch Physics**.

---

## 1. Golden Timing & Motion Feel Table

| Effect | Curve / Physics | Typical Duration | Feel |
| :--- | :--- | :---: | :--- |
| **Popup (Open)** | `Back Out` or under-damped Spring (`freq=5.5, damp=0.55`) | `0.24–0.32s` | Crisp joyful bounce into view |
| **Popout (Close)** | `Back In` (slight anticipation) or `Quad In` | `0.14–0.18s` | Fast snappy exit (never lag closing!) |
| **Fade In / Out** | `Quad Out` / `Quad In` on `CanvasGroup.GroupTransparency` | `0.18–0.24s` | Silky translucent crossfade without child-overlap seams |
| **Slide In / Out** | `Back Out` (playful) or `Quint Out` (sleek tactical) | `0.22–0.30s` | Directional momentum from screen edge |
| **Staggered Cascade** | `0.035s` per item offset (`Popup` + `+18px` slide-up) | `0.25s + N*0.035s` | Premium shop/daily-reward reveal |
| **Jelly Click / Bounce** | Volume-preserving squash & stretch spring (`freq=7.5, damp=0.38`) | Continuous decay (~`0.45s`) | Tactile rubbery toy wobble (`X` widens while `Y` squashes!) |
| **Jelly Attention Wiggle** | Periodic impulse (`±0.14` squash + `±6°` tilt) every `2.5s` | Loop while claimable | Draws eyes to `CLAIM!`, `FREE!`, or `GIFT` without annoying flashing |
| **Error / Locked Shake** | Damped horizontal sine (`±9px`, 4 half-waves) | `0.26s` | Unmistakable "can't do that" feedback |

---

## 2. Production `UiMotion` + `JellySpring` Module (`--!strict`)

Drop into `ReplicatedStorage/Shared/UiMotion.luau`. Supports **Popup, Popout, FadeIn, FadeOut, SlideIn, SlideOut, StaggerIn, Shake, and Jelly Squash-and-Stretch** with automatic tween cancellation and cleanup:

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

export type SlideDirection = "Left" | "Right" | "Top" | "Bottom"

type JellyState = {
	Gui: GuiObject,
	BaseSize: UDim2,
	BaseRotation: number,
	Displacement: number, -- + = wider & shorter, - = taller & narrower
	Velocity: number,
	RotOffset: number,
	RotVelocity: number,
	Frequency: number,
	Damping: number,
}

local activeTweens: { [Instance]: Tween } = {}
local activeJellies: { [GuiObject]: JellyState } = {}
local jellyConn: RBXScriptConnection? = nil

local function playTween(inst: Instance, info: TweenInfo, props: { [string]: any }): Tween
	local prev = activeTweens[inst]
	if prev then
		prev:Cancel()
	end
	local t = TweenService:Create(inst, info, props)
	activeTweens[inst] = t
	t.Completed:Once(function()
		if activeTweens[inst] == t then
			activeTweens[inst] = nil
		end
	end)
	t:Play()
	return t
end

local function ensureScale(gui: GuiObject): UIScale
	local s = gui:FindFirstChildOfClass("UIScale")
	if not s then
		s = Instance.new("UIScale")
		s.Scale = 1
		s.Parent = gui
	end
	return s
end

-- Step all live volume-preserving jelly oscillators in ONE shared PreRender connection
local function startJellyLoop()
	if jellyConn then
		return
	end
	jellyConn = RunService.PreRender:Connect(function(dt: number)
		local clampedDt = math.min(dt, 1 / 20)
		local anyActive = false

		for gui, st in activeJellies do
			if not gui.Parent then
				activeJellies[gui] = nil
				continue
			end

			-- Damped harmonic oscillator for squash/stretch
			local omega = 2 * math.pi * st.Frequency
			local accel = -omega * omega * st.Displacement - 2 * st.Damping * omega * st.Velocity
			st.Velocity += accel * clampedDt
			st.Displacement += st.Velocity * clampedDt

			-- Optional subtle playful rotation wobble
			local rotAccel = -omega * omega * st.RotOffset - 2 * (st.Damping + 0.1) * omega * st.RotVelocity
			st.RotVelocity += rotAccel * clampedDt
			st.RotOffset += st.RotVelocity * clampedDt

			-- Settle check
			if
				math.abs(st.Displacement) < 0.0015
				and math.abs(st.Velocity) < 0.005
				and math.abs(st.RotOffset) < 0.05
				and math.abs(st.RotVelocity) < 0.1
			then
				gui.Size = st.BaseSize
				gui.Rotation = st.BaseRotation
				activeJellies[gui] = nil
			else
				anyActive = true
				-- Volume-preserving squash & stretch: scaleX * scaleY == 1
				local sx = math.clamp(1 + st.Displacement, 0.72, 1.38)
				local sy = 1 / sx
				local b = st.BaseSize
				gui.Size = UDim2.new(
					b.X.Scale * sx,
					math.round(b.X.Offset * sx),
					b.Y.Scale * sy,
					math.round(b.Y.Offset * sy)
				)
				gui.Rotation = st.BaseRotation + st.RotOffset
			end
		end

		if not anyActive and jellyConn then
			jellyConn:Disconnect()
			jellyConn = nil
		end
	end)
end

local UiMotion = {}

-- 1. JELLY SQUASH & STRETCH IMPULSE (click, hover, claim, drop, idle bounce)
function UiMotion.JellyImpulse(gui: GuiObject, strength: number?, tiltDeg: number?, freq: number?, damping: number?)
	local existing = activeJellies[gui]
	if not existing then
		existing = {
			Gui = gui,
			BaseSize = gui.Size,
			BaseRotation = gui.Rotation,
			Displacement = 0,
			Velocity = 0,
			RotOffset = 0,
			RotVelocity = 0,
			Frequency = freq or 7.2,
			Damping = damping or 0.36, -- < 0.5 = juicy jelly wobble!
		}
		activeJellies[gui] = existing
	end
	-- Positive velocity pushes wide+short first, then snaps tall+narrow, then settles
	existing.Velocity += (strength or 3.6)
	existing.RotVelocity += (tiltDeg or 0) * 18
	startJellyLoop()
end

-- 2. POPUP / POPOUT (with optional jelly settle & CanvasGroup fade)
function UiMotion.Popup(gui: GuiObject, duration: number?, withJelly: boolean?)
	local dur = duration or 0.28
	local scale = ensureScale(gui)
	scale.Scale = 0.08
	gui.Visible = true

	if gui:IsA("CanvasGroup") then
		gui.GroupTransparency = 1
		playTween(gui, TweenInfo.new(dur * 0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			GroupTransparency = 0,
		})
	end

	local t = playTween(scale, TweenInfo.new(dur, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Scale = 1,
	})
	if withJelly ~= false then
		UiMotion.JellyImpulse(gui, 2.4, 2.0, 6.8, 0.42)
	end
	return t
end

function UiMotion.Popout(gui: GuiObject, duration: number?, onDone: (() -> ())?)
	local dur = duration or 0.16
	local scale = ensureScale(gui)

	if gui:IsA("CanvasGroup") then
		playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			GroupTransparency = 1,
		})
	end

	local t = playTween(scale, TweenInfo.new(dur, Enum.EasingStyle.Back, Enum.EasingDirection.In), {
		Scale = 0.80,
	})
	t.Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed then
			gui.Visible = false
			scale.Scale = 1
			if onDone then onDone() end
		end
	end)
	return t
end

-- 3. FADE IN / FADE OUT (CanvasGroup single-pass preferred; graceful Frame/Text/Image fallback)
function UiMotion.FadeIn(gui: GuiObject, duration: number?, targetTransparency: number?)
	local dur = duration or 0.22
	local goal = targetTransparency or 0
	gui.Visible = true
	if gui:IsA("CanvasGroup") then
		gui.GroupTransparency = 1
		return playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			GroupTransparency = goal,
		})
	end
	local props: { [string]: any } = { BackgroundTransparency = goal }
	if gui:IsA("TextLabel") or gui:IsA("TextButton") or gui:IsA("TextBox") then
		props.TextTransparency = goal
	elseif gui:IsA("ImageLabel") or gui:IsA("ImageButton") then
		props.ImageTransparency = goal
	end
	return playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props)
end

function UiMotion.FadeOut(gui: GuiObject, duration: number?, hideOnEnd: boolean?)
	local dur = duration or 0.18
	local hide = hideOnEnd ~= false
	local t: Tween
	if gui:IsA("CanvasGroup") then
		t = playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			GroupTransparency = 1,
		})
	else
		local props: { [string]: any } = { BackgroundTransparency = 1 }
		if gui:IsA("TextLabel") or gui:IsA("TextButton") or gui:IsA("TextBox") then
			props.TextTransparency = 1
		elseif gui:IsA("ImageLabel") or gui:IsA("ImageButton") then
			props.ImageTransparency = 1
		end
		t = playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), props)
	end
	if hide then
		t.Completed:Once(function(state)
			if state == Enum.PlaybackState.Completed then
				gui.Visible = false
			end
		end)
	end
	return t
end

-- 4. SLIDE IN / SLIDE OUT (Left, Right, Top, Bottom with optional Fade + Jelly land)
local SLIDE_VECTORS: { [SlideDirection]: Vector2 } = {
	Left = Vector2.new(-1, 0),
	Right = Vector2.new(1, 0),
	Top = Vector2.new(0, -1),
	Bottom = Vector2.new(0, 1),
}

function UiMotion.SlideIn(gui: GuiObject, from: SlideDirection, restPos: UDim2, distanceScale: number?, duration: number?, withJelly: boolean?)
	local dist = distanceScale or 0.18
	local dur = duration or 0.26
	local vec = SLIDE_VECTORS[from]

	gui.Position = UDim2.new(
		restPos.X.Scale + vec.X * dist,
		restPos.X.Offset,
		restPos.Y.Scale + vec.Y * dist,
		restPos.Y.Offset
	)
	gui.Visible = true

	if gui:IsA("CanvasGroup") then
		gui.GroupTransparency = 1
		playTween(gui, TweenInfo.new(dur * 0.75, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			GroupTransparency = 0,
		})
	end

	local t = playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Position = restPos,
	})
	if withJelly then
		task.delay(dur * 0.55, function()
			if gui.Parent and gui.Visible then
				-- Squash along arrival axis
				local impulse = if vec.X ~= 0 then -2.2 else 2.2
				UiMotion.JellyImpulse(gui, impulse, 0, 7.5, 0.40)
			end
		end)
	end
	return t
end

function UiMotion.SlideOut(gui: GuiObject, to: SlideDirection, restPos: UDim2, distanceScale: number?, duration: number?)
	local dist = distanceScale or 0.18
	local dur = duration or 0.18
	local vec = SLIDE_VECTORS[to]

	if gui:IsA("CanvasGroup") then
		playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			GroupTransparency = 1,
		})
	end

	local target = UDim2.new(
		restPos.X.Scale + vec.X * dist,
		restPos.X.Offset,
		restPos.Y.Scale + vec.Y * dist,
		restPos.Y.Offset
	)
	local t = playTween(gui, TweenInfo.new(dur, Enum.EasingStyle.Quint, Enum.EasingDirection.In), {
		Position = target,
	})
	t.Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed then
			gui.Visible = false
			gui.Position = restPos
		end
	end)
	return t
end

-- 5. STAGGERED CASCADE FOR CARDS / GRIDS / DAILY REWARDS
function UiMotion.StaggerPopup(cards: { GuiObject }, stepDelay: number?, withJelly: boolean?)
	local step = stepDelay or 0.04
	for i, card in cards do
		local scale = ensureScale(card)
		scale.Scale = 0.05
		card.Visible = false
		task.delay((i - 1) * step, function()
			if card.Parent then
				UiMotion.Popup(card, 0.24, withJelly)
			end
		end)
	end
end

-- 6. ERROR / LOCKED HORIZONTAL SHAKE
function UiMotion.Shake(gui: GuiObject, restPos: UDim2, amplitudePx: number?, duration: number?)
	local amp = amplitudePx or 10
	local dur = duration or 0.28
	local start = os.clock()
	local conn: RBXScriptConnection
	conn = RunService.PreRender:Connect(function()
		local alpha = (os.clock() - start) / dur
		if alpha >= 1 or not gui.Parent then
			conn:Disconnect()
			if gui.Parent then
				gui.Position = restPos
			end
			return
		end
		local offset = math.sin(alpha * math.pi * 6) * amp * (1 - alpha)
		gui.Position = UDim2.new(restPos.X.Scale, restPos.X.Offset + math.round(offset), restPos.Y.Scale, restPos.Y.Offset)
	end)
end

-- 7. COMPLETE JELLY BUTTON BINDER (Hover stretch + Press squash + Release bounce!)
function UiMotion.BindJellyButton(button: GuiButton, onClickSfx: (() -> ())?): () -> ()
	local uiScale = ensureScale(button)
	local isHover = false

	local conns = {
		button.MouseEnter:Connect(function()
			isHover = true
			playTween(uiScale, TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.07 })
			UiMotion.JellyImpulse(button, 1.8, 1.5, 8.0, 0.42)
		end),
		button.MouseLeave:Connect(function()
			isHover = false
			playTween(uiScale, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1.0 })
		end),
		button.MouseButton1Down:Connect(function()
			playTween(uiScale, TweenInfo.new(0.06, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 0.90 })
			UiMotion.JellyImpulse(button, 3.2, 0, 9.0, 0.45) -- squishy press!
		end),
		button.MouseButton1Up:Connect(function()
			playTween(uiScale, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				Scale = if isHover then 1.07 else 1.0,
			})
			UiMotion.JellyImpulse(button, -3.5, 2.2, 7.2, 0.34) -- springy rebound!
		end),
		button.Activated:Connect(function()
			if onClickSfx then onClickSfx() end
		end),
	}

	return function()
		activeJellies[button] = nil
		for _, c in conns do
			c:Disconnect()
		end
	end
end

return UiMotion
```

---

## 3. Practical Usage Cheatsheet

- **Open Daily Rewards Modal**: `UiMotion.FadeIn(backdrop, 0.18, 0.45)` + `UiMotion.Popup(modalCanvasGroup, 0.28, true)` + `UiMotion.StaggerPopup(dayCards, 0.04, true)`.
- **Close Modal**: `UiMotion.FadeOut(backdrop, 0.15)` + `UiMotion.Popout(modalCanvasGroup, 0.15)`.
- **Unlock Toast Banner (`NEW GEAR!`)**: `UiMotion.SlideIn(toast, "Top", UDim2.fromScale(0.5, 0.06), 0.16, 0.26, true)` → wait 4.5s → `UiMotion.SlideOut(toast, "Top", UDim2.fromScale(0.5, 0.06), 0.16, 0.18)`.
- **Side Shop / Inventory Drawer**: `UiMotion.SlideIn(drawer, "Left", UDim2.fromScale(0.02, 0.5), 0.35, 0.25, true)`.
- **Claimable Gift / Badge Attention Loop**: Every `2.8s` while unclaimed, call `UiMotion.JellyImpulse(giftBtn, 2.6, 5.0, 6.5, 0.32)`!
- **Elastic Drag-and-Drop (`UIDragDetector`)**: Connect `dragDetector.DragEnd:Connect(function() UiMotion.JellyImpulse(itemCard, 3.4, 3.0) end)` so dropped inventory items bounce softly into their slot!
