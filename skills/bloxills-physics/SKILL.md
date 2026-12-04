---
name: bloxills-physics
description: >-
  Roblox physics, spatial queries, constraints, vehicles, projectiles, and
  Server Authority skill. Covers `Raycast`/`Blockcast`/`Spherecast`/`Shapecast`
  (`Margin`/`SizeGradient`), `BindToCollisionSummaries`,
  `workspace:RegisterCollisionGroup`, Mover/Mechanical Constraints, Network
  Ownership, and `AuthorityMode = Server`.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills Physics — Spatial Queries, Constraints & Server Authority

Stop relying on unreliable `.Touched` events, deprecated `BodyVelocity`/`BodyGyro`, or unstable `CFrame` loops on unanchored parts. Engineer deterministic, lag-resilient Roblox physics.

---

## 1. Modern Spatial Queries (Oct 2026 API)

Use spatial queries — **NOT `.Touched`** — for hit detection, placement checks, ground checks, and projectiles:
- **`workspace:Raycast(origin, dir, params)`**: Fast point ray (bullets, LOS, shelter checks).
- **`workspace:Spherecast(origin, radius, dir, params)` / `Blockcast(cf, size, dir, params)`**: Thick projectiles, melee sweeps, forgiving ground checks.
- **`workspace:Shapecast(part, dir, params, cframeOverride?, sizeOverride?)`**: Casts any part shape from an arbitrary pose/size without moving the part (ideal for building placement previews & custom weapon arcs!).
  - **`params.Margin`**: Inflates/rounds the cast shape (prevents rays slipping through thin seams).
  - **`params.SizeGradient`**: Grows/shrinks the shape along the cast (`0.5` expands +50% for cone attacks/shotgun funnels; `-1` tapers to a point).
  - **`params.ExcludeInstances` / `params.IncludeInstances`**: Modern filters superseding `FilterType` + `FilterDescendantsInstances` (can be combined; Exclude wins).
  - **`params.RespectCanCollide = true`** and **`params.CollisionGroup = "Name"`**: Always reuse `RaycastParams`/`OverlapParams` outside hot loops!
- **Volume Overlaps**: `workspace:GetPartBoundsInBox` / `GetPartBoundsInRadius` (fast bounding boxes with `OverlapParams.MaxParts`) or `GetPartsInPart` (exact geometry, higher cost). NEVER deprecated `Ray.new` / `FindPartOnRay` / `Region3`!

---

## 2. Impact Physics with `BasePart:BindToCollisionSummaries`

For impact damage, crash SFX, spark VFX, or velocity-scaled destruction, use **`part:BindToCollisionSummaries(callback)`** instead of noisy `Touched`:
- Fires once per physics step with `{ Part0, Part1, Point, Normal, RelativeVelocity, Area, Time }` (pre-solver velocity!).
- Compute head-on impact speed cleanly: `local impactSpeed = math.abs(summary.RelativeVelocity:Dot(summary.Normal))`.
- Fires where the assembly is simulated (its network owner) — validate gameplay consequences server-side!

---

## 3. WorldRoot Collision Groups & Mover Constraints

- **Collision Groups live on `workspace` (WorldRoot)** (`PhysicsService:RegisterCollisionGroup` & `SetPartCollisionGroup` are superseded!):
  ```lua
  workspace:RegisterCollisionGroup("Players")
  workspace:RegisterCollisionGroup("Projectiles")
  workspace:CollisionGroupSetCollidable("Players", "Players", false)
  part.CollisionGroup = "Projectiles" -- string property!
  ```
- **Mover Constraints (NEVER Deprecated `BodyVelocity`/`BodyGyro`/`BodyPosition`!)**:
  - Velocity control → `LinearVelocity` (`VelocityConstraintMode = Vector / Plane / Line`)
  - Position tracking → `AlignPosition` (`Mode = OneAttachment`, `Responsiveness`, realistic `MaxForce`)
  - Rotation tracking → `AlignOrientation` (`AlignType`, realistic `MaxTorque`)
  - Constant push/gravity offset → `VectorForce` (`RelativeTo = World`)
  - Spin / Torque → `AngularVelocity` / `Torque` | Homing pull → `LineForce`
- **Velocity & Impulses**: Read/write **`AssemblyLinearVelocity` / `AssemblyAngularVelocity`** and **`ApplyImpulse` / `ApplyAngularImpulse`** (NEVER deprecated `BasePart.Velocity` / `RotVelocity`!).
- **Mechanical Constraints**: `HingeConstraint` (doors, wheels), `PrismaticConstraint` (elevators, pistons), `SpringConstraint` (vehicle suspension), `CylindricalConstraint` (steerable wheels), `RopeConstraint`, `RodConstraint`, `BallSocketConstraint`, `WeldConstraint`.

---

## 4. Network Ownership, Stability & July 2026 Server Authority

Detailed constraint vehicle/projectile recipes & Server Authority patterns in [references/constraints-and-server-authority.md](./references/constraints-and-server-authority.md):
- **Ownership**: Call `rootPart:SetNetworkOwner(nil)` server-side on NPCs, server projectiles, and traps after parenting to `Workspace` (prevents client fling exploits!). Assign `SetNetworkOwner(driver)` ONLY to the active vehicle driver; NEVER flip ownership every frame.
- **Anti-Jitter & Anti-Fling Rules**:
  - Never set `MaxForce = math.huge` on light parts; avoid mass ratios `> 1:100` between connected parts (`Massless = true` on decorative trim).
  - Never set `.CFrame` every frame on unanchored parts (use constraints, or anchor + `BulkMoveTo`).
  - Set `Workspace.PhysicsSteppingMethod = Enum.PhysicsSteppingMethod.Adaptive` for general games; `Fixed` for precision vehicles/mechanisms.
- **Server Authority (`Workspace.AuthorityMode = Server`, fully released July 2026)**:
  - Opt-in for competitive physics/fighting/sports/shooters where zero movement cheating is mandatory: server simulates authoritatively while clients predict ahead and roll back on misprediction.
  - Requires `NextGenerationReplication`, `PlayerScriptsUseInputActionSystem`, `SignalBehavior = Deferred`, `UseFixedSimulation`, `StreamingEnabled`.
  - Author shared gameplay movement inside **`RunService:BindToSimulation(fn)`**, read controls strictly via **Input Actions** (`InputContext` under `Player`), sync custom state via **Attributes** written inside simulation callbacks, and read player camera on server with **`player:GetCameraState()`**!
