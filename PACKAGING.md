# Packaging & Hardening Summary — `comfyui-bernini-native-context-compat-offline`

| Field | Value |
| --- | --- |
| Package Name | `comfyui-bernini-native-context-compat-offline` |
| Version | `1.0.2` |
| PublisherId | `thirdparty` |
| Python Files Modified | `0` / `3` |
| OOM Preflight Call Sites Guarded | `0` |
| HuggingFace Calls Hardened (`local_files_only=True`) | `0` |
| Runtime `pip` Calls Neutralized | `0` |
| `torch.cuda.empty_cache()` Guarded | `0` |
| Public Sanitization | 公开化元数据脱敏 |
| Non-Runtime Bloat / Venv Files Stripped | `1` |
| Syntax Check (`compile` all `.py`) | **PASS** (`0` compiled) |
| Strict Public Safety Scan (text + binary) | **PASS** (0 internal domains/IPs/secrets) |

## 本轮复核（2026-12-12）

- 运行时提示缺少的 ComfyUI 上下文类与兼容版本。
- ZIP 候选版本为 `1.0.2`。包内有目标镜像生成的节点清单。完整工作流、GPU 和 OOM 验收等待实测。
