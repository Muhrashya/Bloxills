---
name: bloxills-sculpting
description: >-
  3D sculpting, modeling, and Blender-to-Roblox asset pipeline skill. Covers
  high-poly sculpting to clean retopology, UV unwrapping, OpenGL normal/AO
  baking, triangle budgets, FBX/glTF scale calibration, `MeshPart`
  `RenderFidelity`/`CollisionFidelity`, skinned rigs, and `EditableMesh`.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Sculpting — 3D Modeling, Blender Pipeline & Mesh Optimization

Never import raw 100k-triangle sculpts straight into Roblox Studio — Roblox caps `MeshPart` imports at **20,000 triangles** per mesh (and mobile frame rates tank far earlier). Master the **Sculpt → Retopo → Bake → Optimize → Import** pipeline.

---

## 1. Triangle & Asset Budgets (Roblox Studio 2026)

| Asset Class | Target Triangle Budget | Max Recommended | `CollisionFidelity` |
| :--- | :---: | :---: | :--- |
| **Small Prop** (cup, coin, crate, tool, bench weight) | `150 – 800` | `1,500` | `Box` or `Hull` (or `CanCollide=false`) |
| **Foliage / Trees / Rocks** (instanced many times) | `200 – 1,200` | `2,500` | `Box` on trunk, `CanCollide=false` on canopy |
| **Weapons / Tools / Pets / Animals** | `600 – 2,500` | `4,500` | `Box` (or `CanCollide=false` for equipped/pets) |
| **Hero Architecture / Vehicles / Bosses** | `3,000 – 10,000` | `18,000` (split modularly if larger) | Invisible simple `Part` colliders (`CanCollide=false` on visual mesh) |
| **Custom Skinned Character** | `4,000 – 10,000` | `15,000` | Standard `HumanoidRootPart` collider |

---

## 2. High-Poly Sculpt → Game-Ready Roblox Pipeline

See [references/blender-to-roblox.md](./references/blender-to-roblox.md) for exact Blender export checkboxes and baking settings.

1. **Texture Palette, Texel Density & Blockout FIRST**: Lock your target material palette (`bloxills-textures`, `64–128 px/stud` architecture vs `256–512 px/stud` hero props) and check silhouette scale against a **5-stud Roblox R6/R15 dummy** imported into Blender (`1 stud = 0.28 meters` or standardize `1 Blender unit = 1 stud` with export scale `0.01` for FBX).
2. **High-Poly Sculpt**: Use Blender Sculpt Mode (`Voxel Remesh` / `Dyntopo`) for organic characters, creatures, stylized rocks, ornate trims, and cloth folds. Push **exaggerated bevels and crisp silhouette reads** — micro-noise vanishes on mobile screens!
3. **Clean Retopology**:
   - Follow quad edge loops around deforming joints (elbows, knees, jaw, tail — minimum 3 edge loops per bend joint).
   - Keep hard-surface edges sharp with support loops or weighted normals (`Auto Smooth` / `Mark Sharp` + `Edge Split` only where needed, or bake smooth shading into the Normal Map!).
4. **UV Unwrapping & Baking**:
   - Pack UVs cleanly into `[0, 1]` space (`Margin = 0.008–0.015` to prevent mipmap bleeding).
   - Bake **Tangent-Space Normal Map (OpenGL +Y Green!)**, **Ambient Occlusion (multiply subtly into Albedo at 25–40%)**, **Curvature/Edge Highlight** (essential for stylized Roblox hand-painted look!), **Roughness**, and **Metalness**.
   - **Stylized Vertex-Color / Palette-Atlas Alternative**: For low-poly/cartoony simulators & pets, skip heavy 1024px textures — pack flat/gradient color swatches into a single tiny `256×256` palette texture (1 draw-call friendly, razor sharp, tiny memory footprint!).
5. **Pre-Export Hygiene (Mandatory Checklist)**:
   - Apply all Transforms (`Ctrl+A → Location/Rotation/Scale` so Scale = `1, 1, 1`!).
   - Recalculate Normals Outside (`Shift+N`) and verify with Face Orientation overlay (zero red inverted faces — Roblox renders single-sided by default unless `DoubleSided = true`, which doubles fragment cost!).
   - Triangulate (`Triangulate Modifier` with `Keep Normals`) before baking & exporting so Studio doesn't re-triangulate quads differently and break normal-map shading!
   - Export as **`.fbx`** (for rigged/animated/multi-mesh hierarchies) or **`.glb` / `.gltf`** (clean PBR embedded support in Studio 3D Importer).

---

## 3. Studio `MeshPart`, CSG & `EditableMesh` Rules

- **`RenderFidelity`**: Use `Enum.RenderFidelity.Automatic` (or `Performance`) for distant environmental props; reserve `Precise` ONLY for hero foreground assets/weapons/UI previews that look distorted at medium LOD.
- **`CollisionFidelity`**: NEVER leave dozens of decorative meshes on `PreciseConvexDecomposition` — it burns memory and stalls physics! Use `Box` / `Hull` or disable `CanCollide` completely and place invisible `Part` primitives for floors/walls.
- **Avoid CSG (`UnionOperation`) Abuse**: CSG creates messy non-manifold triangles, inflated physics data, and uneditable UVs. Use CSG only for quick greybox cutouts; replace production assets with clean Blender `MeshPart`s.
- **Runtime Geometry (`EditableMesh`)**:
  - Use `AssetService:CreateEditableMesh()` / `CreateEditableMeshAsync(content)` for procedural terrain/destruction, custom deformable meshes, weapon slicing, or user-generated sculpting systems.
  - Batch vertex/face edits cleanly, call `mesh:Triangulate()` / fixed-size pools, and cache `Content.fromObject(editableMesh)` via `MeshPart:ApplyMesh()` rather than recreating meshes every frame.
- **Studio Generative Tools (When MCP Connected)**: Use `generate_mesh` / `segment_mesh` / `generate_procedural_model` for rapid prototype props, then inspect triangle count & `CollisionFidelity` before shipping!
