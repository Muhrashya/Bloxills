# Bloxills 15-Domain Audit Rubric

Use this rubric to grade every applicable domain during `/bloxills audit`. A **Verdict = SHIP READY** requires **0 Criticals**, **0 Highs**, and **100% Spec Match** on MVP Acceptance Criteria.

---

## 1. Security & Anti-Exploit (`bloxills-security`)
- [ ] Zero client-trusted prices, damage values, reward amounts, cooldowns, or admin flags.
- [ ] Every `OnServerEvent` / `OnServerInvoke` validates argument types (`typeof`), finite numbers (`val == val and math.abs(val) < math.huge`), integer/range bounds, and per-player rate limits.
- [ ] Zero numeric `require(12345678)` or `loadstring` backdoors; zero exposed Discord/API tokens in client scripts.
- [ ] Multi-step mutations (trading, gifting, crafting, upgrading) use server-side mutex/lock flags to prevent race-condition duplication.
- [ ] Movement/combat anti-cheat accounts for ping/teleport legibility (no false kicks on lag spikes).

## 2. Database & Persistence (`bloxills-database`)
- [ ] Player profiles use `ProfileStore` (or equivalent session-locked `UpdateAsync` wrapper) — never raw `SetAsync` for profiles.
- [ ] `Cancel` callback passed to `StartSessionAsync`; `profile:AddUserId(player.UserId)` called for GDPR; `profile:Reconcile()` runs on load.
- [ ] `PlayerRemoving` + `game:BindToClose` cleanly flush sessions without dropping data on server shutdown.
- [ ] All DataStore/MemoryStore/MessagingService calls are `pcall`-wrapped with exponential backoff and budget awareness.

## 3. Economy, Monetization & Compliance (`bloxills-economy`)
- [ ] Exactly ONE `MarketplaceService.ProcessReceipt` callback assigned globally; tracks processed `PurchaseId` inside persistent player data before returning `Enum.ProductPurchaseDecision.PurchaseGranted`.
- [ ] Paid random items (eggs, crates, spins) check `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted` server-side AND client-side, with a compliant fallback and displayed odds.
- [ ] Currency sinks balance faucets; big-number formatting (K/M/B/T/Qa) handles overflow cleanly (`> 1e15` safe or BigNum).
- [ ] `AnalyticsService` economy/funnel events instrumented for key monetization & retention steps.

## 4. UI & UX (`bloxills-ui`)
- [ ] Zero overlap/clipping on Mobile Landscape (iPhone SE / standard 19.5:9), Mobile Portrait (if supported), Tablet (4:3), and 1080p/4K Desktop.
- [ ] Safe areas respected (`ScreenInsets.CoreUISafeInsets` or explicit topbar clearance); interactive buttons >= 44×44 logical px on mobile.
- [ ] Visual hierarchy & archetype consistency: cohesive palette, legible contrast, clear primary CTA, consistent strokes/corners/typography.
- [ ] Responsive micro-interactions (hover/press scale tweens, modal open/close springs, disabled states, clear error/success toasts).
- [ ] Touch + Keyboard + Gamepad navigation verified (no hover-only dead ends).

## 5. Animation & Game Feel (`bloxills-animation`)
- [ ] Uses `Animator:LoadAnimation` (not deprecated `Humanoid:LoadAnimation`) with proper `AnimationPriority` layering (`Idle` < `Movement` < `Action`..`Action4`).
- [ ] Combat/interaction animations feature anticipation, snappy active frames, hitstop/impact emphasis, and clean recovery/blending.
- [ ] Camera transitions/shake/FOV kicks restore cleanly on death, ragdoll, or UI open (no permanently stuck camera).

## 6. VFX (`bloxills-vfx`)
- [ ] All cosmetic VFX spawn and run **client-side** (server replicates lightweight event/IDs only, never `ParticleEmitter` spam on server).
- [ ] Pooled or cleaned up deterministically via `Debris`/timers/`Janitor` (zero orphan parts/emitters in `Workspace`).
- [ ] Respects quality settings / "Low VFX" toggle; `LightEmission` and `Bloom` tuned so bright effects don't blind the viewport.

