# Roblox Progression Math, ProcessReceipt & PolicyService Blueprint

---

## 1. Proven Progression Curve Formulas

- **Upgrade Cost Curve (Exponential with Gentle Early Ramp)**:
  $$\text{Cost}(n) = \text{BaseCost} \times r^{n - 1}$$
  - Simulator gear/benches: `r = 1.45 – 2.2` per major tier (e.g., `$92.7K → $556K → $5.56M → $35.2M` — roughly `5–6×` jump across major visual bench tiers paired with `2×` XP/rep per tier so each tier takes ~2.5–3× more reps unless player boosts/equips better pets!).
  - Incremental level-up XP: $\text{XP}(L) = \lfloor \text{Base} \times L^{1.55} \rfloor$ (polynomial feels smoother than exponential for character levels 1–100).
- **Area / Biome Unlock Pacing**:
  - Area 1 → Area 2: **2–4 minutes** (fast early gratification hooks new players!)
  - Area 2 → Area 3: **8–15 minutes**
  - Area 3 → Area 4+: **20–45 minutes** (introduces crafting/pets/rebirth synergies).

---

## 2. Production `ProcessReceipt` Handler (`--!strict`)

```lua
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local MAX_RECEIPT_HISTORY = 150

-- Replace with your actual ProfileStore manager module
type Profile = {
	Data: {
		ProcessedReceipts: { string },
		Cash: number,
		[string]: any,
	},
	IsActive: (self: Profile) -> boolean,
}

type ProductHandler = (player: Player, profile: Profile) -> boolean

local ProductHandlers: { [number]: ProductHandler } = {
	-- [123456789] = function(player, profile) profile.Data.Cash += 10000; return true end,
}

local function hasProcessed(history: { string }, purchaseId: string): boolean
	for _, id in history do
		if id == purchaseId then
			return true
		end
	end
	return false
end

local function recordReceipt(history: { string }, purchaseId: string)
	table.insert(history, purchaseId)
	if #history > MAX_RECEIPT_HISTORY then
		table.remove(history, 1)
	end
end

local function initProcessReceipt(getProfile: (Player) -> Profile?)
	MarketplaceService.ProcessReceipt = function(receiptInfo)
		local player = Players:GetPlayerByUserId(receiptInfo.PlayerId)
		if not player then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end

		local profile = getProfile(player)
		if not profile or not profile:IsActive() then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end

		-- Idempotency check: already granted in an earlier retry
		if hasProcessed(profile.Data.ProcessedReceipts, receiptInfo.PurchaseId) then
			return Enum.ProductPurchaseDecision.PurchaseGranted
		end

		local handler = ProductHandlers[receiptInfo.ProductId]
		if not handler then
			warn(`[ProcessReceipt] Unregistered ProductId: {receiptInfo.ProductId}`)
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end

		local ok, granted = pcall(handler, player, profile)
		if not ok or not granted then
			warn(`[ProcessReceipt] Handler failed for {receiptInfo.ProductId}: {granted}`)
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end

		recordReceipt(profile.Data.ProcessedReceipts, receiptInfo.PurchaseId)
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
end

return {
	ProductHandlers = ProductHandlers,
	Init = initProcessReceipt,
}
```

---

## 3. Clean Big-Number Formatter (`--!strict`)
```lua
--!strict
local SUFFIXES = { "", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc" }

local function formatNumber(n: number): string
	if n ~= n then return "0" end -- NaN guard
	if math.abs(n) == math.huge then return "∞" end
	local sign = if n < 0 then "-" else ""
	local absN = math.abs(n)
	if absN < 1000 then
		return sign .. tostring(math.floor(absN))
	end
	local tier = math.min(math.floor(math.log10(absN) / 3), #SUFFIXES - 1)
	local scaled = absN / (10 ^ (tier * 3))
	local formatted = if scaled >= 100 then string.format("%.0f", scaled)
		elseif scaled >= 10 then string.format("%.1f", scaled)
		else string.format("%.2f", scaled)
	-- Trim trailing zeros after decimal
	formatted = string.gsub(formatted, "%.?0+$", "")
	return sign .. formatted .. SUFFIXES[tier + 1]
end

return formatNumber
```
