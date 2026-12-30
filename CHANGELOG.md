# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/) and the project uses
[Semantic Versioning](https://semver.org/). Versions come from git tags; a pull request
adds its lines under Unreleased and never edits a version.

## Unreleased

### Changed

- `trellis2-mlx` `fast` and `high` keep up to 500,000 faces, the same as `default`.

## 0.62.0 - 2026-12-26

### Added

- `CAVI_BLENDER_SOURCE_MAX_BYTES` sets the source-file and GLB byte ceiling for imports, guides and generation output. The default remains 64 MiB.

## 0.61.0 - 2026-12-21

### Added

- `inspect_mesh_quality` `topology` reports inconsistent winding edges, coincident vertex pairs, sliver triangles and self-intersecting face pairs with up to 32 examples each, and marks budget-limited searches incomplete.
- `inspect_skin_clearance` with `include_worst_support` reports up to 16 `ambiguity_examples` per garment, with the probe, nearest body triangle and causes of each unresolved classification.
- `asset_io` `action="generate"` takes a TRELLIS.2 `bbox` that fits the generated shape and bounds to X, Y and Z sizes.
- `asset_io` `action="generate"` takes `quality="high"`, which runs `trellis2-mlx` at resolution 1024.
- `asset_io` `action="generate"` with `prompt` and a `.exr` path writes a half-float scene-linear panorama whose 8-bit white reaches 16.
- `CAVI_BLENDER_TOOLS=core` publishes 12 tools in about 11,300 catalog tokens; `full`, the default, publishes all 20.
- Local generation and panorama requests send a progress notification every 30 seconds while the model runs.
- `tests/run_native.py` runs every native Blender check; CI runs all 117 instead of 30.
- The local model evaluation adds a `trellis2-mlx` case that runs `quality="high"` with `bbox`.

### Changed

- The MCP instructions point clients to parameter-specific units and action-specific hash guards. The tool reference lists every `mesh_edit` modifier kind, `object_edit` primitive type and other string enum value.
- `scene_info` spatial distance proofs compute triangle distances in numpy batches.
- One local generation or panorama runs per workspace at a time; another request fails until it returns.
- Each bridge operation declares its timeout class, lease and source-preservation flags in one table.
- The tool catalog bypasses schema definitions that only point to another definition.
- Generation and panorama timeouts, steps, seeds, grids, face caps, threads, seam band and EXR white are read from `<PREFIX>_<QUALITY>_<NAME>`, then `<PREFIX>_<NAME>`, over built-in defaults; `trellis2-mlx` `high` defaults to 3000 seconds.

### Fixed

- The `inspect_mesh_quality` `checks` description states that an omitted or empty list runs no checks.
- Cancelling a local generation or panorama request stops the model worker and publishes nothing.
- `assign_material` `action="make_unique"` copies report the socket availability of their source.
- Perspective previews in `render_preview` and `review_sheet` frame the bounding sphere from the camera's effective field of view, so small assets fill the frame.
- Zero-area clip triangles report zero UV intersection area.

## 0.60.0 - 2026-11-21

### Added

- Garment clearance supports exact fractional sample frames, rest-pose checks, region summaries, closest body witnesses and bounded connected violation patches.
- Proportional vertex edits can restrict falloff to selected faces and keep region boundary vertices fixed.
- `geometry_nodes` `create`, `add_node` and `link` build a Geometry Nodes group on a mesh.
- `scene_edit` `compositor` adds and links nodes on the scene compositor.
- `object_edit` adds a bounded rigid-body bake, particle emitter, hair curves and volume-to-mesh resolution.
- `asset_io` imports one workspace OpenVDB volume. `mesh_edit` `sculpt_stroke` uses the Draw brush, refuses background mode, and refuses a stroke that leaves the mesh unchanged.

### Fixed

- Node links retain existing connections when an edit is rejected; successful rewiring preserves native socket limits.
- Garment clearance marks hidden or uncertain union boundaries ambiguous rather than reporting an internal surface as the boundary.
- Spatial distance handles thin triangles, reuses search bounds and does not claim a positive minimum when contact is detected.
- UV overlap keeps the raster ratio separate from analytic pairwise area, which may count stacked regions more than once.
- Convex collision over the vertex limit uses the containing box instead of a hull of a vertex subset.
- Lightmap and mesh-quality overlap report an analytic pair count. A zero cell-center ratio alone does not prove overlap clearance.
- Spatial clearance reports an exact triangle distance when the search finishes, and leaves the minimum unproven when the pair budget runs out.
- Motion, garment, and contact checks set `all_frames_tested` and evaluate every integer frame when the sample count can hold the range.
- World-space retarget rejects a pose the target hierarchy does not round-trip within 0.0001.
- Foot lock measures the declared contact windows and removes the copy when a window misses its tolerance.
- Panorama wrap keeps the source width so longitude is not stretched.
- Symmetry classifies the center plane by world distance under shear.
- Terrain value noise keeps each seed's amplitude. Heightmap borders use a full reflected filter window.

## 0.59.0 - 2026-11-19

### Added

- `cavi-blender-mcp extension install` installs and enables a Blender extension that starts the bridge in your own interactive Blender, with your preferences and add-ons; `extension build` writes the archive for Install from Disk. The extension loads the installed server package, so its bridge build identity matches the server.
- `rig_edit` `metarig` adds a Rigify `basic_human`, `human` or `basic_quadruped` metarig fitted to a `source` mesh; `generate_rig` generates a named rig from it with Blender's bundled Rigify and lists its deform bones.
- `asset_io` export `deform_only` with `animations` writes only deform bones: GLB keeps the deform bones, FBX and USD also their non-deform ancestors. A Rigify `basic_human` rig exports 35 bones to GLB and 56 to FBX or USD instead of 222.

### Changed

- Requires MCP Core 0.1.5; Dependabot updates `uv.lock`.
- The native evaluation's context floor is 28.
- Armatures hold up to 512 bones for editing, posing and animated export; a call still takes up to 128 bone specifications. `bind` counts deform bones toward its 64-bone limit.
- Failures with an unknown outcome name `scene_info` (or `session_control` for ownership) as `next_action`.
- Argument errors use MCP Core's wording: `Not valid for action=<action>: <names>` and `<name> is required for action=<action>`.
- The server refuses a relative `CAVI_BLENDER_WORKSPACE`; `runtime start` expands `~` in `CAVI_BLENDER_BIN` and prefers the macOS app over `PATH`.
- The Blender bridge loads the server's installed MCP Core `workspace` and `files` modules to resolve workspace inputs and read import and texture sources; a source that changes while read is refused. The bridge build identity covers those modules.
- Native checks and CI target Blender 5.3.0 and Node.js 26.
- The server instructions name the start-up order: `scene_info`, `cavi-blender-mcp runtime start` when the bridge is not running, then `session_control` inspect and claim.
- An offline bridge error names `cavi-blender-mcp runtime start`.

### Fixed

- A failed texture-sidecar export removes its new `.fbm` folder through MCP Core, including one left without write permission, and names anything it cannot remove.
- `rig_edit` `constraint` accepts a constraint without `type` as `IK`, as its schema states; the schema no longer carries a discriminator mapping to definitions it does not contain.
- `asset_io` generate workers run through MCP Core's bounded process runner: a timeout stops the worker's whole process group, and a worker that exits is no longer held by a background child keeping its output open.

## 0.58.0 - 2026-11-18

### Added

- `asset_io` generate `quality="fast"` runs the MLX providers with fewer steps (TripoSG also on a 256³ grid).
- Mesh cleanup's `delete_fragments` step removes connected parts under 0.5% of the surface area.
- TRELLIS.2 image-to-3D through mlx-agent as `trellis2-mlx`, reporting whether the mesh has vertex colors.
- `bake` map `vertex_color` projects high-poly color attributes into an sRGB base color PNG.
- `bake` map `vertex_orm` projects the high-poly second color attribute (glTF `COLOR_1`) into a Non-Color occlusion, roughness and metallic PNG.
- `asset_io` generate with `prompt` writes a horizontally wrapping 2048×1024 panorama PNG from the local image model for `world.hdri`.
- `asset_io` generate with `trellis2-mlx` takes `views` (more images of the object) and a `guide` GLB that sets the shape and frame.
- `assign_material` takes `occlusion_texture`, channel-packed `orm_texture` and `height_texture` with `height_scale`; GLB export writes the occlusion map.
- `mesh_edit` `texel_density` and `unwrap` and the `review_sheet` texel heatmap take `texture_resolution` as `[width, height]`.
- `scene_edit` render takes `end_frame` and `frame_step` to render numbered frame sequences.
- `rig_edit` action `edit_bones` adds, moves, reparents and removes bones on an existing armature.
- `asset_io` imports STL, PLY and Alembic and exports static OBJ (with MTL), STL, PLY and Alembic.
- `geometry_nodes` action `add` attaches an existing node group as a new modifier; `scatter` takes `align_to_normal`, `max_slope_degrees` and `density_group`.
- `mesh_edit` modifier kinds `weld`, `displace`, `weighted_normal`, and `shrinkwrap` and `data_transfer` from an `operand` mesh, with scalar updates.
- `create_primitive` kinds `torus`, `icosphere`, `grid`, `bezier_curve` and `text` (with `body`).
- `object_edit` action `visibility` sets `hide_viewport` and `hide_render` on one object.
- `object_edit` action `keyframe` keys location, rotation and scale of any object, camera or light into a new action with per-key interpolation.
- `session_control` actions `status` and `restart` report and restart the Blender bridge, as the `runtime` CLI does.
- `scene_info` `spatial` takes an object form with subject and context lists, `proposed_world_delta`, `min_clearance_m` and `samples_per_side`.

### Fixed

- `snap_to_grid` snaps the world position, rounding halves up on every axis, so parented objects land on the grid.
- UV coverage and overlap count texel centres on a shared triangle edge once instead of dropping them.
- `uv_transform` with a density target rotates in texture pixels, so non-square textures keep texel shape.
- Image terrain interpolates heights linearly and averages pixels finer than the terrain grid instead of terracing and aliasing.
- `scatter` density counts points per square metre in scenes whose unit is not one metre.
- Spatial queries, picking, clearance, contacts, vertex falloff, skin transfer and motion checks measure a unitless scene as one metre per unit, matching FBX export.
- Mesh cleanup's merge step dissolves faces thinner than the merge distance.
- `mesh_edit` `remesh_quad` collapses or separates edges QuadriFlow reads as zero length, so voxel-rebuilt meshes remesh.
- Mesh unwrap gives faces projected again after a fold the texel density of the rest of the surface.
- Mesh unwrap joins UV corners that island scaling leaves a float step apart, so pinched surfaces pack without sliver overlaps.
- `rig_edit` `retarget` without calibration keys child bones against their parent's pose at the same frame and keeps rotation keys in one quaternion hemisphere.
- `mesh_edit` `uv_transform` with a density target reports the selected faces' materials instead of reading stale face data.
- FBX and USD texture sidecars keep 8-bit sRGB image pixels and alpha as stored instead of applying a second color transfer.

## 0.57.0 - 2026-11-09

### Added

- Author shader nodes, links, color ramps, and reusable groups with typed inputs and outputs.
- Edit modifier stacks, mesh regions, source vertices, and selected-face material assignments.
- Pick source and evaluated surfaces from camera pixels and inspect scene placement.
- Unwrap selected faces with authored seams, edit UV islands, and match texture density.
- Inspect UDIM coverage, select named UV layers, and bake authored shader channels.
- Open saved projects, control preview color settings, and triangulate FBX exporter copies.

### Changed

- Requires Python 3.15 or newer and MCP Core 0.1.3 or newer.
- Register supervised Blender and generation processes before execution.
- Preserve shared geometry and material bindings when branching materials or extracting faces.

### Fixed

- Pack UV islands with pixel-based margins and detect folded source UVs.
- Remove plain backgrounds of any color before local mesh generation.

## 0.56.0 - 2026-11-04

- Bind explicitly declared UDIM tiles using packed native image snapshots.
- Inspect per-tile dimensions and packed file hashes, with a source-manifest fingerprint.
- Retain mixed tile sizes, native precision and logical tile paths through material-library handoff.
- Reuse unchanged sets and refresh changed tiles without altering other image users.
- The server type, failure contract and schema compaction come from `cavi-mcp-core`; unknown tool names return a `TOOL_NOT_FOUND` failure.
- TripoSG image-to-3D providers on Apple Silicon, CUDA or CPU, and through mlx-agent as `triposg-mlx`, selected with `CAVI_GENERATION_PROVIDER`.

## 0.55.0 - 2026-11-04

- Replace authored shader image bindings with exact packed native image snapshots.
- Set explicit image color space and alpha interpretation without changing shared source images.
- Inspect and edit native output defaults, including Value and RGB controls.
- Share image snapshot loading with world environments and compact fixed-vector schemas.

## 0.54.0 - 2026-11-04

- Inspect authored material nodes and native socket defaults inside nested shader groups.
- Edit native defaults without rebuilding nodes or disconnecting linked inputs.
- Report shared material owners and retain detached managed configuration as provenance.

## 0.53.0 - 2026-11-04

- Assign materials to internal kit meshes through explicit scene-instance scope.
- Add per-object material overrides without copying shared mesh geometry.
- Preserve binding modes on updates and restore slot bindings on assignment failure.
- Inspect material slots and link modes in collection definition pages.

## 0.52.0 - 2026-11-04

- Make an edited collection instance independent without resetting its current controls.
- Retain native dependencies and placement transforms while copying the definition.
- Share native append handling between library imports and instance variants.

## 0.51.0 - 2026-11-04

- Inspect nested collection definitions through their scene instances with pagination.
- Edit procedural inputs on internal kit objects through explicit instance scope.
- Retain shared definitions while keeping independently appended kits separate.

## 0.50.0 - 2026-11-04

- Append collections as native instances for editable modular kit placement.
- Export nested evaluated mesh assemblies to FBX and GLB without flattening sources.
- Preserve generated materials, shared geometry and sheared placements in static exports.
- Allow mirrored object transforms while rejecting zero scale before mutation.

## 0.49.0 - 2026-11-04

- Inspect native Blender libraries by data type with exact source hashes.
- Append independent editable assets with procedural, rig and image dependencies.
- Map native name collisions to source IDs and remove new IDs when append fails.

## 0.48.0 - 2026-11-04

- Inspect Geometry Nodes socket identifiers, types, ranges and attribute modes.
- Edit modifier-local procedural inputs without changing shared node groups.
- Snapshot evaluated meshes with material usage and preserve editable sources.
- Break an edit lease whose owner has not used it for 300 seconds; inspection reports idle time.
- Refuse a non-ASCII `lease_id` as an invalid lease instead of raising `TypeError`.

## 0.47.0 - 2026-11-04

- Compose shape-key actions with independent NLA timing, repeats, fades and blends.
- Inspect facial action slots and ordered tracks on each skinned mesh.
- Reject incompatible or ambiguous facial slots before changing action bindings.

## 0.46.0 - 2026-11-04

- Edit NLA strip trims, timing, repetition, fades and blend settings without changing action keys.
- Inspect ordered NLA tracks and their native strip settings before composing layered performances.
- Reject same-track overlaps and restore strip settings when native values are clamped.

## 0.45.0 - 2026-11-04

- Rebase and retime independent rig bakes, including object and shape-key motion.
- Compare surfaces and contact markers on explicitly mapped source/candidate times.
- Reject output samples that collapse at native keyframe precision before creating copies.
- Record baked FBX sampling envelopes and preserve imported joint translation channels.

## 0.44.0 - 2026-11-04

- Inspect delivered contact markers across reconstructed bone axes and shifted clips.
- Preserve world-space height and drift errors, and reject unstable axis mappings.

## 0.43.0 - 2026-11-04

- Create independent rig and skin copies with editable foot-contact IK anchors.
- Blend contact and foot rotation constraints over declared stance windows.
- Preserve authored rigs and actions, and remove generated data when correction setup fails.

## 0.42.0 - 2026-11-04

- Add rest-relative retarget calibration with explicit root travel scaling.
- Measure declared bone contact windows for drift and ground-height error.
- Allow explicit linear skinning on independent bake copies while preserving authored modifiers.
- Preserve clip inspection poses, NLA state and subframes.

## 0.41.0 - 2026-11-04

- Preserve verified preflight rejection outcomes for transfer, bake and retarget operations.
- Keep post-edit, transport and unmarked native failures unknown and non-retryable.

## 0.40.0 - 2026-11-04

- Inspect sampled garment clearance against closed evaluated body components.
- Report signed gaps, failing probes, topology and bounded query completeness.
- Share evaluated mesh sampling between motion and clearance inspections.

## 0.39.0 - 2026-11-04

- Transfer selected relative morphs alongside skin weights using the same surface projection.
- Preserve mask and relative-key deltas across transforms and follow donor weight/mute channels.

## 0.38.0 - 2026-11-03

- Transfer rest-surface skin weights onto independent clothing or retopology copies.
- Reject distance and discarded-influence budget failures before editing.

## 0.37.0 - 2026-11-03

- Compare evaluated skinned motion and bone heads in metres without changing the timeline.
- Bake fractional frames and driven shape weights onto independent export copies.
- Preserve subframe GLB keys and export a sampled active FBX take with import identity metadata.
- Accept bounded FBX shape-key imports.

## 0.36.0 - 2026-11-03

### Added

- Material-filtered UV inspection with source face counts and used slot bindings.

## 0.35.0 - 2026-11-03

### Added

- Saved source hashes captured at Blender load/save boundaries, with current dirty state.

## 0.34.0 - 2026-11-03

### Added

- Loaded bridge protocol and source fingerprints with runtime compatibility checks.
- Pinned shared response-schema helpers and a source synchronization check.

### Fixed

- Propagate Python bridge startup failures through Blender's exit status.

## 0.33.0 - 2026-11-03

### Added

- Typed IK, pole and rotation-limit authoring, exact vertex weights and independent evaluated FK animation bakes.
- Persistent cameras, lights, packed HDRI worlds and production Cycles/Eevee rendering with 16-bit defaults.

### Fixed

- Export baked rig and mesh transforms as one glTF animation, excluding unrelated actions.
- Preserve high precision texture sidecars and apply color encoding once; reject implicit HDR clipping.
- Snapshot exact HDRI bytes independently of stale cached image buffers.


### Added

- Read-only UV layout preflight with analytic overlap, chart and tile-border padding measurements.
- Explicit incomplete results when the bounded UV comparison budget is exhausted.

### Fixed

- Isolate copied bake materials and route every face to the private output image, preserving original texture buffers and material overrides.

- Preserve floating-point bake samples through 16-bit PNG output by default, with explicit precision metadata.
- Encode raw data maps and sRGB lightmaps independently of scene view settings.
- Use canonical normal channels and restore the scene's original swizzles after baking.
- Refuse incompatible bake bridges before writing output.

- Accept mesh separation results and named-object collection lists in MCP responses.
- Preserve supplied transparency in reconstruction references, including white foreground details.
- Convert reconstructed vertex colors from sRGB to linear RGB for glTF export, preserving alpha.

## 0.32.0 — 2026-11-02

### Added

- Declared response fields for rig inspection, native edits, materials, bakes, levels and scatter.
- Action-specific response validation that preserves existing wire shapes and extra details.
- Report output conversion failures as uncertain outcomes without suggesting a retry.

## 0.31.0 — 2026-11-02

### Added

- Declared response fields for scene inspection, mesh quality, edit ownership and asset transfer.
- Structured error codes, outcome and recovery hints alongside readable MCP errors.

### Changed

- Omit redundant schema titles from discovery while retaining validation constraints.

## 0.30.0 — 2026-10-31

### Changed

- Requires the MCP Python SDK 2.3 or later, so it installs alongside
  `cavi-substance-mcp`. Invalid arguments, refused paths and bridge failures
  are still reported to the client; other exceptions are reported without
  their details. `serverInfo.version` reports the package version.

## 0.29.0 — 2026-10-31

### Added

- `level_edit` for heightmap or procedural terrain, bulk object placement and
  surface snapping with bounded terrain and assembly budgets.
- FBX and USD texture sidecars through `asset_io` `textures=true`, with copied
  images, relative texture paths and a receipt.
- USD export of armature and shape-key animation through `asset_io`
  `animations=true`.
- Action and NLA clip management: `inspect_rig` lists actions, `rig_edit` sets,
  renames and deletes actions, and NLA push and remove build clip libraries for
  multi-action export.
- Shape-key authoring: add, set and remove shape keys from sparse offsets or a
  source mesh, and key them atomically from frame and value lists.
- GLB morph targets: bounded shape-key import, shape-key export on static and
  animated GLBs, shape-key animation import and export, and morph-only animated
  GLBs; object inspection reports shape keys and the active shape-key action.
- Curvature baking from Cycles pointiness and diffuse lightmap baking that keeps
  the scene's lights.
- Versioned documentation source, build, verification and release artifact
  tooling for cavi-ai.xyz.
- Release workflow that publishes the docs artifact and dispatches it to
  `cavi-ai/cavi-home`.
- PyPI publishing for `cavi-blender-mcp` on release tags; install it with
  `uv tool install cavi-blender-mcp` and start Blender with
  `cavi-blender-mcp runtime start`.
- License, security policy, contribution guide, code of conduct, issue forms,
  pull request template, Dependabot configuration and `CHANGELOG.md`.
- Unit tests for docs builds, navigation coverage, README links and artifact
  determinism.

### Changed

- README is restructured for first-time readers and links to the versioned
  documentation instead of duplicating it.
- Shared operation, lease and timeout policy moved to
  `src/cavi_blender_mcp/operations.py`.
- Bridge import rollback is one shared path for GLB, FBX, OBJ and USD imports.
- Package metadata now declares the license, project URLs and classifiers.
- `assign_material` binds materials to mesh data, so FBX exports include them.

### Fixed

- Texture sidecar exports write copies of the scene's images, so generated
  images and unsaved paint keep their pixels after an export.
- Noise terrain caps each octave's lattice at the mesh resolution, which keeps
  the densest request near the mesh's own memory; high-frequency octaves above
  the resolution produce different heights than before.
- A placement that fails part-way removes every copy it made and the collection
  it created or linked.
- `requirements-neural.txt` installs again: `opencv-python-headless`, `mpmath`
  and `rembg` are pinned to releases compatible with `numpy` 1.26.4 and
  `sympy`, and CI resolves the file on every change.
- Bridge client rejects malformed responses and HTTP protocol failures with a
  stable diagnostic instead of leaking parser exceptions.
- GLB preflight bounds nested JSON and validates embedded image buffer views.
- Empty connection and workspace environment variables fall back to defaults.
- The package requires `mcp` below 2.0, so an install from PyPI no longer
  resolves an `mcp` release without the server API it uses.

## 0.20.0 — 2026-10-31

### Added

- Animation retargeting through `rig_edit` action `retarget`, with matching-name
  or explicit bone mappings, whole-frame or sampled baking, and mapped and
  unmapped bone reports.

## 0.19.0 — 2026-10-31

### Added

- Animation QA in `inspect_rig`: `root_motion`, `loop` and `deformation` checks
  over a named or active action, with bounded sampling and scene restoration.

## 0.18.0 — 2026-10-31

Initial public tool surface. Earlier `0.1.0` through `0.17.0` builds were
pre-public development snapshots; their changes are included here.

### Added

- 13 typed MCP tools for scene inspection, mesh quality and rig inspection,
  object and mesh editing, PBR materials, baking, asset import and export,
  previews, review sheets, scatter and session ownership.
- Bounded GLB, FBX, OBJ and USD import with preflight validation, workspace
  confinement and rollback on failure.
- Static, skinned and animated FBX/GLB export with Unity, Unreal and Godot axis
  presets, LOD groups, collision naming and bake-pair naming.
- Normal and ambient-occlusion baking, Smart UV Project helpers, lightmap
  overlap measurement and texel-density correction.
- Armature creation, automatic skin binding, weight repair, pose authoring and
  action creation.
- Optional offline image-to-3D generation through local TripoSR weights.
- Runtime CLI for starting, inspecting and restarting a dedicated Blender
  bridge session, including headless mode.
- MCP evaluation corpus and protocol checks pinned to `@cavi-ai/mcp-eval` 0.8.0.

### Security

- Loopback-only bridge with a private bearer token and connection file.
- Workspace-confined paths with symlink resolution and no overwrite.
- Lease-bound mutations with project identity checks and no automatic retries.

## Pre-public development builds

| Version | Change |
| --- | --- |
| 0.17.0 | OBJ import |
| 0.16.0 | Normal and AO baking |
| 0.15.0 | Animated FBX import |
| 0.14.0 | FBX import |
| 0.13.0 | Animated GLB import |
| 0.12.0 | Rigged GLB import |
| 0.11.0 | Pose authoring and animated export |
| 0.10.0 | Armature creation and skin binding |
| 0.9.0 | PBR materials and material QA |
| 0.8.0 | Composition and assembly tooling |
| 0.7.1 | Golden-asset fixes for hulls, lightmaps, LODs and review sheets |
| 0.7.0 | Character rig and skin-weight inspection |
| 0.6.0 | AAA geometry tooling |
| 0.5.0 | Consolidated tools and hardened bridge |
| 0.4.0 | Mesh quality inspection and FBX instance preservation |
| 0.3.0 | Textured materials and lit previews |
| 0.2.0 | Blender edit ownership |
| 0.1.0 | Scene and export tools |
