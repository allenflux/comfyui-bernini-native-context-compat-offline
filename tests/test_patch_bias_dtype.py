"""Test installer behavior without importing torch, ComfyUI, or the node package."""
import ast
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("bias_patch", Path(__file__).parents[1] / "fixes/patch_bias_dtype.py")
fix = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fix)

FIXTURE = '''# unrelated module content must survive
sentinel = 42

def resolve_cast_module_with_vbar(s, dtype, device, bias_dtype, compute_dtype, want_requant, return_weights=True):
    prefetch = s._prefetch
    bias = s.bias
    update_weight = False
    if bias is not None:
        bias = post_cast(s, "bias", bias, bias_dtype, prefetch["resident"], update_weight)
    return bias

sentinel_after = 99
'''


class InstallerTests(unittest.TestCase):
    def setUp(self):
        expected = FIXTURE.replace(fix.ANCHOR, fix.ANCHOR + fix.INSERTION)
        self.expected = expected
        self.before = patch.object(fix, "BEFORE_AST_SHA256", fix.function_info(FIXTURE)[1])
        self.after = patch.object(fix, "AFTER_AST_SHA256", fix.function_info(expected)[1])
        self.before.start(); self.after.start()
        self.addCleanup(self.before.stop); self.addCleanup(self.after.stop)

    def test_changes_only_target_and_is_repeatable(self):
        changed, state = fix.patch_source(FIXTURE)
        self.assertEqual(state, "patched")
        self.assertEqual(changed, self.expected)
        self.assertEqual(fix.patch_source(changed), (changed, "already_applied"))

    def test_source_drift_fails_without_touching_file(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ops.py"
            original = FIXTURE.replace("return bias", "return None")
            target.write_text(original)
            with self.assertRaisesRegex(RuntimeError, "Unsupported"):
                fix.apply_patch(target)
            self.assertEqual(target.read_text(), original)
            self.assertFalse(target.with_name("ops.py.before_bernini_bf16_bias").exists())

    def test_backup_and_mode_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ops.py"
            target.write_text(FIXTURE); target.chmod(0o640)
            self.assertEqual(fix.apply_patch(target), "patched")
            self.assertEqual(target.read_text(), self.expected)
            self.assertEqual(target.stat().st_mode & 0o777, 0o640)
            self.assertEqual(target.with_name("ops.py.before_bernini_bf16_bias").read_text(), FIXTURE)
            self.assertEqual(fix.apply_patch(target), "already_applied")

    def test_conflicting_backup_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ops.py"
            target.write_text(FIXTURE)
            backup = target.with_name("ops.py.before_bernini_bf16_bias")
            backup.write_text("different original")
            with self.assertRaisesRegex(RuntimeError, "Backup differs"):
                fix.apply_patch(target)
            self.assertEqual(target.read_text(), FIXTURE)
            self.assertEqual(backup.read_text(), "different original")

    def test_check_is_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ops.py"
            target.write_text(FIXTURE)
            self.assertEqual(fix.apply_patch(target, check=True), "patched")
            self.assertEqual(target.read_text(), FIXTURE)
            self.assertEqual(len(list(Path(folder).iterdir())), 1)

    def test_python_version_empty_type_params_is_ignored(self):
        node = ast.parse(FIXTURE).body[1]
        before = fix.canonical_ast(node)
        node._fields = tuple(name for name in node._fields if name != "type_params") + ("type_params",)
        node.type_params = []
        self.assertEqual(fix.canonical_ast(node), before)
        node.type_params = [ast.Name(id="T", ctx=ast.Load())]
        self.assertNotEqual(fix.canonical_ast(node), before)

    def test_missing_function_fails(self):
        with self.assertRaisesRegex(RuntimeError, "exactly one"):
            fix.patch_source("sentinel = 42\n")


if __name__ == "__main__":
    unittest.main()
