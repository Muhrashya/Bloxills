---
name: bloxills-economy
description: >-
  Roblox game economics, monetization, and compliance skill. Covers currency
  faucets/sinks, progression & prestige curves, big-number formatting, ethical
  GamePasses/DevProducts/Daily Rewards, single idempotent `ProcessReceipt`,
  `PolicyService` gacha/trading compliance, `AnalyticsService`, and
  `ConfigService`.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Economy — Progression Math, Monetization & Compliance

A broken economy kills games faster than bugs: too stingy and players quit in 2 minutes; too inflationary and trading collapses in a week; non-compliant paid random items get your experience moderated.

---

## 1. Faucet & Sink Engineering

Every currency MUST have explicit **Faucets** (sources) and **Sinks** (permanent drains) modeled BEFORE writing shop code (exact formulas in [references/monetization-and-curves.md](./references/monetization-and-curves.md)):

| Economy Layer | Faucets (Inflow) | Sinks (Permanent Outflow) | Health Check |
| :--- | :--- | :--- | :--- |
| **Soft Currency** (Cash, Coins, Gold) | Core loop reps/kills, quests, daily rewards, friend boosts, selling drops | Gear/bench/bow tiers, area unlocks, crafting/enchanting rerolls, rebirth resets, market/auction tax (5–10%) | Time-to-next-upgrade grows smoothly: `20s → 1m → 3m → 8m → 20m` (NEVER sudden 10-hour paywall walls!) |
| **Hard / Premium Currency** (Gems, Tickets) | Robux packs, rare achievements, milestone quests, daily Day-7 streak | Cosmetics, convenience slots, boost potions, battlepass skips | Free players can earn small steady trickles so they learn the value of spending |
| **Power / Stat Progression** | Training reps, equipped pets/weapons, rebirth multipliers | Rebirth/Prestige reset (converts flat power into permanent multiplier) | Keep upgrades meaningful (`+35% to +100%` jump per tier so players FEEL every purchase!) |

---

## 2. Mandatory Legal & Platform Compliance (CRITICAL)

### A. Paid Random Items (`PolicyService` — NEVER SKIP!)
If your game has **eggs, crates, spin wheels, rerolls, or gacha** purchasable with Robux OR with a currency purchasable with Robux:
1. Call `PolicyService:GetPolicyInfoForPlayerAsync(player)` on player join (wrapped in `pcall`; default to **restricted (`true`)** if the call errors — fail safe!).
2. Check **`policy.ArePaidRandomItemsRestricted`**:
   - If `true`: **Block server-side** AND hide/swap UI to a compliant **Direct-Purchase / Deterministic Rotation** or **Earned-Only (Non-Robux) Currency** option.
3. Check **`policy.IsPaidItemTradingAllowed`** before allowing trading of paid items.
4. **Display Exact Odds**: Show transparent percentage drop chances (via `DETAILS` / `ODDS` button) on every egg/crate!
5. Always verify with Studio's **Test → Player Emulator → Policy Settings**!

### B. Bulletproof `MarketplaceService.ProcessReceipt` (CRITICAL)
- Assign `MarketplaceService.ProcessReceipt` in **EXACTLY ONE Server Script** (assigning a second callback silently overwrites the first and breaks purchases!).
- **Strict Idempotency Flow**:
  1. Look up player's active `ProfileStore` profile. If not loaded yet, return `Enum.ProductPurchaseDecision.NotProcessedYet` (Roblox will retry safely!).
  2. Check if `receiptInfo.PurchaseId` is ALREADY in `profile.Data.ProcessedReceipts` (FIFO ring buffer of last 100–200 IDs). If already present, return `PurchaseGranted` immediately without double-granting!
  3. Grant the item/currency + record `receiptInfo.PurchaseId` inside `profile.Data` atomically.
  4. Flush/confirm persistence (`profile:Save()` / verified session) and ONLY THEN return `Enum.ProductPurchaseDecision.PurchaseGranted`!
  5. On any error/nil profile, return `Enum.ProductPurchaseDecision.NotProcessedYet` — NEVER `PurchaseGranted` on failure!
- Also pair with official Studio skill `rbx-process-receipt-misuse` during audits.

---

## 3. High-Retention Live-Ops & Ethical Monetization

- **Starter Pack (Timed First-Session Offer)**: High-value one-time bundle (e.g., 49–149 Robux) giving an immediate noticeable boost + exclusive visual pet/weapon. Show clean countdown (`10:34:47`) without aggressive fullscreen spam.
- **Daily Rewards (7-Day Streak)**: Escalating free rewards culminating in a **Hero Day-7 Prize** (e.g., Rainbow Pet + Boosts) with optional `"UNLOCK ALL"` DevProduct skip.
- **Friend Boost (`+10%` per friend in server, capped at `+50%`)**: Drives organic social invites (`SocialService:PromptGameInvite`) directly from HUD and world NPC stands.
- **Live Balancing, Rewarded Video & Telemetry**:
  - Use **`MarketplaceService:GetPassOwnershipAsync`** / `UserOwnsGamePassAsync`, **`GetProductInfoAsync`**, and **`AdService:ShowRewardedVideoAdAsync`** (gated by `PolicyService` `AreAdsAllowed`!) — never deprecated `GamePassService:PlayerHasPass` or `AdService:ShowVideoAd`.
  - Revoke refunded Developer Product perks cleanly if handling Roblox Transaction Refunded notifications.
  - Validate every currency delta with **`math.isfinite(amount)`** (`amount > 0`) before mutating balances!
  - Instrument **`AnalyticsService:LogEconomyEvent`** (Sources & Sinks with `Enum.AnalyticsEconomyFlowType.Source / Sink` and `Enum.AnalyticsEconomyTransactionType`) and **`LogOnboardingFunnelStepEvent`** so you see exact drop-off steps and inflation curves live!
  - Store tunable multipliers, egg prices, event rates, and limited offers in **`ConfigService`** so you can rebalance live without restarting servers!

---

## 4. Anti-Patterns to Reject
- Hardcoding item prices on the Client and trusting `BuyItem:FireServer(itemName, price)`.
- Uncapped exponential numbers exceeding IEEE-754 double precision (`> 2^53 ≈ 9e15` loses integer precision; `> 1.79e308` overflows to `inf`!). Use clean suffix formatters (`K, M, B, T, Qa, Qi, Sx`) and a `BigNum` (mantissa + exponent) module if your simulator exceeds `1e15`.
- Pay-to-win walls in the first 3 minutes (tanks Day-1 retention and destroys Roblox algorithm discovery!).
- Multiple scripts binding `MarketplaceService.ProcessReceipt`.
