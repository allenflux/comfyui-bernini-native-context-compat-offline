<h1 align="center"><img width="100%" src="docs-cn/art/header.svg" alt="Bernini Native Context Compat · 设置视频采样窗口的重叠与融合方式"></h1>

<p align="center"><a href="#catalog"><img src="docs-cn/art/catalog.svg" alt="节点索引" width="144"></a>　<a href="#install"><img src="docs-cn/art/setup.svg" alt="安装指南" width="144"></a></p>

为 Bernini 工作流配置原生视频上下文窗口。将模型接入节点，设置每个窗口的帧数、重叠量和融合方式，再把处理后的模型传给采样器。

## 使用示例

![接入视频模型 → 设置窗口帧数 → 调整重叠与融合方式 → 交给视频采样器](docs-cn/art/workflow.svg)

<a name="install"></a>

## 安装与定位

接口参考版本 **1.0.4**　·　**1** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

配置好对应的 Registry 后，执行以下命令。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install comfyui-bernini-native-context-compat-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **Bernini Native Context · 保留原滑窗/FreeNoise**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。实线表示必填输入或输出，虚线表示可选输入。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Bernini Native Context · 保留原滑窗/FreeNoise](#node-1) | `BerniniNativeContextCompat` | 8 / 0 | `MODEL` |

<a name="node-1"></a>

### Bernini Native Context · 保留原滑窗/FreeNoise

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

## 参考资料

[打包说明](PACKAGING.md)　 / 　[许可协议](LICENSE)　 / 　[原版说明](#original)

<a name="original"></a>

## 原版说明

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
