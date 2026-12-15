# Bernini Native Context Compat

[简体中文](README.md) · English

## About

Configure native context windows for Bernini video sampling, including window size, overlap and blending.

**Features**

- Set context length, overlap and stride independently
- Use uniform window scheduling and linear blending
- Toggle FreeNoise and verbose logging

<a name="catalog"></a>

[View parameters and wiring diagram](#ports)

## Examples

<details>
<summary>Configure video sampling windows and overlap</summary>

Nodes · [Bernini Native Context · 保留原滑窗/FreeNoise](#node-1)

![Configure video sampling windows and overlap (Chinese diagram)](docs-cn/art/workflow.svg)

![Bernini Native Context · 保留原滑窗/FreeNoise wiring diagram](docs-cn/art/node-001.svg)

</details>

## ComfyUI workflow

Start with [Bernini Native Context · 保留原滑窗/FreeNoise](#node-1).

1. Connect the video model.
2. Set frames per window.
3. Adjust overlap and blending.
4. Pass the model to the sampler.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-bernini-native-context-compat-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `Bernini Native Context · 保留原滑窗/FreeNoise`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

<a name="ports"></a>

## Parameters and wiring

<a name="node-1"></a>

<details>
<summary>Bernini Native Context · 保留原滑窗/FreeNoise</summary>

Workflow ID `BerniniNativeContextCompat` · Menu `model/patch/bernini`

![Bernini Native Context · 保留原滑窗/FreeNoise · wiring diagram](docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `context_frames` | `INT` | Integer |
| Required | `context_overlap` | `INT` | Integer |
| Required | `context_schedule` | `COMBO` | Dropdown |
| Required | `context_stride` | `INT` | Integer |
| Required | `freenoise` | `BOOLEAN` | Boolean |
| Required | `fuse_method` | `COMBO` | Dropdown |
| Required | `model` | `MODEL` | Diffusion model |
| Required | `verbose` | `BOOLEAN` | Boolean |
| Output 1 | `MODEL` | `MODEL` | Diffusion model |

</details>

---

[Packaging](PACKAGING.md) · [License](LICENSE) · [Original documentation](README.md#original)
