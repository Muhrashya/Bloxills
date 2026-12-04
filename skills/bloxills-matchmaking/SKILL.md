---
name: bloxills-matchmaking
description: >-
  Roblox multi-place teleport, party queue, and matchmaking skill. Covers
  `TeleportService:TeleportAsync` + `TeleportOptions` (`ReservedServerId`,
  `VipServerId`, `ServerInstanceId`), `TeleportInitFailed` retries, Place Access
  Control, `ProfileStore` pre-teleport flush, and `MatchmakingService`.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills Matchmaking — Multi-Place Teleports, Parties & Reserved Servers

Multi-place universes unlock huge lobbies → 4-player dungeons, competitive 5v5 ranked matches, trade plazas, and boss raids — but naive teleports drop players, lose saves, and let exploiters sneak into restricted sub-places.

---

## 1. Modern `TeleportAsync` & `TeleportOptions` (2026 Standard)

**NEVER use deprecated** `Teleport()`, `TeleportToPlaceInstance()`, `TeleportToPrivateServer()`, `TeleportPartyAsync()`, `ReserveServer()`, `ShouldReserveServer`, or `ReservedServerAccessCode`!

Always use **`TeleportService:TeleportAsync(placeId, players, options)`** with **at most ONE** routing field on `TeleportOptions`:
- **Reserved Match / Dungeon Server**: Set **`options.ReservedServerId = HttpService:GenerateGUID(false)`** (generated server-side!). The first teleport creates the server; storing that GUID in `MemoryStoreService` lets late friends join the exact same match; inside the destination place, `game.PrivateServerId == guid`!
- **Keep VIP Party Private Across Places**: Carry `game.PrivateServerId` and set `options.VipServerId = id` when returning a VIP group from a match back to their private server.
- **Join Friend / Specific Public Server**: Set `options.ServerInstanceId = jobId` (discover friends client-side via `pcall` + `LocalPlayer:GetFriendsInUniverseAsync()` → `{ User, PlaceId, GameId }`).
- **Place Access Control (CRITICAL SECURITY)**: In Creator Dashboard, set sub-places (boss arenas, match places, VIP rooms, test places) to **`Secure within universe only`** so exploiters cannot teleport themselves directly into gated places!

---

## 2. Bulletproof Retry, Flood Handling & Data Handoff (`--!strict`)

```lua
--!strict
local HttpService = game:GetService("HttpService")
local TeleportService = game:GetService("TeleportService")

local MAX_ATTEMPTS = 5
local RETRY_DELAY = 1.5
local FLOOD_DELAY = 15

local function safeTeleport(placeId: number, players: { Player }, options: TeleportOptions?): boolean
	for attempt = 1, MAX_ATTEMPTS do
		local ok, err = pcall(function()
			TeleportService:TeleportAsync(placeId, players, options)
		end)
		if ok then
			return true
		end
		warn(`[Teleport] Attempt {attempt} failed: {err}`)
		task.wait(RETRY_DELAY * attempt)
	end
	return false
end

TeleportService.TeleportInitFailed:Connect(function(player, result, errMsg, placeId, options)
	if result == Enum.TeleportResult.Flooded then
		task.wait(FLOOD_DELAY)
	elseif result == Enum.TeleportResult.Failure then
		task.wait(RETRY_DELAY)
	else
		warn(`[TeleportInitFailed] Non-retryable {result.Name}: {errMsg}`)
		return
	end
	if player.Parent then
		safeTeleport(placeId, { player }, options)
	end
end)

local function launchReservedMatch(matchPlaceId: number, party: { Player }, flushPlayerData: (Player) -> ()): string
	-- 1. Flush & end ProfileStore sessions BEFORE teleporting so destination acquires lock cleanly!
	for _, p in party do
		flushPlayerData(p)
	end
	local serverGuid = HttpService:GenerateGUID(false)
	local opts = Instance.new("TeleportOptions")
	opts.ReservedServerId = serverGuid
	safeTeleport(matchPlaceId, party, opts)
	return serverGuid
end

return { SafeTeleport = safeTeleport, LaunchReservedMatch = launchReservedMatch }
```

---

## 3. Secure Data Handoff & Matchmaking Architecture

1. **NEVER Trust `TeleportData` for Security**: Clients can spoof `TeleportOptions:SetTeleportData()`! Use it only for cosmetic loading hints (map thumbnail/title). Pass authoritative match configs (mode, difficulty, allowed UserIds, team split) via **`MemoryStoreHashMap` / `MemoryStoreSortedMap` keyed by `ReservedServerId` GUID**!
2. **Seamless Loading Transition**: Client calls `TeleportService:SetTeleportGui(loadingGui)` prior to teleport; destination place renders a matching `ReplicatedFirst` screen until data & initial chunks load.
3. **Server Type & Region Detection**:
   - Public server: `game.PrivateServerId == ""`
   - Reserved match server: `game.PrivateServerId ~= ""` and `game.PrivateServerOwnerId == 0`
   - VIP private server: `game.PrivateServerId ~= ""` and `game.PrivateServerOwnerId > 0`
   - Datacenter IATA region: `game.ServerRegion` (e.g., `"IAD"`, `"SIN"`, `"FRA"`) for region-bucketed queues!
4. **Custom Roblox Matchmaking (Public Servers)**: For skill/level-based public lobbies, expose player ratings in DataStore + set **`MatchmakingService:SetServerAttribute("GameMode", mode)`** (test with `InitializeServerAttributesForStudio`) and configure signal weights in Creator Hub!
5. **Studio Testing**: `TeleportAsync` works natively inside Studio **Test** and **Team Test** without publishing!
