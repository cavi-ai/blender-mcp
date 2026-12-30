# Generate a mesh locally

`asset_io` with `action="generate"` runs optional image-to-3D inference and
writes a new workspace `.glb`. It does not change the open scene and does not
need a lease.

The MCP process does not import PyTorch, download weights or send images to a
remote service. The worker runs in a separate Python 3.12 environment with local
weights.

Four providers are available. `CAVI_GENERATION_PROVIDER` selects one and
defaults to `triposr`.

| Provider | Output | Device | Timeout |
| --- | --- | --- | --- |
| `triposr` | Vertex-colored surface, resolution 64–192 | CPU, four threads | 180 seconds |
| `triposg` | Uncolored surface, at most 500,000 triangles | Apple Silicon (MPS), CUDA or CPU | 600 seconds |
| `triposg-mlx` | Uncolored surface, at most 500,000 triangles | Apple Silicon (MLX) through mlx-agent | 600 seconds |
| `trellis2-mlx` | Vertex-colored surface, at most 500,000 faces | Apple Silicon (MLX) through mlx-agent | 600 seconds, `high` 3000 |

The steps, seeds, grids, face caps, threads and timeouts on this page are defaults; each one is set
per provider and quality tier in [Generation settings](../reference/configuration.md#generation-settings).

## Prepare TripoSR

```bash
uv venv --python 3.12 /path/to/neural-env
uv pip install --python /path/to/neural-env/bin/python -r requirements-neural.txt
```

Check out upstream TripoSR at commit
`107cefdc244c39106fa830359024f6a2f1c78871`.

Download these files into one weights directory:

- `config.yaml` and `model.ckpt` from the public `stabilityai/TripoSR` model at
  revision `5b521936b01fbe1890f6f9baed0254ab6351c04a`
- `facebook/dino-vitb16/config.json`, saved as `dino-config.json`

Configure absolute local paths in the MCP server environment:

```text
CAVI_TRIPOSR_PYTHON=/path/to/neural-env/bin/python
CAVI_TRIPOSR_SOURCE=/path/to/TripoSR
CAVI_TRIPOSR_WEIGHTS=/path/to/weights
```

## Prepare TripoSG

```bash
uv venv --python 3.12 /path/to/triposg-env
uv pip install --python /path/to/triposg-env/bin/python -r requirements-triposg.txt
```

Check out upstream TripoSG at commit
`fc5c40990181e2a756c4e0b1c2f4d6b5202faf8c`.

Download the public `VAST-AI/TripoSG` model at revision
`2c1c516d22d58db486a058d98d31bb6177344e06` into one weights directory. It holds
`model_index.json` and the `transformer`, `vae`, `scheduler`,
`image_encoder_dinov2` and `feature_extractor_dinov2` folders. The background
removal model is not used.

Configure absolute local paths in the MCP server environment:

```text
CAVI_GENERATION_PROVIDER=triposg
CAVI_TRIPOSG_PYTHON=/path/to/triposg-env/bin/python
CAVI_TRIPOSG_SOURCE=/path/to/TripoSG
CAVI_TRIPOSG_WEIGHTS=/path/to/TripoSG-weights
```

## Prepare TripoSG on MLX

`triposg-mlx` runs the same model without PyTorch through
`mlx-agent convert mesh` on Apple Silicon.

Install the `mlx-3d` backend with `mlx-agent backend install mlx-3d`, then
convert the public `VAST-AI/TripoSG` model to a 32-bit MLX model with
`mlx-agent convert start --q-bits 32`. The backend is found under
`$XDG_DATA_HOME/mlx-workbench/backends`, which defaults to `~/.local/share`.

Configure absolute local paths in the MCP server environment.
`CAVI_TRIPOSG_MLX_PYTHON` is a Python 3.11 or newer environment with Pillow. It
frames the image and runs the launcher.

```text
CAVI_GENERATION_PROVIDER=triposg-mlx
CAVI_TRIPOSG_MLX_PYTHON=/path/to/python
CAVI_TRIPOSG_MLX_AGENT=/path/to/mlx-agent/scripts/mlx-agent
CAVI_TRIPOSG_MLX_MODEL=/path/to/converted-triposg
```

## Prepare TRELLIS.2 on MLX

`trellis2-mlx` runs `microsoft/TRELLIS.2-4B` through `mlx-agent convert mesh`
with the same `mlx-3d` backend. Convert it with `--model-type trellis2`; a model
converted with its texture stage writes a base color into the GLB's `COLOR_0`
vertex attribute in linear RGB. `--q-bits 8` and `--q-bits 32` both work.

```text
CAVI_GENERATION_PROVIDER=trellis2-mlx
CAVI_TRELLIS2_MLX_PYTHON=/path/to/python
CAVI_TRELLIS2_MLX_AGENT=/path/to/mlx-agent/scripts/mlx-agent
CAVI_TRELLIS2_MLX_MODEL=/path/to/converted-trellis2
```

`CAVI_TRELLIS2_MLX_PYTHON` has the same requirements as
`CAVI_TRIPOSG_MLX_PYTHON`.

## Run

Put an image of one isolated object on a plain background or transparency inside
the workspace, then call:

```json
{
  "action": "generate",
  "image": "references/prop.png",
  "path": "generated/prop.glb"
}
```

`resolution` applies only to TripoSR, defaults to 128 and is bounded to 64–192.
The other providers refuse it. Input images are at most 16 MiB and 4096
pixels per side. An existing transparent cutout is used as provided. An opaque
image loses the plain background that frames its border, in any colour, while
colours the object encloses stay; an opaque image without a plain background is
refused. The output is published without replacing an existing file, into a
folder that already exists in the workspace, as for every file the server writes.

TripoSG runs 50 sampling steps with a fixed seed, extracts the surface on a
512³ grid and reduces it to at most 500,000 triangles. On an Apple M5 Max a
character takes about two minutes.

`triposg-mlx` frames the image exactly like `triposg`, then runs 50 sampling
steps with seed 42 and a 512³ grid and reduces the surface to at most 500,000
faces. `triposg` uses seed 0, so the two providers return different meshes. A
character takes two to three minutes and peaks near 10 GB of memory. The agent
stops itself 30 seconds before the timeout and reports why.

`trellis2-mlx` frames the same cutout on a transparent 512-pixel square, with
the object's longer side at most 512 pixels, then runs the checkpoint's own
sampler steps and guidance with seed 42 at resolution 512 and reduces the
surface to at most 500,000 faces. With the 8-bit model one run takes about two
minutes and peaks near 18 GB of memory.

`quality="fast"` trades detail for time on the two MLX providers.
`triposg-mlx` then runs 25 steps on a 256³ grid with the adaptive denoiser
cache, and `trellis2-mlx` runs 6 steps at resolution 512. `quality="default"`
is the setting described above. The other providers refuse `fast`.
`quality="high"` runs `trellis2-mlx` at resolution 1024 with the checkpoint's
own sampler steps. `high` needs mlx-agent 0.17.0 or newer, and one run takes
about 32 minutes. The other providers refuse it.

For TRELLIS.2 `fast` and `high`, the server checks the generated GLB against
Blender's import limits before publishing it. Textured meshes at the full
500,000-face budget need the mlx-agent exporter that
[shares vertices across faces](https://github.com/cavi-ai/mlx-agent/pull/300).

While a generation or panorama runs, the server sends a progress notification
every 30 seconds to clients that asked for progress, so a long run does not look
idle. One local model job runs per workspace at a time; another request fails
at once until it returns. Cancelling the request stops the worker, and nothing
is published.

| Provider | `default` | `fast` |
| --- | --- | --- |
| `triposg-mlx` (32-bit) | 150 s | 41 s |
| `trellis2-mlx` (8-bit) | 113 s | 68 s |

Times are for one furniture reference on an Apple M5 Max.

`trellis2-mlx` also takes `views`, up to five more workspace images of the same
object, framed like `image`; each sampler step is conditioned on the next image
in turn, so `quality="fast"` (6 steps) uses at most five. `guide` names a
workspace GLB whose surface sets the coarse shape in place of the sampled one;
the generated mesh is written in the guide's own position and size. Other
providers refuse both. The result adds `views`, `guided`, `view_sha256` and,
with a guide, `guide_sha256`.

`trellis2-mlx` takes `bbox` with mlx-agent 0.17.0 or newer and the `mlx-3d`
backend installed or updated with that release. Check that the configured
launcher lists `--bbox`:

```bash
"$CAVI_TRELLIS2_MLX_PYTHON" "$CAVI_TRELLIS2_MLX_AGENT" convert mesh --help
```

`bbox` gives the X, Y and Z sizes with Z up. The sampled coarse shape is fitted
to those proportions and the mesh bounds to those sizes, centered on the origin.
Each half-width must be in the positive float32 range so the GLB can store both
endpoints. Sides may differ by at most 16 times, and `bbox` cannot be combined
with `guide`. The result adds `bbox`.

To texture an existing mesh, export it with `asset_io` `action="export"` as a
GLB, generate with that file as `guide`, import the result and run `bake` with
`map="vertex_color"` (and `map="vertex_orm"` when the model writes `COLOR_1`)
from the generated mesh as `high` onto the existing one.

The result includes the provider, device, object counts, the input SHA-256 and
the output path. `triposg-mlx` and `trellis2-mlx` return `backend`, `vertices`,
`faces`, `seconds`, `stage_seconds`, `peak_memory_gb` and `quality` instead of
the device and triangle count. `trellis2-mlx` also returns `vertex_colors`, false when the
converted model has no texture stage.

## Continue

Import the generated GLB with `asset_io`:

```json
{
  "action": "import",
  "path": "generated/prop.glb",
  "name": "Prop",
  "lease_id": "<lease_id>"
}
```

Generated surfaces still need inspection, decimation to the asset budget,
retopology, UV work, rigging and game import validation.

## Generate a world panorama

`asset_io` `action="generate"` with `prompt` instead of `image` writes a new
2048×1024 PNG or EXR to `path` from the local image model in `CAVI_IMAGE_MLX_MODEL`.
The prompt is sent with "seamless 360 degree equirectangular panorama, level
horizon" appended, at seed 42 and 30 steps (`quality="fast"`: 12). The last
128 columns are faded into the first and the image is resized back to 2:1, so
its right edge continues into its left. A `.png` path keeps the 8-bit image,
which is low dynamic range. The size, seed, steps, seam band, EXR white and timeout are defaults set in
[Generation settings](../reference/configuration.md#generation-settings).

A `.exr` path writes uncompressed half-float RGB in scene-linear Rec. 709. Each
8-bit value is decoded from sRGB, then expanded with an inverse Reinhard curve
that maps 8-bit white to 16, so bright sky and sun light the scene above 1.0
while dark and middle values stay close to their decoded sRGB values.

```json
{"action": "generate", "path": "worlds/meadow.exr", "prompt": "a sunny meadow with distant mountains"}
```

Light the scene with it through `scene_edit`:

```json
{"action": "world", "world": {"name": "Meadow", "hdri": "worlds/meadow.exr", "strength": 1}, "lease_id": "<lease_id>"}
```

The result reports `steps`, `quality`, `seam_band`, `seconds` and
`prompt_sha256`; an EXR result adds `white`.

## Related

- [Import and export assets](asset-import-export.md)
- [Configuration](../reference/configuration.md)
