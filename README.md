# Bernini Native Context Compat

简体中文 · [English](README.en.md)

## 简介

为 Bernini 工作流配置原生视频上下文窗口。

**主要功能**

- 分别设置上下文帧数、重叠量与步幅
- 支持均匀窗口调度与线性融合
- 可切换 FreeNoise 并输出详细日志

<a name="catalog"></a>

[查看参数与接线图](#ports)

## 示例

<details>
<summary>设置视频采样窗口与重叠量</summary>

相关节点　[Bernini Native Context · 保留原滑窗/FreeNoise](#node-1)

![设置视频采样窗口与重叠量](docs-cn/art/workflow.svg)

![Bernini Native Context · 保留原滑窗/FreeNoise 接线图](docs-cn/art/node-001.svg)

</details>

## ComfyUI 工作流

在画布上添加 [Bernini Native Context · 保留原滑窗/FreeNoise](#node-1)。

将视频模型接入节点，指定每个上下文窗口的帧数和相邻窗口的重叠量。调整融合方式后，可重点检查窗口交界处的运动是否连续。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-bernini-native-context-compat-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `Bernini Native Context · 保留原滑窗/FreeNoise`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

<a name="ports"></a>

## 参数与接线图

<a name="node-1"></a>

<details>
<summary>Bernini Native Context · 保留原滑窗/FreeNoise</summary>

工作流标识 `BerniniNativeContextCompat`　·　菜单 `model/patch/bernini`

![Bernini Native Context · 保留原滑窗/FreeNoise · 接线图](docs-cn/art/node-001.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `context_frames` | `INT` | 整数 |
| 必填 | `context_overlap` | `INT` | 整数 |
| 必填 | `context_schedule` | `COMBO` | 下拉选项 |
| 必填 | `context_stride` | `INT` | 整数 |
| 必填 | `freenoise` | `BOOLEAN` | 布尔值 |
| 必填 | `fuse_method` | `COMBO` | 下拉选项 |
| 必填 | `model` | `MODEL` | 扩散模型 |
| 必填 | `verbose` | `BOOLEAN` | 布尔值 |
| 输出 1 | `MODEL` | `MODEL` | 扩散模型 |

</details>

---

[打包说明](PACKAGING.md) · [许可协议](LICENSE)

<a name="original"></a>

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-bernini-native-context-compat-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`comfyui-bernini-native-context-compat`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`0` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
