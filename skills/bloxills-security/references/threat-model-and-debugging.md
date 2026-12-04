# Roblox Exploit Threat Model, Validation Guard & Bug-Hunting Checklist

---

## 1. Reusable Server Remote Validation & Rate-Limiter (`--!strict`)

```lua
--!strict
local Players = game:GetService("Players")

local RateBuckets: { [Player]: { [string]: { Tokens: number, LastRefill: number } } } = {}
local ActionLocks: { [Player]: { [string]: boolean } } = {}

Players.PlayerRemoving:Connect(function(player)
	RateBuckets[player] = nil
	ActionLocks[player] = nil
end)

local Guard = {}

function Guard.IsFiniteNumber(v: unknown): boolean
	return typeof(v) == "number" and v == v and math.abs(v) < math.huge
end

function Guard.IsPositiveInt(v: unknown, maxVal: number): boolean
	return typeof(v) == "number" and v == v and v >= 1 and v <= maxVal and v == math.floor(v)
end

function Guard.IsValidString(v: unknown, maxLen: number): boolean
	return typeof(v) == "string" and #v > 0 and #v <= maxLen
end

function Guard.CheckRateLimit(player: Player, key: string, maxBurst: number, refillPerSec: number): boolean
	local now = os.clock()
	local userBuckets = RateBuckets[player]
	if not userBuckets then
		userBuckets = {}
		RateBuckets[player] = userBuckets
	end
	local bucket = userBuckets[key]
	if not bucket then
		bucket = { Tokens = maxBurst, LastRefill = now }
		userBuckets[key] = bucket
	else
		local elapsed = now - bucket.LastRefill
		bucket.Tokens = math.min(maxBurst, bucket.Tokens + elapsed * refillPerSec)
		bucket.LastRefill = now
	end
	if bucket.Tokens < 1 then
		return false
	end
	bucket.Tokens -= 1
	return true
end

function Guard.WithLock(player: Player, key: string, fn: () -> ()): boolean
	local locks = ActionLocks[player]
	if not locks then
		locks = {}
		ActionLocks[player] = locks
	end
	if locks[key] then
		return false
	end
	locks[key] = true
	local ok, err = pcall(fn)
	locks[key] = nil
	if not ok then
		warn(`[Guard.WithLock:{key}] Error for {player.Name}: {err}`)
	end
	return ok
end

return Guard
```

---

## 2. Top 10 Roblox Exploit Vectors & Exact Defenses

| Exploit Attack | How Exploiters Do It | Mandatory Server Defense |
| :--- | :--- | :--- |
| **Negative Quantity Buy** | `BuyItem:FireServer("Sword", -1000)` → subtracts negative cost = infinite money | `Guard.IsPositiveInt(qty, 50)` + server catalog price lookup |
| **NaN Cost Bypass** | `BuyItem:FireServer("Sword", 0/0)` → `if cost > cash then return` evaluates `false`! | `Guard.IsFiniteNumber` on EVERY numeric input |
| **Remote Spam / Race Dupe** | Firing `ClaimDaily` / `OpenEgg` / `SellAll` 40× on one frame | `Guard.CheckRateLimit` + `Guard.WithLock` |
| **Server-Hop Trade Dupe** | Trading item then disconnecting before save flushes | `ProfileStore` session lock + synchronous swap + immediate `Save()` |
| **Hitbox Expander / Reach** | Enlarging victim `HumanoidRootPart.Size` locally on client | Server calculates distance between authoritative `HumanoidRootPart.Position`s (never trust `.Touched` from client-owned weapon!) |
| **Network Ownership Fling** | Pushing unanchored parts or enemy physics via owned assembly | `part:SetNetworkOwner(nil)` on server objects; `CollisionGroup` disabling player-to-player collisions in hubs/simulators |
| **Teleport / Speed / Fly** | Modifying local `WalkSpeed` or `HumanoidRootPart.CFrame` | Server delta-position monitor + teleport grace whitelist + rubber-band |
| **Hidden Backdoor Plugin** | Malicious free model / fake plugin injecting `require(assetId)` | Audit all scripts (`bloxills_audit.py`), delete unknown scripts, disable `HttpEnabled` / `LoadStringEnabled` unless explicitly needed |
| **Client-Side Admin Bypass** | Cloning/unhiding Admin GUI locally & firing Admin Remote | Server re-checks `AdminService.HasRole(player, requiredRank)` on EVERY admin Remote call! |
| **Fake `ProcessReceipt` / Pass** | Firing client "BoughtPass" remote | Server verifies `MarketplaceService:UserOwnsGamePassAsync` & grants DevProducts ONLY inside `ProcessReceipt`! |