## 7. Maps & Level Design (`bloxills-maps`)
- [ ] Proportions calibrated to avatar metrics (R6/R15 height ~5–6 studs; comfortable doorways >= 7×10 studs; stair steps <= 1.2 studs).
- [ ] Clear sightlines, landmarks, and spawn-to-objective readability within 3 seconds of joining.
- [ ] Large maps properly configured for `Workspace.StreamingEnabled` (`ModelStreamingMode`, `WaitForChild` safety, no broken cross-map references).
- [ ] Zero z-fighting overlapping parts, zero accidental unanchored scenery, proper `CanCollide`/`CanQuery`/`CanTouch` flags (`false` on decorative props!).

## 8. 3D Sculpting & Assets (`bloxills-sculpting`)
- [ ] Meshes within triangle budget (props < 2k tris, hero assets < 10k tris, characters < 15k tris); smooth normals without faceted artifacts.
- [ ] `CollisionFidelity` set intentionally (`Box`/`Hull` for props, `Default` only where concave collision is required; never `PreciseConvexDecomposition` on hundreds of tiny decorative meshes).
- [ ] Minimal or zero runtime CSG Unions in performance-critical areas.

## 9. Textures & PBR (`bloxills-textures`)
- [ ] Consistent texel density and art direction across `SurfaceAppearance` and `MaterialVariant` assets.
- [ ] Normal maps use OpenGL green-channel orientation (or verified non-inverted in Studio); Roughness/Metalness calibrated (no plastic-shiny dirt or chalky chrome).
- [ ] Texture resolution budgeted (512px props, 1024px hero/trim sheets) to stay safe on low-RAM mobile devices.

## 10. Lighting & Color Grading (`bloxills-lighting`)
- [ ] Uses modern Unified Lighting (`Lighting.LightingStyle`, `Lighting.PrioritizeLightingQuality`) — not deprecated `Technology`.
- [ ] `Atmosphere`, `ColorCorrectionEffect`, `BloomEffect`, `SunRaysEffect` work in harmony without crushed blacks, clipped whites, or washed-out UI readability.
- [ ] Zone/time-of-day transitions tween smoothly without jarring frame pops.

## 11. Weather & Environment (`bloxills-weather`)
- [ ] Weather particles are strictly **camera-local client volumes** (never map-wide particle grids).
- [ ] Server owns weather state + timestamp; late joiners sync immediately to current weather & wind (`Workspace.GlobalWind`).

## 12. Audio & Sound Design (`bloxills-audio`)
- [ ] Modern Audio API (`AudioPlayer`/`AudioEmitter`/`Wire`) or cleanly managed `Sound` groups with user-adjustable SFX/Music volume sliders.
- [ ] Repeated SFX (hits, footsteps, UI taps, XP ticks) apply subtle pitch randomization (`0.93–1.07`) and concurrency limits so audio never clips or distorts.

## 13. Admin & Moderation (`bloxills-admin`)
- [ ] Admin permissions checked **strictly on the server** on EVERY command invocation (never trusting client UI visibility).
- [ ] Bans use `Players:BanAsync` with `DisplayReason` + `PrivateReason`; every privileged action writes an immutable audit entry (who, target, command, args, timestamp).

## 14. Architecture & Performance (`bloxills-architecture`)
- [ ] `--!strict` typed Luau; zero deprecated `wait`/`spawn`/`delay`/`Ray.new`; zero `Instance.new(class, parent)`.
- [ ] All connections/instances cleaned up on player leave / character death / object destroy (`Janitor`/`Trove`).
- [ ] Network payload bandwidth lean (batched updates, `UnreliableRemoteEvent` or `Blink`/`ByteNet` for high-frequency positions/VFX).
- [ ] Studio performance targets met: Frame time < 16.6 ms, Server Heartbeat stable, Memory flat over 10-minute stress test.

## 15. Community & Spec Fit (`bloxills-community`)
- [ ] Genre-expected affordances present (codes/settings/feedback/index/shop/sound toggle/tutorial flow as applicable).
- [ ] Every locked decision from `/bloxills grill` or `GDD-SPEC.md` verified end-to-end.
