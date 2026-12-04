---
name: bloxills-audit
description: >-
  Roblox Audit & Spec-Match Verification engine. Checks codebases and Studio
  places against GDD/specs and 50+ production quality rules (security,
  ProcessReceipt, PolicyService, ProfileStore, deprecated 2026 APIs,
  map/UI/mobile optimization, memory leaks) via `scripts/bloxills_audit.py`.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
  role: verifier
---

# Bloxills Audit — Spec-Match & Full-Spectrum Quality Gate

Never rubber-stamp a Roblox game or script as "looks good." Perform an **evidence-based audit** combining automated static analysis, requirement/spec matching, live Studio MCP verification (when connected), and domain rubric grading.

---

## Audit Workflow (5 Phases)

### Phase 1: Automated 50+ Rule Static & Deprecated-API Scan
Run the bundled Bloxills static auditor against the target project directory or `.rbxlx` place file:

```bash
python scripts/bloxills_audit.py <project_path> --spec <optional_spec_md> --format markdown
```

(Or `node scripts/bloxills.mjs audit <project_path>`).
The scanner automatically checks **50+ high-signal 2026 Roblox rules** (full deprecated-API reference in [references/deprecated-apis.md](./references/deprecated-apis.md)) across:
- **Security & Exploit Surface**: Unvalidated `OnServerEvent`/`OnServerInvoke`, client-trusted currency/damage/price/admin arguments, `loadstring` / numeric `require(assetId)` / `getfenv`/`setfenv` backdoors, hardcoded Discord webhooks/API keys, `InvokeClient()` hang exploits, client-side admin booleans, untrusted `TeleportData` reads.
- **Economy & Compliance**: Multiple `ProcessReceipt` bindings, missing `PurchaseId` idempotency / `NotProcessedYet`, gacha/egg/spin systems missing `PolicyService` (`ArePaidRandomItemsRestricted`), legacy `GamePassService:PlayerHasPass` / `AdService:ShowVideoAd`.
- **Database & Persistence**: Raw `DataStoreService:SetAsync`, missing `ProfileStore`/`BindToClose`, `GlobalDataStore:OnUpdate`.
- **Chat & Text Safety**: Legacy `Chat` service, `GetChatForUserAsync()` (returns empty string!), unfiltered player-authored text displayed in UI/signs.
- **Deprecated 2026 Engine APIs**: `wait`/`spawn`/`delay`, `Lighting.Technology`, `Ray.new`/`FindPartOnRay`/`Region3`, `Humanoid:LoadAnimation`, `Instance.new(class, parent)`, `BodyVelocity`/`BodyGyro`/`BodyPosition`, `BasePart.Velocity`/`RotVelocity`, `PhysicsService:RegisterCollisionGroup`/`SetPartCollisionGroup`, `Model:SetPrimaryPartCFrame`, `GuiObject.Draggable`, `GuiObject:TweenPosition`/`TweenSize`, `TeleportService:Teleport`/`ReserveServer`, `PathfindingService:FindPathAsync`, `Instance:Remove()`, `AudioPlayer.AssetId`, `Decal.Texture`.
- **Performance, Map & Memory Leaks**: `while true do`, `GetDescendants()` or `TweenService:Create()` inside `Heartbeat`/`RenderStepped`/`PreRender`, server-spawned `ParticleEmitter`s, missing `--!strict`, `TextScaled` without `UITextSizeConstraint`.

### Phase 2: Spec & Requirement Match Verification
Compare what actually exists in code/Studio against the user's request, grill decisions, or `docs/GDD-SPEC.md`:
1. List every promised feature, user flow, UI screen/animation, object, remote endpoint, economy rule, and Acceptance Criterion (`AC-01`, `AC-02`, ...).
2. Verify **end-to-end wiring** (Client UI/Input → Remote → Server validation → Data mutation → Replication → Visual/Jelly/VFX/Audio feedback).
3. Grade strictly as **`MATCHED`**, **`PARTIAL`**, **`MISSING`**, or **`DRIFT`**.

### Phase 3: Live Studio MCP Verification (When Connected)
If Roblox Studio MCP is active, also run:
1. `rbx-scene-analysis` + `bloxills-optimization` map audit → check triangle counts, draw calls, `CollisionFidelity`, `SLIM` LOD, shadow lights, unanchored parts, and server particles.
2. `rbx-device-simulator-lua` + `screen_capture` → visually inspect UI at Phone Landscape, Phone Portrait, Tablet 4:3, Console 10-foot, and 1080p Desktop.
3. `rbx-process-receipt-misuse` & `rbx-network-simulator` → verify purchases and 3G/4G lag resilience.
4. `rbx-perf-profiling` + `rbx-luau-heap-profiling` → confirm `< 16.6 ms` frame time, flat memory slope, and `game.ServerLowMemoryWarning` hook.
5. `start_stop_play` + `get_console_output` → confirm **0 runtime errors** and **0 unexpected warnings**.

### Phase 4: Multi-Domain Rubric Grading
Score every applicable domain using [references/audit-rubric.md](./references/audit-rubric.md) (`CRITICAL` / `HIGH` / `MEDIUM` / `LOW`).

### Phase 5: Report & Closed-Loop Remediation
Present the **Bloxills Audit & Match Scorecard** (`SHIP READY` | `CONDITIONAL PASS` | `BLOCKED`) with exact `file:line` fixes and Spec-Match table. When asked to fix findings, route each issue to its owning specialist skill and **re-run the audit** until Critical = 0 and Spec Match = 100%.
