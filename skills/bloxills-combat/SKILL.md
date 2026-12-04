---
name: bloxills-combat
description: >-
  Server-authoritative Roblox combat systems skill. Covers melee M1 combos,
  ranged weapons, active abilities, stamina/cooldowns, lag-tolerant
  `Shapecast`/`Spherecast` hit detection, damage modifiers, stacking status
  effects with cleanup, parry/evasive anti-stunlock, and kill credit.
license: MIT
metadata:
  author: Bloxills
  version: "3.0.0"
---

# Bloxills Combat — Authoritative Weapons, Abilities & Status Effects

Great Roblox combat feels **instant on the client** while remaining **100% cheat-proof on the server**. Never trust client damage numbers, hit confirmations without spatial validation, or unprotected stun chains.

---

## 1. The Server-Authoritative Combat Contract

| Step | Client Role (Zero-Latency Feel) | Server Role (Single Source of Truth) |
| :--- | :--- | :--- |
| **1. Input** | `InputActionSystem` triggers attack → immediately starts anticipation anim + local audio/swing trail | Receives tiny intent `{ SkillId, AimOrigin, AimDir, ClientTime }` |
| **2. Gatekeeping** | Local cooldown preview prevents UI double-taps | Verifies player alive, not stunned/silenced, sufficient stamina/energy, server `os.clock()` cooldown elapsed, rate-limit OK |
| **3. Hit Detection** | Optional client hit-prediction marker for ultra-snappy feedback | Runs authoritative `workspace:Shapecast`/`Spherecast`/`Raycast` (or validates client target candidate against max weapon reach + ping tolerance + LOS raycast + facing cone!) |
| **4. Damage & Status** | Never writes health directly | Computes damage from server `WeaponCatalog`, applies defense/crit/resistance/block/parry/iframe modifiers, mutates HP, applies status effects |
| **5. Broadcast Juice** | Renders hitstop (`0.04–0.08s`), knockback VFX, floating damage numbers, camera trauma, dual-layer HP bar lag trail | Broadcasts lightweight `{ HitPos, Damage, IsCrit, EffectId, TargetId }` to nearby clients |

---

## 2. Core Combat Subsystems (Avoid Classic Roblox Combat Bugs!)

1. **Deterministic Balance Tables**: Define every weapon and ability in a shared immutable config (`ReplicatedStorage/Shared/Config/CombatCatalog.luau`) with `{ Windup, ActiveWindow, Recovery, Cooldown, StaminaCost, Range, Damage, Knockback, GuardBreak, StatusApplied }`.
2. **State Machine & Anti-Stunlock Rules**:
   - Track explicit per-character combat state flags (`Attacking`, `Blocking`, `ParryWindow`, `Stunned`, `Ragdolled`, `IFrames`, `Dashing`) on the server (mirrored to client via Attributes for UI/anim reactivity).
   - **Always ship counterplay**: Give players an **Evasive / Ragdoll Cancel** (cooldown `20–30s`) AND brief **post-knockdown IFrames (`0.6–1.0s`)** so 1 combo or 2v1 teamers cannot infinitely stunlock victims!
   - **Parry / Perfect Block**: First `0.18–0.25s` of Block triggers Parry → negates damage, stuns attacker briefly, plays metallic chime + hitstop + spark flash!
3. **Status Effect Engine (Duration, Stacking & Guaranteed Cleanup)**:
   - Store active statuses per target (`Burn`, `Freeze`, `Bleed`, `Slow`, `SpeedBuff`, `Shield`, `Silence`) with `{ ExpiresAt, Stacks, MaxStacks, SourceUserId, TickInterval }`.
   - Choose explicit stack policy per effect: **`RefreshDuration`** (slows), **`StackIntensity`** (bleed up to 5×), or **`HighestWins`** (speed buffs).
   - **ALWAYS clear all status effects & restore `WalkSpeed`/`JumpHeight` on `Humanoid.Died` and `PlayerRemoving`!**
4. **Damage Attribution & Kill/Assist Credit**:
   - Maintain a decaying threat table `DamageLog[victim][attackerUserId] = { TotalDamage, LastHitAt }` (10–15s assist window).
   - On death, award kills to last/top hitter and proportional XP/loot assists to every contributor who dealt `>= 15%` HP — prevents kill-stealing toxicity on world bosses!

---

## 3. Combat Feel Integration Checklist
- Pair with **`bloxills-animation`** (`GetMarkerReachedSignal("HitStart")`, `Action2/3/4` priority layering, hitstop, camera trauma).
- Pair with **`bloxills-vfx`** (curved crescent slash meshes, parry sparks, anime impact frames, client-only pooling).
- Pair with **`bloxills-audio`** (3-layer impact audio: transient crack + bass thump + material ring).
- Pair with **`bloxills-physics`** (`Shapecast` `Margin`/`SizeGradient`, `LinearVelocity` knockback, or `AuthorityMode = Server` for competitive PvP).

## Next
- Secure every combat remote and hitbox check with **`/bloxills security`**, polish animation/VFX feel with **`/bloxills anim`** & **`/bloxills vfx`**, and stress-test with 2+ clients in **`/bloxills audit`**!
