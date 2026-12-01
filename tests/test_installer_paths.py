import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import prepare_installer_paths as paths


class InstallerPaths(unittest.TestCase):
    def test_reported_path_and_short_temp(self):
        old = r"D:\a\GitHubDesktop-PortableApps-Builder\GitHubDesktop-PortableApps-Builder\work\official-output"
        short = r"D:\a\_temp\paf-abcdefgh"
        norm, raw = paths.projected_paths(old, paths.KNOWN_RESOURCE)
        self.assertEqual(paths.units(norm), 243)
        self.assertEqual(paths.units(raw), 262)
        self.assertLess(max(map(paths.units, paths.projected_paths(short, paths.KNOWN_RESOURCE))), 200)

    def test_unicode_count(self):
        self.assertEqual(paths.units("a\U0001f600"), 3)

    def test_payload_read_and_data_exclusion(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / paths.APP_ID
            payload = root.joinpath(*paths.KNOWN_RESOURCE.split("\\"))
            payload.parent.mkdir(parents=True)
            payload.write_bytes(b"fixture")
            data = root / "Data" / ("a" * 70)
            data.mkdir(parents=True)
            (data / ("b" * 40)).write_text("user fixture")
            before = payload.read_bytes()
            n, _ = paths.inspect_payload(root, r"D:\a\_temp\paf-test")
            self.assertLessEqual(n, paths.MAX_VISIBLE)
            self.assertEqual(payload.read_bytes(), before)

    def test_long_projected_path_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / paths.APP_ID
            root.mkdir()
            (root / "payload").write_bytes(b"fixture")
            with self.assertRaisesRegex(RuntimeError, "NSIS_PATH_TOO_LONG"):
                paths.inspect_payload(root, "D:\\" + "a" * 230)
            self.assertEqual((root / "payload").read_bytes(), b"fixture")

    def test_both_workflows_use_short_path_before_action(self):
        for p in (ROOT / ".github/workflows").glob("*.yml"):
            text = p.read_text()
            self.assertIn("output-dir: ${{ steps.official_stage.outputs.output_dir }}", text)
            self.assertNotIn("output-dir: work/official-output", text)
            self.assertLess(text.index("python scripts/prepare_installer_paths.py"), text.index("uses: vhick/Portable-Package-Builder@"))
            self.assertIn("steps.official_stage.outcome == 'success'", text)
            self.assertIn("engine: official", text)

if __name__ == "__main__":
    unittest.main()
