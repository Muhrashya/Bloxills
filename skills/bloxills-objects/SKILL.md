---
name: bloxills-objects
description: >-
  Roblox 3D object, prop, and interactive asset builder for Luau/Studio
  (`Model`, `WorldPivot`, `WeldConstraint`/`Motor6D`, `ProceduralModel`,
  `GeometryService` CSG/shatter, `EditableMesh`) and imported meshes — shop
  stalls, benches, weapons, pedestals, chests, hitboxes, and `ProximityPrompt`s.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills Objects — 3D Object & Interactive Prop Construction

Build crisp, well-proportioned, lag-free 3D Roblox objects directly in Luau/Studio (via Studio MCP `execute_luau` or runtime generators) OR assemble imported Blender `MeshPart`s cleanly. Never produce floating misaligned blocks, unanchored explosions, or broken hitboxes.

---

## 1. Core Object Construction Rules (Non-Negotiable)

0. **Materials & Textures FIRST (`bloxills-textures`)**: Before assembling parts, register/load your `MaterialVariant` PBR packs or `SurfaceAppearance` maps (via Studio MCP `generate_material`/`generate_texture`/`upload_image` or prebuilt templates) so every object spawns with genuine tactile realism or crisp stylized finish instead of bare `SmoothPlastic`!
1. **Properties First, `.Parent` Last**: Configure `Size`, `CFrame`, `Color`, `Material`, `MaterialVariant`, `Anchored`, and collision flags BEFORE parenting to the `Model`, and parent the finished `Model` to `workspace` LAST (single physics/replication insert, zero flicker!).
2. **Anchor Every Pivot Cleanly**:
   - Set `model.WorldPivot` (or `PrimaryPart`) to the **ground-center bottom face** (`Y = 0` at floor contact!) for standing props (benches, stalls, trees, chests, pedestals) and to the **grip handle** for tools/weapons.
   - Always position/rotate completed models via **`model:PivotTo(targetCFrame)`** — NEVER deprecated `SetPrimaryPartCFrame()`.
3. **Separate Visual Detail from Physics Collision**:
   - Decorative sub-parts (trim, awnings, studs, bolts, leaves, glowing runes, handle wraps, sign posts): **`CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false`** (for tiny trim).
   - Simple invisible **`Hitbox` / `Collider` Part** (`Transparency = 1`, `CanCollide = true`) covers the clean bounding box so characters never snag on decorative geometry!
4. **Static vs Moving Assemblies**:
   - **Static world prop**: `Anchored = true` on every part (zero welds needed, zero physics cost!).
   - **Moving / articulated object** (swung sword, animated lid chest, rotating egg, vehicle, swinging door):
     - Rigid sub-parts → `WeldConstraint` to `PrimaryPart` (`Massless = true` on decorative parts so center of mass stays balanced!).
     - Animated moving joints (chest lid, door hinge, barbell arm, weapon blade) → **`Motor6D`** (for scripted/animated motion) or **`HingeConstraint`/`PrismaticConstraint`** (for physical motion).
5. **Streaming & Behavior Wiring**:
   - Set `model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic` on interactive props so scripts never encounter a half-streamed bench or shop stall.
   - Tag objects with **`CollectionService`** (`"ShopStall"`, `"TrainingBench"`, `"LootChest"`, `"DestructibleCrate"`) and store configuration in **Attributes** (`Price`, `Tier`, `XpPerRep`, `Cooldown`) instead of duplicating Scripts inside every object!

---

## 2. Picking the Right Construction Technique

See [references/object-recipes-and-procedural.md](./references/object-recipes-and-procedural.md) for drop-in `--!strict` Luau builders (Shop Stall, Training Bench, Stylized Sword/Bow, Glowing Egg Pedestal, Chest, `ProceduralModel`, and `GeometryService` carving/shattering).

| Object Need | Best Tool / API | When to Use |
| :--- | :--- | :--- |
| **Stylized / Modular World Props** (stalls, benches, fences, signs, gates, crates, lanterns, voxel trees) | **Multi-Part Luau `Model` Builder** (`Part`, `WedgePart`, `CornerWedgePart`, `Cylinder`, `Ball`) + `MaterialVariant` | Instant iteration in Studio/MCP, crisp voxel/stud aesthetic, zero external asset upload latency |
| **Parametric / Reusable Kits** (adjustable fence length, house size, stairs, pillars) | **`ProceduralModel`** (`Attributes` + `OnGenerate(params, container)`) | Live edit-time & runtime parametric objects with undo/redo support |
| **Cutouts, Arches & Destructible Props** (blast holes, shattered pillars, sliced walls) | **`GeometryService`** (`SubtractAsync`, `UnionAsync`, `FragmentAsync`, `GenerateFragmentSites`, `SweepPartAsync`) | Server-side rate-limited destruction or complex boolean cutouts (ALWAYS `pcall`, pool/clean up fragments!) |
| **Organic / Hero Sculpted Assets** (bosses, ornate weapons, detailed animals/vehicles) | **Blender → `MeshPart`** (`bloxills-sculpting`) + `SurfaceAppearance` (`bloxills-textures`) | Smooth curves & silhouette craft within triangle budgets |
| **Runtime Deformable Objects** (carving, painting, custom UGC builders) | **`EditableMesh` + `AssetService:CreateMeshPartAsync`** | Live vertex/quad manipulation with batch APIs |

---

## 3. Object Craft Proportions & Silhouette Checklist

Even simple multi-part Studio objects look 10× more professional when you apply **3-tier architectural detailing**:
1. **Primary Mass (60%)**: Bold, unmistakable silhouette read from 60 studs away (e.g., wooden counter + striped angled awning on a Bow Shop).
2. **Secondary Form (30%)**: Structural framing—corner posts, beveled trim strips (`0.25–0.5` stud proud of walls), roof overhang (`0.8–1.2` stud lip), recessed window/shelf depth (never flat painted stickers!).
3. **Tertiary Accents & Diegetic Life (10%)**: Glowing neon accent strip, target bullseye prop on the stall wall, floating `BillboardGui` title (`LightInfluence = 0`, `MaxDistance = 60`), `ProximityPrompt` (`HoldDuration = 0`, clean `ObjectText`/`ActionText`), and a soft glowing ground trigger ring!

---

## 4. Anti-Patterns to Reject
- Building objects with default `TopSurface = Studs` unintentionally when `Smooth` or a custom `MaterialVariant` is intended.
- Putting a separate `Script` inside every single coin, chest, tree, or bench (use ONE centralized service + `CollectionService` tag!).
- Leaving `CanCollide = true`, `CanTouch = true`, `CanQuery = true` on 40 tiny bolts/leaves inside one prop.
- Overlapping coplanar parts causing harsh z-fighting flicker (always offset trim by `>= 0.02–0.05` studs!).
- Running `GeometryService:SubtractAsync` / `FragmentAsync` every frame on unthrottled spam inputs (freezes server CPU).
