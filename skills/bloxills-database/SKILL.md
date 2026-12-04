---
name: bloxills-database
description: >-
  Roblox database and persistence engineering skill. Covers `ProfileStore`
  session locking & reconciliation, `DataStoreService` (`UpdateAsync`,
  `BindToClose`), `OrderedDataStore` leaderboards, `MemoryStoreService` cross-
  server state, `MessagingService`, schema migrations, and GDPR erasure.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Database — Zero-Data-Loss Roblox Persistence

Data loss and item duplication destroy Roblox game reputations overnight. NEVER use raw `DataStore:SetAsync()` for player profiles. Engineer persistence with **session locking, schema versioning, atomic mutations, and graceful degradation**.

---

## 1. Choose the Right Roblox Storage Service

| Service | Best For | Limits & Rules |
| :--- | :--- | :--- |
| **`ProfileStore`** (over `DataStoreService`) | All persistent player profiles (currency, inventory, pets, quests, receipts, settings) | Session-locked via `UpdateAsync`, auto-saves periodically, reconciles missing keys, protects against server-hop item duplication! Max 4 MB per key (keep profiles **< 100 KB**). |
| **`OrderedDataStore`** | Global Top-100 leaderboards (Top Cash, Top Power, Weekly Wins) | Stores **positive integers only** (for big numbers `> 2^53`, store logarithmic encoded integers: `math.floor(math.log10(val) * 1e6)`!). Refresh display boards every `60–120s` (NEVER per-second!). |
| **`MemoryStoreService`** | Ephemeral cross-server state: Matchmaking queues, Global Auction House, Party lobbies, Cross-server locks, Live event counters | Ultra-low latency, **TTL-bound** (auto-expires, max 45 days), high throughput (`1000 + 120 * players` req/min). NEVER store permanent player purchases here! |
| **`MessagingService`** | Real-time cross-server announcements, Global Admin bans/kicks, Live Event triggers, Global Mythic Hatch broadcasts | Best-effort pub/sub (1 KB max payload, no guaranteed delivery if server offline — pair with DataStore for durable state). |

---

## 2. Mandatory `ProfileStore` Rules (2026 Standard)

Full production module in [references/persistence-patterns.md](./references/persistence-patterns.md):
1. **Always pass `Cancel`** to `PlayerStore:StartSessionAsync(key, { Cancel = function() return player.Parent ~= Players end })` so fast disconnects don't lock profiles unnecessarily.
2. **Always call `profile:AddUserId(player.UserId)`** immediately after load so Roblox's automated GDPR Right-to-Erasure metadata tracks the player's data keys!
3. **Always call `profile:Reconcile()`** and run explicit **Schema Version Migrations** (`SchemaVersion = 1 → 2 → 3`) before exposing `profile.Data` to game systems.
4. **Connect `profile.OnSessionEnd`**: Clear local cache and `player:Kick("Data session ended elsewhere. Please rejoin.")` so a stolen session can NEVER mutate stale memory!
5. **Loop existing `Players:GetPlayers()`** on server boot (handles fast Studio loads where player joins before script connects `PlayerAdded`).
6. **Clean Shutdown**: `ProfileStore` hooks `game:BindToClose` automatically, AND always call `profile:EndSession()` on `Players.PlayerRemoving`.
7. **Studio Safety**: Use a separate store name or `ProfileStore.Mock` toggle during risky schema tests so you don't corrupt live production data!

---

## 3. Schema Design & Anti-Bloat Rules

- **Version Every Profile**: Include `SchemaVersion: number`, `ProcessedReceipts: { string }`, `CreatedAt: number`, `LastLogin: number`.
- **Store IDs, Not Instances**: Never try to serialize Roblox `Instance`s, `Color3`s, `Vector3`s, or `CFrame`s directly (JSON serialization fails!). Store compact tables (`{ Id = "InfernoBow", Lvl = 3, Mut = "Rainbow" }` or `{ r, g, b }`).
- **Avoid Mixed Dictionaries & Arrays**: Roblox DataStore JSON forbids tables containing BOTH numeric array indices and string keys, and forbids non-string dictionary keys (like `[player]` or `[1005]` sparse numbers — convert IDs to strings `tostring(id)`!).
- **Data Replication Boundary**: Never fire the entire 50 KB `profile.Data` to clients on every coin pickup! Replicate **delta updates** (via `Replica`, `Charm`, or typed delta remotes) containing ONLY client-relevant state.

---

## 4. Atomic Multi-Player Operations (Trading / Gifting)

To prevent the classic **"Trade + Disconnect Dupe"**:
1. Both players MUST have active verified `ProfileStore` sessions in the **same server**.
2. Acquire an **in-memory server trade lock** (`TradeLocked[player] = true`) blocking all other inventory mutations, drops, crafts, or sales while locked.
3. Re-verify BOTH players still own the exact unique item UUIDs (`HttpService:GenerateGUID(false)`) at the moment of final confirmation.
4. Swap items **synchronously in one non-yielding function** (zero `task.wait` or `pcall` yields between removing from Player A and adding to Player B!).
5. Immediately call `profileA:Save()` & `profileB:Save()` (or record a trade journal ID) before releasing the lock.
