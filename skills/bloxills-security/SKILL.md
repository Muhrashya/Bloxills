---
name: bloxills-security
description: >-
  Roblox zero-trust security, anti-exploit, Creator Store/Toolbox free-model
  quarantine, and Luau bug/leak hunting. Covers RemoteEvent/Blink payload
  validation (typeof, math.isfinite, ranges, rate limits, anti-dupe mutexes),
  lag-tolerant server anti-cheat, HttpService:GetSecret, backdoor/malware
  auditing (require(assetId), loadstring, obfuscation), and memory-leak fixes.
license: MIT
metadata:
  author: Bloxills
  version: "3.1.0"
---

# Bloxills Security — Anti-Exploit, Free-Model Quarantine & Bug Hunting

Assume every Roblox client is running a full Luau bytecode executor with arbitrary memory access, metamethod hooks, and fake Remote firing. **Client-side anti-cheats are speed bumps; Server authority is the fortress.**

---

## 1. The 6 Laws of Zero-Trust Roblox Server Code

1. **NEVER Trust Client Values**:
   - Client sends **intent only** (`"BuyItem"`, `itemId = "InfernoBow"`).
   - Server looks up `price`, `unlockRequirement`, `damage`, `rewardAmount`, and `cooldown` exclusively from server-side config tables.
   - NEVER accept `damage`, `price`, `reward`, `isAdmin`, `hasGamepass`, or `targetStats` from the client!
2. **Validate EVERY Remote Parameter (Defense in Depth)**:
   - Check `typeof(arg)` explicitly (exploiters send tables where strings are expected, or `Instance`s where numbers are expected, to crash server scripts!).
   - **NaN & Infinity Trap**: In Luau, `0/0` (`NaN`) bypasses `< 0` and `> max` checks because every comparison with `NaN` evaluates to `false`! Always validate finite numbers:
     ```lua
     local function isFiniteNumber(v: unknown): boolean
     	return typeof(v) == "number" and math.isfinite(v)
     end
     ```
   - Validate **integer quantities** (`qty >= 1 and qty <= 100 and qty == math.floor(qty)`) to prevent `-99999` buy exploits that ADD money to the exploiter!
   - Validate **distance & line-of-sight** on interactables (`(hrp.Position - stationPos).Magnitude <= MAX_INTERACT_DIST + 6`).
3. **Per-Player Rate Limiting & Mutex Locks**:
   - Every Remote needs a server-side token bucket or cooldown timestamp (`os.clock()`).
   - Any async mutation (buying, crafting, trading, opening eggs, claiming daily rewards) MUST acquire a per-player boolean lock (`Busy[player] = true`) BEFORE yielding, released in a cleanup path so rapid-firing 50 remotes in 1 frame can NEVER duplicate items!
4. **Never Leak Secrets**:
   - NEVER hardcode API keys or Discord webhooks in scripts! Store external keys in Creator Hub **Secrets Store** and pass via **`HttpService:GetSecret("KeyName")`** in `RequestAsync` headers (opaque `Secret` object; cannot be printed/leaked).
5. **Never Use `RemoteFunction:InvokeClient()` Without Extreme Care**:
   - An exploiter can hook `OnClientInvoke` to yield forever, permanently hanging your server coroutine! Prefer one-way `RemoteEvent`s with server timeouts.
6. **Never Give Clients Network Ownership of Critical Objects**:
   - Set `part:SetNetworkOwner(nil)` on server-controlled projectiles, boss hitboxes, traps, and currency drops so exploiters can't fling or teleport them across the map!

---

## 2. Creator Store / Toolbox Free-Model Quarantine

**Treat 100% of Creator Store, Toolbox, and Discord-shared free models as untrusted until inspected.** A single hidden 3-line `require(assetId)` inside a decorative tree compromises your entire live game.

