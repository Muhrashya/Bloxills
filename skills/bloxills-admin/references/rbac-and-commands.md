# Admin RBAC, Official Ban API & Audit Logger Blueprint

---

## 1. Server-Side RBAC & Command Gate (`--!strict`)

```lua
--!strict
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")

export type RoleLevel = number -- 0=Player, 1=Helper, 2=Mod, 3=Admin, 4=Owner

local GROUP_ID = 0 -- Set your Roblox Group ID (0 = UserId allowlist only)
local OWNER_IDS: { [number]: boolean } = {
	-- [123456] = true,
}

local GROUP_RANK_TO_ROLE = {
	{ MinRank = 254, Role = 4 }, -- Owner / Lead Dev
	{ MinRank = 200, Role = 3 }, -- Senior Admin
	{ MinRank = 100, Role = 2 }, -- Moderator
	{ MinRank = 50,  Role = 1 }, -- Helper / QA
}

local RoleCache: { [Player]: RoleLevel } = {}
local AuditStore = DataStoreService:GetDataStore("Bloxills_AdminAudit_V1")

local AdminAuth = {}

function AdminAuth.ResolveRole(player: Player): RoleLevel
	if player.UserId == game.CreatorId or OWNER_IDS[player.UserId] then
		RoleCache[player] = 4
		return 4
	end
	local role: RoleLevel = 0
	if GROUP_ID > 0 then
		local ok, rank = pcall(function()
			return player:GetRankInGroup(GROUP_ID)
		end)
		if ok and typeof(rank) == "number" then
			for _, tier in GROUP_RANK_TO_ROLE do
				if rank >= tier.MinRank then
					role = tier.Role
					break
				end
			end
		end
	end
	RoleCache[player] = role
	return role
end

function AdminAuth.GetRole(player: Player): RoleLevel
	return RoleCache[player] or 0
end

function AdminAuth.Authorize(actor: Player, requiredRole: RoleLevel, targetPlayer: Player?): (boolean, string?)
	local actorRole = AdminAuth.GetRole(actor)
	if actorRole < requiredRole then
		return false, "Insufficient permissions."
	end
	if targetPlayer and targetPlayer ~= actor then
		local targetRole = AdminAuth.GetRole(targetPlayer)
		if actorRole <= targetRole then
			return false, "Cannot target an equal or higher-ranked staff member."
		end
	end
	return true, nil
end

function AdminAuth.LogAction(actor: Player, action: string, targetId: number?, details: string)
	local dateKey = os.date("!%Y-%m-%d") :: string
	local entry = {
		Ts = os.time(),
		ActorId = actor.UserId,
		ActorName = actor.Name,
		Action = action,
		TargetId = targetId,
		Details = string.sub(details, 1, 300),
	}
	task.spawn(function()
		pcall(function()
			AuditStore:UpdateAsync(`Log_{dateKey}`, function(old)
				local list = if typeof(old) == "table" then old else {}
				table.insert(list, entry)
				if #list > 500 then
					table.remove(list, 1)
				end
				return list
			end)
		end)
	end)
end

Players.PlayerRemoving:Connect(function(p)
	RoleCache[p] = nil
end)

return AdminAuth
```

---

## 2. Official `Players:BanAsync` & `UnbanAsync` Moderation Action
```lua
--!strict
local Players = game:GetService("Players")

local function banUser(actor: Player, targetUserId: number, durationSec: number, publicReason: string, privateNotes: string): (boolean, string)
	-- Moderators (Role 2) capped at 7 days; Admins (Role 3+) can permanent ban (-1)
	local ok, err = pcall(function()
		Players:BanAsync({
			UserIds = { targetUserId },
			Duration = durationSec, -- -1 for permanent
			DisplayReason = string.sub(publicReason, 1, 400),
			PrivateReason = string.sub(`By {actor.Name} ({actor.UserId}): {privateNotes}`, 1, 1000),
			ApplyToUniverse = true,
			ExcludeAltAccounts = false,
		})
	end)
	if not ok then
		return false, tostring(err)
	end
	return true, "User banned."
end
```

---

## 3. Cmdr / Centurion Integration Tip
- Register a single **`BeforeRun`** hook in Cmdr (`Registry:RegisterHook("BeforeRun", function(context) ... end)`) that maps command `Group` (`"Helper"`, `"Mod"`, `"Admin"`, `"Owner"`) straight into `AdminAuth.Authorize`.
- Register an **`AfterRun`** hook that automatically calls `AdminAuth.LogAction` for every executed command so zero commands go unlogged!
