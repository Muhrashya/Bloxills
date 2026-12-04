---
name: bloxills-admin
description: >-
  Roblox admin panel, command bar, and moderation skill. Covers
  Cmdr/Centurion/Conch, custom Admin Dashboard UI, server-enforced RBAC,
  `Players:BanAsync` & `GetBanHistoryAsync`, cross-server `MessagingService`
  moderation, live-ops controls, and tamper-proof audit logs.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Admin — Secure Admin Panels, Moderation & Live-Ops

An insecure admin panel is a **catastrophic single point of failure** — one unguarded remote gives an exploiter total control over your game economy and player bans. Build admin tools with **zero-trust server RBAC, official Ban API, clean operator UI, and immutable audit logs**.

---

## 1. Zero-Trust RBAC Architecture (Non-Negotiable)

Never check admin status solely by hiding the UI button on the client!
1. **Define Explicit Privilege Tiers** (in a `ServerScriptService` module — NEVER modifiable by clients):
   - `Tier 0 — Player`: Standard user.
   - `Tier 1 — Helper / QA`: View stats, spectate, teleport self, bug-repro read-only tools.
   - `Tier 2 — Moderator`: Kick, mute/chat restrict, temporary `BanAsync` (max 7 days), view `GetBanHistoryAsync`, global server announce.
   - `Tier 3 — Senior Admin`: Permanent `BanAsync` / `UnbanAsync`, cross-server kick/announce (`MessagingService`), trigger live events.
   - `Tier 4 — Owner / Lead Dev`: Grant/deduct currency or items, wipe/rollback `ProfileStore` backup, execute live `ConfigService` overrides, run server diagnostics.
2. **Server Verification on EVERY Call**:
   - Verify `player.UserId == game.CreatorId`, explicit Owner/Admin UserId allowlists, or Group role lookup (`GroupService:GetRolesInGroupAsync` / `player:IsInGroupAsync`, cached safely with `pcall` on join) inside the server handler for EVERY command & panel action!
   - **Never let lower-tier staff act on equal-or-higher-tier staff** (`actorRank > targetRank`).
   - **Never ship client-side `loadstring` / arbitrary code execution commands** in production places!

---

## 2. Command Bar vs Custom Admin Dashboard UI

Best-in-class Roblox games ship **BOTH** (detailed implementation in [references/rbac-and-commands.md](./references/rbac-and-commands.md)):
1. **Developer Command Console** (`Cmdr`, `Centurion`, or `Conch`):
   - Lightning-fast keyboard autocomplete (`F2` / `;`), strict typed arguments (`player`, `number`, `itemId`, `duration`), built-in `BeforeRun` server permission hook.
   - Ideal for rapid debugging, testing economy states, spawning bosses, and power-user admins.
2. **Visual Admin Panel UI** (Clean Dark Glass Modal, hotkey + mobile toggle button ONLY replicated to authorized admins via `ServerStorage`!):
   - **Players Tab**: Searchable player list with UserId, AccountAge, Ping, Current Cash/Power, quick actions (`Spectate`, `Bring`, `Goto`, `Kick`, `Ban Modal` with preset durations + mandatory reason).
   - **Moderation & Ban History Tab**: Lookup offline UserId via `Players:GetBanHistoryAsync(userId)`, issue `Players:BanAsync` (`ApplyToUniverse = true`, `ExcludeAltAccounts = false` for exploiters) or `Players:UnbanAsync`.
   - **Economy & Data Tab (Owner-only)**: Inspect player's live `ProfileStore` summary, grant/remove currency/items with mandatory **Reason** field + confirmation prompt.
   - **Live Events & Server Tab**: Trigger global `MessagingService` announcement banner, start 2× Luck / Storm / Boss Event across all servers, toggle server lock, view Server FPS / Memory / Player Count.
   - **Audit Log Tab**: Scrollable live & historical log of every privileged action (`[Timestamp] [AdminName] -> [Action] on [Target] | Reason`).

---

## 3. Official Roblox Ban API & Immutable Audit Trail

- **Use `Players:BanAsync` + `Players:UnbanAsync` + `Players:GetBanHistoryAsync`** (NEVER roll custom DataStore-only kick loops when Roblox's native Ban API supports cross-universe enforcement AND automatic alt-account detection!).
- Always provide BOTH:
  - `DisplayReason` (clear, polite, policy-compliant message shown to player, <= 400 chars)
  - `PrivateReason` (internal moderator ID + evidence + exact offense, <= 1000 chars)
- **Immutable Audit Logging**:
  - Append every Tier 2–4 action to an `AuditLog` DataStore (keyed by date bucket `Audit_YYYY-MM-DD` via `UpdateAsync`) AND optionally dispatch to an external admin log proxy so a rogue moderator cannot silently grant themselves 1B coins or unban friends without leaving a permanent trail!

---

## 4. Anti-Patterns to Reject
- Putting `AdminGui` inside `StarterGui` for all players and hiding it with `Visible = false` (exploiters simply toggle `Visible = true` and inspect all remote names!). Clone `AdminGui` from `ServerStorage` ONLY into verified admins' `PlayerGui`!
- Letting moderators issue permanent bans or give unlimited currency without separation of duties.
- Missing reason validation (blank reasons break moderation appeals and audit accountability).