1. **Isolate First**: Insert any third-party asset into `ServerStorage/_Quarantine` (where scripts do NOT auto-run). NEVER enable `HttpEnabled` or `LoadStringEnabled` because a free model asks you to.
2. **Extract Visuals Only**: Keep only clean `MeshPart`/`Part`/`SurfaceAppearance`/`ParticleEmitter` instances — delete ALL bundled `Script`/`LocalScript`/`ModuleScript` instances unless line-by-line audited.
3. **Scan Every Descendant** (`script_grep` in Studio MCP or `python scripts/bloxills_audit.py`) for red flags:
   - **External Loaders**: numeric `require(123456789)`, `loadstring`, `getfenv`, `setfenv`, `InsertService`, `GetObjects`.
   - **Obfuscation**: `string.reverse`, `string.char(`, `\104\116\116` byte escapes, 5,000-char single-line blobs, whitespace pushed off-screen.
   - **Deceptive Names**: `AntiLag`, `Fix`, `Vaccine`, `Infection`, `Spread`, `WeldScript`, `MainModule`, `Loader`, `RoSync`, or `RunContext = Server` hidden inside a decorative rock/chair!
   - **Unauthorized Services**: `HttpService`, `MarketplaceService` (`PromptPurchase`), `TeleportService`, `DataStoreService`, or `Players:BanAsync` inside a visual prop.
4. **Emit One Explicit Verdict**: `SAFE — VISUAL CONTENT ONLY` | `SAFE — WITH REVIEWED SCRIPTS` | `QUARANTINE` | `REJECT / DELETE IMMEDIATELY`.

---

## 3. Lag-Tolerant Server Movement & Combat Anti-Cheat

False positives banning laggy mobile players ruin games faster than exploiters. Design **rubber-band first, flag second, ban on clear pattern** (exact code in [references/threat-model-and-debugging.md](./references/threat-model-and-debugging.md)):
- **Speed / Teleport Check**: Track horizontal `(currPos - lastPos)` on `Heartbeat` (`dt` scaled). Allow grace for `player:GetNetworkPing()`, server-authorized teleports/dashes/knockback (`TeleportGraceUntil[player] = os.clock() + 1.5`), and falling gravity. On violation, **rubber-band `PivotTo(lastValidCFrame)`** and increment a decaying strike counter rather than instant-banning on 1 spike!
- **Noclip Check**: Short raycast from `lastValidPos` to `currPos` filtered to `CanCollide == true` walls (`CollisionGroup`). Rubber-band back if passing cleanly through solid map geometry.
- **Combat Validation**: Verify `attackCooldown`, `attackerAlive`, `targetAlive`, `distance <= weaponRange + pingTolerance`, facing cone dot-product, and optional `Workspace:Raycast` obstruction check.

---

## 4. Systematic Roblox Bug & Memory-Leak Hunting Playbook

When the user reports a bug, crash, desync, or memory leak:
1. **Reproduce & Pinpoint Layer**: Is it Server-only, Client-only, Replication/Streaming (`WaitForChild` infinite yield!), or Timing/Race condition?
2. **Hunt Classic Roblox Silent Bugs**:
   - **Connection Leaks**: `.Touched`, `.Heartbeat`, `.CharacterAdded`, or UI button connections created inside loops/respawns without `:Disconnect()` / `Janitor` / `Trove` → memory climbs linearly and callbacks fire 2×, 4×, 10× per click!
   - **Character Reference Stale Closure**: Caching `local char = player.Character` at top of a LocalScript breaks after the first death! Always reconnect via `player.CharacterAdded` or set `ResetOnSpawn` intentionally.
   - **StreamingEnabled Nil Crashes**: Accessing `workspace.Shop.Door` directly on client fails when streamed out! Use `CollectionService:GetInstanceAddedSignal` or `ModelStreamingMode = Atomic/Persistent`.
   - **Yield-Induced Race Conditions**: Two `PlayerAdded` or remote calls racing across `task.wait` / DataStore yield.
   - **Instance Parent-Before-Property Bug**: Setting `Instance.new("Part", workspace)` fires replication before properties are configured. Always configure properties FIRST, then set `.Parent` LAST!
3. **Studio MCP Diagnostics**: When connected, use `rbx-debug`, `rbx-luau-heap-profiling`, `rbx-perf-profiling`, `rbx-network-simulator`, and `get_console_output` to verify root cause instead of guessing.
