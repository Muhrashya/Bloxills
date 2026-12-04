# Roblox Persistence Blueprints (`ProfileStore`, Migrations, Leaderboards & Backoff)

---

## 1. Production `ProfileStore` Wrapper with Schema Migrations (`--!strict`)

```lua
--!strict
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ServerScriptService.Packages.ProfileStore)

export type PlayerData = {
	SchemaVersion: number,
	Cash: number,
	Power: number,
	Level: number,
	XP: number,
	Inventory: { [string]: { Id: string, Trait: string?, Locked: boolean? } },
	EquippedGear: string,
	DailyStreak: { Day: number, LastClaimUtc: number },
	ProcessedReceipts: { string },
	Settings: { MusicVol: number, SfxVol: number, ReducedVfx: boolean },
}

local CURRENT_SCHEMA = 2

local TEMPLATE: PlayerData = {
	SchemaVersion = CURRENT_SCHEMA,
	Cash = 0,
	Power = 1,
	Level = 1,
	XP = 0,
	Inventory = {},
	EquippedGear = "TwigBow",
	DailyStreak = { Day = 0, LastClaimUtc = 0 },
	ProcessedReceipts = {},
	Settings = { MusicVol = 0.7, SfxVol = 0.85, ReducedVfx = false },
}

local STORE_NAME = if RunService:IsStudio() then "Bloxills_Dev_V1" else "Bloxills_Prod_V1"
local PlayerStore = ProfileStore.New(STORE_NAME, TEMPLATE)

local Profiles: { [Player]: any } = {}

local function migrateData(data: any)
	local version = data.SchemaVersion or 1
	if version < 2 then
		-- Example migration v1 -> v2: rename old Money field to Cash
		if typeof(data.Money) == "number" and (data.Cash == nil or data.Cash == 0) then
			data.Cash = data.Money
			data.Money = nil
		end
		data.SchemaVersion = 2
	end
end

local DataService = {}

function DataService.GetProfile(player: Player)
	return Profiles[player]
end

function DataService.GetData(player: Player): PlayerData?
	local profile = Profiles[player]
	return if profile and profile:IsActive() then profile.Data else nil
end

local function onPlayerAdded(player: Player)
	local profile = PlayerStore:StartSessionAsync(`Player_{player.UserId}`, {
		Cancel = function()
			return player.Parent ~= Players
		end,
	})

	if not profile then
		player:Kick("Could not load your save data safely. Please rejoin.")
		return
	end

	profile:AddUserId(player.UserId)
	profile:Reconcile()
	migrateData(profile.Data)

	profile.OnSessionEnd:Connect(function()
		Profiles[player] = nil
		if player.Parent == Players then
			player:Kick("Your save session ended on another server. Please rejoin.")
		end
	end)

	if player.Parent == Players then
		Profiles[player] = profile
		player:SetAttribute("DataLoaded", true)
	else
		profile:EndSession()
	end
end

local function onPlayerRemoving(player: Player)
	local profile = Profiles[player]
	if profile then
		profile:EndSession()
		Profiles[player] = nil
	end
end

function DataService.Start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

return DataService
```

---

## 2. Logarithmic `OrderedDataStore` Encoding (Big Numbers > `2^53`)
`OrderedDataStore` rejects floating-point numbers and values above `~9.2e18`. To rank Simulator players with `$1e45` cash:

```lua
--!strict
local SCALE = 1e6

local function encodeBigScore(value: number): number
	if value <= 0 then return 0 end
	return math.floor(math.log10(value + 1) * SCALE)
end

local function decodeBigScore(encoded: number): number
	if encoded <= 0 then return 0 end
	return (10 ^ (encoded / SCALE)) - 1
end
```

---

## 3. Generic Exponential Backoff Helper for DataStore / MemoryStore
```lua
--!strict
local function retryAsync<T>(maxAttempts: number, fn: () -> T): (boolean, T | string)
	local delaySec = 0.5
	local lastErr: any = nil
	for attempt = 1, maxAttempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		lastErr = result
		if attempt < maxAttempts then
			task.wait(delaySec + math.random() * 0.25)
			delaySec *= 2
		end
	end
	return false, tostring(lastErr)
end
```
