"""Offline tests of the build-only heap adaptation, not Webpack execution."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from configure_build_heap import configure, select_heap

# Exact compile command from release-3.6.11 and release-3.7.1.
COMPILE = "cross-env NODE_ENV=production TS_NODE_PROJECT=script/tsconfig.json NODE_OPTIONS='--max_old_space_size=4096' webpack --config app/webpack.production.ts"

class HeapAdapter(unittest.TestCase):
    def fixture(self, folder, manager='npm', command=COMPILE):
        root = Path(folder)
        pkg = {'scripts': {'compile:prod': command, 'postinstall': 'ts-node -P script/tsconfig.json script/post-install.ts',
                          'build:prod': ('npm run' if manager == 'npm' else 'yarn') + ' compile:prod && cross-env NODE_ENV=production ts-node -P script/tsconfig.json script/build.ts'},
               'dependencies': {'fixture': '1.0.0'}}
        package = root / 'package.json'
        package.write_bytes((json.dumps(pkg, indent=2) + '\n').replace('\n','\r\n').encode('utf-8'))
        lock = root / ('package-lock.json' if manager == 'npm' else 'yarn.lock')
        lock.write_bytes(b'fixture locked dependencies')
        manifest = root / 'manifest.json'
        manifest.write_text('[{"file":"app/src/main-process/main.ts"}]', encoding='utf-8')
        return package, lock, manifest

    def test_standard_runner_budgets(self):
        self.assertEqual(select_heap(8192), 6144)
        self.assertEqual(select_heap(8191), 5888)
        self.assertEqual(select_heap(16384), 10240)
        self.assertEqual(select_heap(32768), 10240)
        with self.assertRaisesRegex(RuntimeError, 'insufficient'):
            select_heap(4096)

    def test_npm_exact_command_and_provenance(self):
        with tempfile.TemporaryDirectory() as folder:
            pkg, lock, manifest = self.fixture(folder)
            before = pkg.read_bytes(); locked = lock.read_bytes()
            result = configure(Path(folder), manifest, 16384, 14000)
            self.assertEqual(pkg.read_bytes(), before.replace(b'--max_old_space_size=4096',b'--max_old_space_size=10240'))
            self.assertEqual(lock.read_bytes(), locked)
            self.assertEqual(result['before_file_sha256'], hashlib.sha256(before).hexdigest())
            self.assertEqual(result['after_file_sha256'], hashlib.sha256(pkg.read_bytes()).hexdigest())
            self.assertEqual(json.loads(manifest.read_text())[-1], result)

    def test_yarn_exact_command(self):
        with tempfile.TemporaryDirectory() as folder:
            pkg, lock, manifest = self.fixture(folder, manager='yarn')
            before = pkg.read_bytes()
            configure(Path(folder), manifest, 8192, 6000)
            self.assertEqual(pkg.read_bytes(), before.replace(b'--max_old_space_size=4096',b'--max_old_space_size=6144'))
            self.assertEqual(lock.read_bytes(), b'fixture locked dependencies')

    def test_drift_leaves_source_untouched(self):
        for command in (COMPILE.replace('webpack.production.ts','webpack.new.ts'), COMPILE.replace('4096','16384'), 'webpack'):
            with self.subTest(command=command), tempfile.TemporaryDirectory() as folder:
                pkg, lock, manifest = self.fixture(folder, command=command)
                original = (pkg.read_bytes(), lock.read_bytes(), manifest.read_bytes())
                with self.assertRaises(RuntimeError):
                    configure(Path(folder), manifest, 8192, 6000)
                self.assertEqual(original, (pkg.read_bytes(), lock.read_bytes(), manifest.read_bytes()))

    def test_second_patch_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            pkg, lock, manifest = self.fixture(folder)
            configure(Path(folder), manifest, 16384, 13000)
            with self.assertRaisesRegex(RuntimeError, 'already applied'):
                configure(Path(folder), manifest, 16384, 13000)

    def test_build_order_and_windows_memory_query(self):
        script = (ROOT / 'scripts/build_source.ps1').read_text(encoding='utf-8')
        self.assertIn('Get-CimInstance -ClassName Win32_OperatingSystem', script)
        self.assertIn('TotalVisibleMemorySize / 1024', script)
        self.assertIn('FreePhysicalMemory / 1024', script)
        self.assertIn('configure_build_heap.py', script)
        self.assertTrue(script.index('npm ci --include=dev --foreground-scripts') < script.index('$heapJson = & python') < script.index("$env:NODE_ENV = 'production'") < script.index('& $npm run build:prod'))
        self.assertIn('Add-Member -NotePropertyName webpack_heap', script)

if __name__ == '__main__': unittest.main()
