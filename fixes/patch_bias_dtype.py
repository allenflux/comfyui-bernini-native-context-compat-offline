#!/usr/bin/env python3
"""Guarded, repeatable fix for ComfyUI dynamic-VRAM FP8 LoRA bias casting.

Uses only the Python standard library; does not load models or modify packages.
The accepted function implementation is the one verified on ComfyUI 0.37.4.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

FUNCTION = "resolve_cast_module_with_vbar"
BEFORE_AST_SHA256 = "725b0a1ed78eb1d16a75b3b958649a13509e9178f3a698f31ed76705c9d3472a"
AFTER_AST_SHA256 = "66553656feb9ce35265771d8a7e4bb3388af9796fa37cbdbfd76e60cb71dee2d"
ANCHOR = '        bias = post_cast(s, "bias", bias, bias_dtype, prefetch["resident"], update_weight)\n'
INSERTION = (
    '        # LoRA requantization may restore storage dtype; the returned bias must match compute dtype.\n'
    '        if return_weights and bias.dtype != bias_dtype:\n'
    '            bias = bias.to(dtype=bias_dtype)\n'
)


def canonical_ast(value):
    """Ignore only Python 3.12's added empty generic-parameter field."""
    if isinstance(value, ast.AST):
        return [type(value).__name__, [
            [name, canonical_ast(item)] for name, item in ast.iter_fields(value)
            if not (name == "type_params" and item == [])
        ]]
    if isinstance(value, list):
        return [canonical_ast(item) for item in value]
    return value


def function_info(source):
    matches = [node for node in ast.parse(source).body
               if isinstance(node, ast.FunctionDef) and node.name == FUNCTION]
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one top-level {FUNCTION}; found {len(matches)}")
    node = matches[0]
    digest = hashlib.sha256(json.dumps(canonical_ast(node), separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()
    return node, digest


def patch_source(source):
    node, digest = function_info(source)
    if digest == AFTER_AST_SHA256:
        return source, "already_applied"
    if digest != BEFORE_AST_SHA256:
        raise RuntimeError(
            f"Unsupported {FUNCTION} implementation ({digest}). "
            "No changes made; review this ComfyUI version before updating the patch."
        )
    lines = source.splitlines(keepends=True)
    body = "".join(lines[node.lineno - 1:node.end_lineno])
    if body.count(ANCHOR) != 1:
        raise RuntimeError("Expected bias-return anchor not found exactly once; no changes made")
    body = body.replace(ANCHOR, ANCHOR + INSERTION, 1)
    result = "".join(lines[:node.lineno - 1]) + body + "".join(lines[node.end_lineno:])
    compile(result, "comfy/ops.py", "exec")
    if function_info(result)[1] != AFTER_AST_SHA256:
        raise RuntimeError("Patched function does not match the validated implementation")
    return result, "patched"


def apply_patch(target, check=False):
    target = Path(target)
    original = target.read_bytes()
    updated, state = patch_source(original.decode("utf-8"))
    if state == "already_applied" or check:
        return state
    backup = target.with_name(target.name + ".before_bernini_bf16_bias")
    try:
        with backup.open("xb") as stream:
            stream.write(original)
    except FileExistsError:
        if backup.read_bytes() != original:
            raise RuntimeError(f"Backup differs from current original: {backup}; no changes made")
    mode = stat.S_IMODE(target.stat().st_mode)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=target.parent,
                                         prefix=".bernini_bias_", delete=False) as stream:
            temp_path = Path(stream.name)
            stream.write(updated.encode("utf-8"))
            stream.flush()
            os.fsync(stream.fileno())
        temp_path.chmod(mode)
        os.replace(temp_path, target)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comfy-root", type=Path, default=Path("/app/ComfyUI"))
    parser.add_argument("--check", action="store_true", help="Verify the patch is already present without writing")
    args = parser.parse_args()
    target = args.comfy_root / "comfy" / "ops.py"
    try:
        state = apply_patch(target, check=args.check)
    except (OSError, ValueError, SyntaxError, RuntimeError) as error:
        parser.exit(1, f"Bernini BF16 bias fix FAILED: {error}\n")
    if args.check and state != "already_applied":
        parser.exit(1, f"Bernini BF16 bias fix: patch required in {target}\n")
    print(f"Bernini BF16 bias fix: {state}: {target}")
    print(f"ops.py SHA256: {hashlib.sha256(target.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
