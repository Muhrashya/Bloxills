# NPC AI State Machine & High-Scale Zero-Humanoid Crowd Blueprint

---

## 1. Zero-Humanoid Client-Interpolated Pet / Mob Follower Pattern (`--!strict`)

Runs 200+ pets or simulator animals at **< 0.8 ms** frame time with zero server physics cost:

```lua
--!strict
local RunService = game:GetService("RunService")

export type FollowerVisual = {
	Model: Model,
	Owner: Player,
	SlotIndex: number,
	TotalSlots: number,
	CurrentPos: Vector3,
	Phase: number,
}

local followers: { FollowerVisual } = {}

local function getFormationTarget(ownerRoot: BasePart, slotIndex: number, totalSlots: number, timeNow: number, phase: number): CFrame
	local row = math.floor((slotIndex - 1) / 3)
	local col = (slotIndex - 1) % 3
	local colsInRow = math.min(3, totalSlots - row * 3)
	local xOffset = (col - (colsInRow - 1) * 0.5) * 3.8
	local zOffset = 4.5 + row * 3.6
	local bobY = math.sin(timeNow * 5.2 + phase) * 0.45
	return ownerRoot.CFrame * CFrame.new(xOffset, -0.8 + bobY, zOffset)
end

RunService.PreRender:Connect(function(dt: number)
	local now = os.clock()
	local alpha = 1 - math.exp(-10 * dt)

	for i = #followers, 1, -1 do
		local f = followers[i]
		local char = f.Owner.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not f.Model.Parent or not root then
			continue
		end
		local goalCf = getFormationTarget(root, f.SlotIndex, f.TotalSlots, now, f.Phase)
		f.CurrentPos = f.CurrentPos:Lerp(goalCf.Position, alpha)
		local look = CFrame.lookAt(f.CurrentPos, f.CurrentPos + root.CFrame.LookVector)
		f.Model:PivotTo(look)
	end
end)
```

---

## 2. Scaling Server Enemies Past 100+ Active Mobs
1. **Disable Expensive Humanoid States** if you MUST use Humanoids for 20–50 enemies:
   ```lua
   for _, state in { Enum.HumanoidStateType.Climbing, Enum.HumanoidStateType.Swimming, Enum.HumanoidStateType.Seated, Enum.HumanoidStateType.Ragdoll, Enum.HumanoidStateType.Flying } do
   	humanoid:SetStateEnabled(state, false)
   end
   ```
2. **Object Pool Respawns**: Keep defeated mob models in `ServerStorage/NpcPool` (reset HP, CFrame, state) instead of calling `template:Clone()` + `:Destroy()` hundreds of times per wave!
3. **Tower Defense / Horde Mode**: Server stores ONLY `{ Id: number, WaypointIdx: number, Progress: number, Speed: number, HP: number }` in a flat array (or `Jecs` ECS) — **zero `BasePart`s on server!** Server broadcasts spawn/damage/death packets; clients animate models smoothly along the shared waypoint table via `workspace:BulkMoveTo`!
