"""Offline non-GUI fixtures. NOT evidence of real Windows runtime portability."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name+'.py'))
    item = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(item)
    return item

class SafeAdapters(unittest.TestCase):
    def test_numeric_semver_and_prerelease_excluded(self):
        r = module('resolve_release')
        self.assertTrue(r.RX.fullmatch('release-3.6.10'))
        self.assertFalse(r.RX.fullmatch('release-3.6.11-beta1'))
        self.assertGreater((3,6,10),(3,6,9))

    def test_source_patcher_refuses_drift(self):
        r = module('patch_source')
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'sample.ts'
            f.write_text('const original = 5\n', encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError,'drift'):
                r.replace_exact(f, 'missing', 'updated')
            self.assertEqual(f.read_text(encoding='utf-8'),'const original = 5\n')

    def test_source_patcher_refuses_duplicate_anchors(self):
        r = module('patch_source')
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'dup.ts'
            f.write_text('target target', encoding='utf-8')
            with self.assertRaises(RuntimeError): r.replace_exact(f,'target','changed')

    def test_zip_validator_rejects_invalid_layout(self):
        s = module('stage')
        with tempfile.TemporaryDirectory() as td:
            z=Path(td)/'bad.zip'
            with zipfile.ZipFile(z,'w') as h: h.writestr('wrong/file.txt', 'fake')
            with self.assertRaisesRegex(RuntimeError,'ZIP missing'):
                s.verify_zip(z)

    def test_workflow_uses_only_pinned_actions_and_no_unsupported_mode(self):
        text=(ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertIn('9bf686ec29a46073ca3c27638e62862eb8cc9079', text)
        self.assertIn('cb64f86ac2d8c67506db5832de07f9ff58cbeaeb', text)
        self.assertIn('engine: official', text)
        self.assertNotIn('engine: custom-nsis', text)
        self.assertIn('steps.installer.outcome', text)

    def test_b1r2_yarn_installs_dev_types_before_production_build(self):
        # Regression for submitted b1r1 Windows CI logs (TS7016 + TS7006).
        # Yarn Classic skips devDependencies with NODE_ENV=production.
        script=(ROOT/'scripts/build_source.ps1').read_text(encoding='utf-8')
        dev_env = script.index("$env:NODE_ENV = 'development'")
        install = script.index('install --frozen-lockfile --non-interactive --production=false')
        verify = script.index("node_modules/@types/glob/index.d.ts")
        production_env = script.index("$env:NODE_ENV = 'production'")
        build = script.index('build:prod', production_env)
        self.assertTrue(dev_env < install < verify < production_env < build)
        self.assertIn("Missing root @types/glob despite full dependency install", script)
        self.assertNotIn('transpileOnly', script)
        self.assertNotIn('skipLibCheck', script)

    def test_latest_fresh_build_revision(self):
        workflow=(ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertIn('default: r13', workflow)
        self.assertIn('scripts/build_source.ps1', workflow)

    def test_b1r3_launcher_compiler_avoids_nested_windows_cmd_quoting(self):
        # Failure reproduced by user's b1r2 log: CMD split the Visual Studio path.
        script=(ROOT/'scripts/compile_launcher.ps1').read_text(encoding='utf-8')
        self.assertIn('Launch-VsDevShell.ps1',script)
        self.assertIn('-Arch amd64 -HostArch amd64 -SkipAutomaticLocation',script)
        self.assertIn("Get-Command 'cl.exe'",script)
        self.assertIn('& $cl.Source',script)
        self.assertIn('"/Fo:$obj"',script)
        self.assertIn('"/Fe:$out"',script)
        self.assertNotIn('cmd.exe /D /C',script)
        self.assertNotIn('compile-launcher.cmd',script)
        self.assertNotIn('Set-Content -LiteralPath $batch',script)
        self.assertNotIn('vcvars64.bat',script)

    def test_b1r3_launcher_compiler_checks_exit_arch_and_revision(self):
        script=(ROOT/'scripts/compile_launcher.ps1').read_text(encoding='utf-8')
        self.assertIn('$exitCode = $LASTEXITCODE',script)
        self.assertIn('if ($exitCode -ne 0)',script)
        self.assertIn('ReadUInt32() -ne 0x00004550',script)
        self.assertIn('ReadUInt16() -ne 0x8664',script)
        self.assertIn('user32.lib shell32.lib advapi32.lib',script)
        workflow=(ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertIn('default: r13',workflow)
        self.assertIn('scripts/compile_launcher.ps1',workflow)

    def test_launcher_has_no_broad_delete(self):
        text=(ROOT/'launcher/GitHubDesktopPortable.cpp').read_text(encoding='utf-8')
        self.assertIn('GetModuleFileNameW', text)
        self.assertIn('CreateProcessW', text)
        self.assertIn('GIT_CONFIG_GLOBAL', text)
        self.assertNotIn('RegDeleteTree', text)
        self.assertNotIn('RemoveDirectoryW', text)
        self.assertNotIn('JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE',text)


    @staticmethod
    def make_upstream_fixture(base, version='3.6.11', *, drift=False):
        """Representative exact 3.6.11 API/source anchors inspected upstream.
        A fixture checks our patcher's behavior; it is NOT a full upstream build.
        """
        source = Path(base) / 'src'
        def write(relative, value):
            path = source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding='utf-8')
        write('app/package.json', json.dumps({
            'name':'desktop', 'productName':'GitHub Desktop',
            'version':version, 'license':'MIT'}))
        write('app/app-info.ts',
              "__OAUTH_CLIENT_ID__: s(process.env.DESKTOP_OAUTH_CLIENT_ID || devClientId),\n"
              "__OAUTH_SECRET__: s(\n        process.env.DESKTOP_OAUTH_CLIENT_SECRET || devClientSecret\n      ),\n"
              "__DEV_SECRETS__: isDevBuild || !process.env.DESKTOP_OAUTH_CLIENT_SECRET,\n")
        write('app/src/main-process/main.ts',
              "import '../lib/logging/main/install'\n"
              "const protocolLauncherArg = '--protocol-launcher'\n"
              "if (__DEV_SECRETS__) {\n  possibleProtocols.add('x-github-desktop-dev-auth')\n"
              "} else {\n  possibleProtocols.add('x-github-desktop-auth')\n" 
              "app.requestSingleInstanceLock()\n"
              "args['protocol-launcher'] === true\n"
              "  possibleProtocols.forEach(protocol => setAsDefaultProtocolClient(protocol))\n")
        write('app/src/main-process/app-window.ts',
              '    this.setupAutoUpdater()\n  public async checkForUpdates(url: string) {\n'
              '  public quitAndInstallUpdate() {\n    autoUpdater.quitAndInstall()\n')
        write('app/src/main-process/notifications.ts',
              '  windowsToastActivatorClsid = findToastActivatorClsid()\n'
              if not drift else '  windowsToastActivatorClsid = changedByUpstream()\n')
        write('script/build.ts', 'const isPublishableBuild = isPublishable()\n')
        return source

    def test_source_adapter_supports_stable_3610_and_3611(self):
        patcher = module('patch_source')
        for version in ('3.6.10', '3.6.11'):
            with self.subTest(version=version), tempfile.TemporaryDirectory() as td:
                source = self.make_upstream_fixture(td, version)
                result = patcher.apply(source, ROOT/'patches')
                self.assertEqual(len(result), 8)
                patched=(source/'app/src/main-process/main.ts').read_text(encoding='utf-8')
                self.assertTrue(patched.startswith("import './portable-bootstrap'"))
                self.assertIn('if (!process.env.GHD_PORTABLE_ROOT)', patched)
                self.assertTrue((source/'app/src/main-process/portable-bootstrap.ts').exists())
                self.assertTrue(all(e['upstream_version'] == version for e in result))

    def test_version_resolver_numeric_order_without_3610_ceiling(self):
        resolver = module('resolve_release')
        original = resolver.get_json
        records = [
            {'tag_name':'release-3.6.9', 'prerelease':False, 'draft':False},
            {'tag_name':'release-3.6.10', 'prerelease':False, 'draft':False},
            {'tag_name':'release-3.6.11-beta1', 'prerelease':True, 'draft':False},
            {'tag_name':'release-3.6.11', 'prerelease':False, 'draft':False},
            {'tag_name':'release-3.6.12-rc1', 'prerelease':True, 'draft':False},
        ]
        resolver.get_json = lambda url: records
        try:
            result = resolver.resolve('latest')
            self.assertEqual(result['tag'], 'release-3.6.11')
        finally:
            resolver.get_json = original

    def test_source_drift_preflight_does_not_partially_patch_files(self):
        patcher = module('patch_source')
        with tempfile.TemporaryDirectory() as td:
            source = self.make_upstream_fixture(td, '3.6.11', drift=True)
            main = source/'app/src/main-process/main.ts'
            before = main.read_bytes()
            with self.assertRaisesRegex(RuntimeError, 'drift'):
                patcher.apply(source, ROOT/'patches')
            self.assertEqual(main.read_bytes(), before)
            self.assertFalse((source/'app/src/main-process/portable-bootstrap.ts').exists())

    def test_future_structurally_compatible_stable_can_patch_but_oauth_drift_stops(self):
        patcher = module('patch_source')
        with tempfile.TemporaryDirectory() as td:
            source = self.make_upstream_fixture(td, '3.7.0')
            result = patcher.apply(source, ROOT/'patches')
            self.assertEqual(len(result), 8)
        with tempfile.TemporaryDirectory() as td:
            source = self.make_upstream_fixture(td, '3.7.0')
            app_info=source/'app/app-info.ts'
            app_info.write_text(app_info.read_text(encoding='utf-8').replace(
                '__DEV_SECRETS__:', '__DEV_SECRETS_NEW__:'),encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'OAuth contract changed'):
                patcher.apply(source,ROOT/'patches')

    def test_3611_dynamic_resolver_patcher_and_untouched_61_launcher(self):
        workflow=(ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertNotIn('--adapter-max',workflow)
        self.assertIn('default: r13',workflow)
        resolver=(ROOT/'scripts/resolve_release.py').read_text(encoding='utf-8')
        self.assertNotIn('adapter_max',resolver)
        patch=(ROOT/'scripts/patch_source.py').read_text(encoding='utf-8')
        self.assertIn('check_source_contract',patch)
        self.assertIn('before mutating ANY source',patch)
        launcher=(ROOT/'launcher/GitHubDesktopPortable.cpp').read_text(encoding='utf-8')
        self.assertIn('x-github-desktop-dev-auth://',launcher)

    def test_package_appid_matches_root(self):
        s=module('stage')
        self.assertEqual(s.APP_ID, 'GitHubDesktopPortable')
        self.assertEqual(s.APP_ID, s.FOLDER)


    def test_b1r4_opt_in_reversible_callback_is_bounded(self):
        launcher = (ROOT/'launcher/GitHubDesktopPortable.cpp').read_text(encoding='utf-8')
        guard = (ROOT/'launcher/AuthProtocolGuard.cpp').read_text(encoding='utf-8')
        self.assertIn('x-github-desktop-auth', launcher)
        self.assertIn('MB_YESNOCANCEL', launcher)
        self.assertIn('AuthRedirectConsent.txt', launcher)
        self.assertIn('AuthProtocolRecovery.bin', launcher)
        self.assertIn('--protocol-launcher', launcher)
        self.assertIn('isCallback(args)', launcher)
        self.assertNotIn('WaitForSingleObject(job, INFINITE)', launcher)
        self.assertIn('WaitForJobProcessesToExit(job)', launcher)
        self.assertIn('RegSetValueExW', guard)
        self.assertIn('RegDeleteValueW', guard)
        self.assertIn('s.ownedCommand', guard)
        self.assertIn('MOVEFILE_WRITE_THROUGH', guard)
        self.assertIn('RegQueryInfoKeyW', guard)
        self.assertNotIn('HKEY_LOCAL_MACHINE', guard)
        self.assertNotIn('RegDeleteTree', guard)
        self.assertNotIn('TerminateProcess(pi.hProcess)', guard)

    def test_b1r4_win_fixture_and_compiler(self):
        compiler = (ROOT/'scripts/compile_launcher.ps1').read_text(encoding='utf-8')
        test_src = (ROOT/'tests/auth_guard_fixture.cpp').read_text(encoding='utf-8')
        self.assertIn('launcher/AuthProtocolGuard.cpp', compiler)
        self.assertIn('tests/auth_guard_fixture.cpp', compiler)
        self.assertIn('AUTOMATED-RUNTIME-TESTED', compiler)
        self.assertIn('x-vhick-auth-guard-fixture-', test_src)
        self.assertNotIn('x-github-desktop-auth', test_src)
        self.assertIn('regRoot(scheme)', test_src)
        self.assertIn('guard.restore(reason)', test_src)
        self.assertIn('guard.recover(reason)', test_src)

    def test_b1r5_job_wait_and_callback_detach(self):
        source = (ROOT/'launcher/GitHubDesktopPortable.cpp').read_text(encoding='utf-8')
        lifecycle = (ROOT/'launcher/ProcessLifecycle.h').read_text(encoding='utf-8')
        self.assertNotIn('WaitForSingleObject(job, INFINITE)', source)
        self.assertIn('QueryInformationJobObject(job, JobObjectBasicAccountingInformation', lifecycle)
        self.assertIn('counts.ActiveProcesses == 0', lifecycle)
        self.assertIn('GetTickCount64()', lifecycle)
        self.assertIn('if (callback) {', source)
        self.assertIn('CALLBACK INVOKED:', source)
        self.assertIn('AUTH HANDLER ACTIVE:', source)
        self.assertIn('if (!callback) {', source)
        self.assertIn('auth->abandonForRecovery()', source)
        callback_start = source.index('if (callback) {\n      if (!CreateProcessW')
        callback_end = source.index('\n\n    if (!CreateProcessW', callback_start)
        callback_code = source[callback_start:callback_end]
        self.assertIn('CloseHandle(pi.hProcess);', callback_code)
        self.assertIn('return 0;', callback_code)
        self.assertNotIn('WaitForSingleObject', callback_code)
        self.assertNotIn('AssignProcessToJobObject', callback_code)
        self.assertNotIn('lock.lock()', callback_code)

    def test_b1r5_windows_fixture_and_compiler(self):
        fixture = (ROOT/'tests/process_lifecycle_fixture.cpp').read_text(encoding='utf-8')
        compiler = (ROOT/'scripts/compile_launcher.ps1').read_text(encoding='utf-8')
        self.assertIn('--fixture-grandchild', fixture)
        self.assertIn('AssignProcessToJobObject(job, p.hProcess)', fixture)
        self.assertIn('counts.ActiveProcesses >= 1', fixture)
        self.assertIn('WaitForJobProcessesToExit(job, 50, 10000)', fixture)
        self.assertIn('tests/process_lifecycle_fixture.cpp', compiler)
        self.assertIn('& $lifecycleFixture', compiler)
        self.assertIn('AUTOMATED-RUNTIME-TESTED (Windows, isolated job fixture)', compiler)

    def test_b1r6_oauth_scheme_matches_upstream_public_dev_client(self):
        # Upstream release-3.6.10 app/app-info.ts:
        # __DEV_SECRETS__=isDevBuild || !process.env.DESKTOP_OAUTH_CLIENT_SECRET
        # => community source build expects x-github-desktop-dev-auth.
        launcher=(ROOT/'launcher/GitHubDesktopPortable.cpp').read_text(encoding='utf-8')
        guard=(ROOT/'launcher/AuthProtocolGuard.cpp').read_text(encoding='utf-8')
        build=(ROOT/'scripts/build_source.ps1').read_text(encoding='utf-8')
        stage=(ROOT/'scripts/stage.py').read_text(encoding='utf-8')
        self.assertIn('x-github-desktop-dev-auth://', launcher)
        self.assertIn('AuthDevProtocolRecovery.bin', launcher)
        self.assertIn('L"x-github-desktop-dev-auth"', launcher)
        self.assertIn('L"x-github-desktop-dev-auth"', guard)
        self.assertIn('DESKTOP_OAUTH_CLIENT_SECRET', build)
        self.assertIn("This builder requires upstream public development OAuth credentials", build)
        self.assertIn("if 'x-github-desktop-dev-auth' not in compiled_text:", stage)
        self.assertIn('Source build OAuth protocol mismatch', stage)
        # Built callback branch must reject production URL arguments.
        callback_branch=launcher[launcher.index('static bool isCallback'):launcher.index('struct MutexLock')]
        self.assertIn('x-github-desktop-dev-auth://', callback_branch)
        self.assertNotIn('L"x-github-desktop-auth://"', callback_branch)

    def test_b1r6_legacy_and_current_auth_journals_are_separate(self):
        src=(ROOT/'launcher/GitHubDesktopPortable.cpp').read_text(encoding='utf-8')
        old=src.index('AuthProtocolGuard legacy(L"x-github-desktop-auth"')
        recovery=src.index('if (!legacy.recover(legacyRecovery))', old)
        newer=src.index('L"x-github-desktop-dev-auth", journal', recovery)
        self.assertLess(old, recovery)
        self.assertLess(recovery, newer)
        self.assertIn('AuthProtocolRecovery.bin',src)
        self.assertIn('AuthDevProtocolRecovery.bin',src)
        self.assertIn('return 19;',src)
        self.assertIn('AUTH HANDLER ACTIVE: x-github-desktop-dev-auth',src)

    def test_b1r6_read_only_auth_diagnostic(self):
        ps=(ROOT/'scripts/diagnose_auth.ps1').read_text(encoding='utf-8')
        self.assertIn('x-github-desktop-dev-auth', ps)
        self.assertIn('Registry::HKEY_CLASSES_ROOT',ps)
        self.assertIn('Current-user command matches this root launcher',ps)
        self.assertIn('Effective HKCR command matches this root launcher',ps)
        self.assertIn('Windows UserChoice exists for scheme',ps)
        self.assertNotIn('Set-ItemProperty',ps)
        self.assertNotIn('New-ItemProperty',ps)
        self.assertNotIn('Remove-ItemProperty',ps)
        self.assertNotIn('RegSetValueExW',ps)
        stage=(ROOT/'scripts/stage.py').read_text(encoding='utf-8')
        self.assertIn('Diagnose-Browser-SignIn.cmd',stage)
        self.assertIn('Diagnose-Browser-SignIn.ps1',stage)

    def test_b1r6_docs_and_workflow_revision(self):
        workflow=(ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertIn('default: r13',workflow)
        self.assertIn('build_source.ps1',workflow)
        release=(ROOT/'docs/RELEASE-NOTES-b1r6.md').read_text(encoding='utf-8')
        self.assertIn('__DEV_SECRETS__',release)
        self.assertIn('x-github-desktop-dev-auth',release)
        readme=(ROOT/'README.md').read_text(encoding='utf-8')
        self.assertIn('b1r6 correction',readme)

    def test_b1r4_profile_and_protocol_source_patch_remain_isolated(self):
        patch = (ROOT/'scripts/patch_source.py').read_text(encoding='utf-8')
        self.assertIn('if (!process.env.GHD_PORTABLE_ROOT)', patch)
        self.assertIn('possibleProtocols.forEach(protocol => setAsDefaultProtocolClient(protocol))', patch)
        self.assertIn('setupAutoUpdater()', patch)
        stage = (ROOT/'scripts/stage.py').read_text(encoding='utf-8')
        self.assertIn('Configure-Browser-SignIn.cmd', stage)
        self.assertIn('AuthProtocolRecovery.bin', stage)

    def test_dependency_detection_reads_real_lockfile_shape(self):
        detector = module('detect_build_system')
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root/'app').mkdir()
            (root/'vendor/native').mkdir(parents=True)
            (root/'.node-version').write_text('24.22.2\n', encoding='utf-8')
            (root/'package.json').write_text(json.dumps({'scripts': {'build:prod':'npm run compile:prod && npm run package', 'postinstall':'ts-node script/post-install.ts'}, 'engines': {'npm': '>= 11.17.0'}}), encoding='utf-8')
            for path in ('package-lock.json','app/package-lock.json','vendor/native/package-lock.json'):
                (root/path).write_text('{"lockfileVersion":3}', encoding='utf-8')
            actual = detector.detect(root)
            self.assertEqual(actual['package_manager'], 'npm')
            self.assertEqual(actual['npm_engine'], '>= 11.17.0')
            self.assertEqual(set(actual['lockfiles']), {'package-lock.json','app/package-lock.json','vendor/native/package-lock.json'})
            self.assertEqual(len(actual['lockfiles']['package-lock.json']), 64)
            (root/'app/package-lock.json').unlink()
            with self.assertRaisesRegex(RuntimeError, 'Missing root/app npm lockfile'):
                detector.detect(root)
            (root/'yarn.lock').touch()
            with self.assertRaisesRegex(RuntimeError, 'ambiguous'):
                detector.detect(root)

    def test_legacy_yarn_detection_and_unknown_manager_rejection(self):
        detector = module('detect_build_system')
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root/'app').mkdir(); (root/'vendor').mkdir()
            (root/'.node-version').write_text('24.22.1', encoding='utf-8')
            (root/'package.json').write_text(json.dumps({'scripts': {'build:prod':'yarn compile:prod', 'postinstall':'ts-node script/post-install.ts'}}), encoding='utf-8')
            for path in ('yarn.lock','app/yarn.lock','vendor/yarn-1.22.22.js'):
                (root/path).write_text('fixture', encoding='utf-8')
            self.assertEqual(detector.detect(root)['package_manager'], 'yarn')
            (root/'pnpm-lock.yaml').touch()
            with self.assertRaisesRegex(RuntimeError, 'ambiguous'):
                detector.detect(root)

    def test_npm_dev_install_before_production_and_dynamic_cache(self):
        script = (ROOT/'scripts/build_source.ps1').read_text(encoding='utf-8')
        dev = script.index("$env:NODE_ENV = 'development'")
        install = script.index('& $npm ci --include=dev --foreground-scripts')
        production = script.index("$env:NODE_ENV = 'production'")
        build = script.index('& $npm run build:prod')
        self.assertTrue(dev < install < production < build)
        self.assertIn('Assert-Lockfiles', script)
        self.assertIn('does not satisfy upstream minimum', script)
        workflow = (ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertIn('cache: ${{ steps.source.outputs.manager }}', workflow)
        self.assertNotIn('cache: yarn', workflow)

    def test_official_engine_pin_and_zip_fallback(self):
        for workflow in (ROOT/'.github/workflows').glob('*.yml'):
            text = workflow.read_text(encoding='utf-8')
            self.assertIn('engine: official', text)
            self.assertIn('vhick/Portable-Package-Builder@9bf686ec29a46073ca3c27638e62862eb8cc9079', text)
            self.assertNotIn('official-tool-sha256:', text)
            self.assertNotIn('official-tool-url:', text)
            self.assertNotIn('running-exe:', text)
            self.assertIn('steps.installer.outputs.official-installer-file', text)
            self.assertIn('steps.installer.outputs.official-installer-sha256', text)
            self.assertIn('steps.installer.outputs.app-id', text)
            self.assertIn('steps.installer.outputs.app-version', text)
            self.assertIn('source-dir: work/GitHubDesktopPortable', text)
            self.assertIn("steps.official_stage.outcome == 'failure'", text)
            self.assertNotIn('engine: custom-nsis', text)

    def test_official_staging_protects_nonempty_data_and_preserves_appid(self):
        import sys
        sys.path.insert(0, str(ROOT/'scripts'))
        try:
            official = module('prepare_official')
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            source = work/'GitHubDesktopPortable'
            ai = source/'App/AppInfo'; ai.mkdir(parents=True)
            data = source/'Data/TraceGuard'; data.mkdir(parents=True)
            ini = ai/'appinfo.ini'
            ini.write_text('[Details]\nAppID=GitHubDesktopPortable\n[Control]\nStart=GitHubDesktopPortable.exe\n', encoding='utf-8')
            existing = data/'journal.bin'; existing.write_bytes(b'user-data-fixture')
            with self.assertRaisesRegex(RuntimeError, 'actual user Data'):
                official.prepare(work)
            self.assertEqual(existing.read_bytes(), b'user-data-fixture')
            self.assertFalse((ai/'installer.ini').exists())
            existing.unlink()
            result = official.prepare(work)
            self.assertEqual(result.name, 'GitHubDesktopPortable')
            # Windows TEMP may use an 8.3 alias; prepare() resolves it.
            # Compare filesystem identity, not the lexical path spelling.
            self.assertTrue(result.samefile(source))
            self.assertTrue(source.exists())
            self.assertFalse((result/'App/AppInfo/installer.ini').exists())
            settings = (result/'Other/Source/installer.ini').read_text(encoding='utf-8')
            self.assertNotIn('RemoveDataDirectory', settings)
            self.assertIn('CloseEXE=GitHubDesktopPortable.exe', settings)
            self.assertIn('RemoveAppDirectory=true', settings)
            self.assertIn('RemoveOtherDirectory=true', settings)
            self.assertTrue((result/'Data/TraceGuard').is_dir())
            self.assertTrue((result/'help.html').is_file())

    def test_official_staging_accepts_alternate_workspace_spelling(self):
        import sys
        sys.path.insert(0, str(ROOT/'scripts'))
        try:
            official = module('prepare_official')
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            source = work/'GitHubDesktopPortable'
            ai = source/'App/AppInfo'
            ai.mkdir(parents=True)
            (ai/'appinfo.ini').write_text(
                '[Details]\nAppID=GitHubDesktopPortable\n[Control]\nStart=GitHubDesktopPortable.exe\n',
                encoding='utf-8')
            other = work/'different-directory'
            other.mkdir()
            # An existing intermediate directory followed by '..' provides
            # a noncanonical spelling on both Windows and POSIX. It models
            # the identity distinction exposed by the Windows 8.3 alias.
            alias_work = other/'..'
            alias_source = alias_work/'GitHubDesktopPortable'
            result = official.prepare(alias_work)
            self.assertNotEqual(result, alias_source)
            self.assertTrue(result.samefile(alias_source))
            self.assertTrue(result.samefile(source))
            self.assertFalse(result.samefile(other))
            self.assertEqual(result.name, 'GitHubDesktopPortable')
            self.assertTrue((source/'help.html').is_file())

    def test_old_appid_rejected_without_mutating_stage(self):
        import sys
        sys.path.insert(0, str(ROOT/'scripts'))
        try:
            official = module('prepare_official')
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)/'GitHubDesktopPortable'
            ini = root/'App/AppInfo/appinfo.ini'
            ini.parent.mkdir(parents=True)
            ini.write_text('[Details]\nAppID=GitHubDesktopPortableVhick\n[Control]\nStart=GitHubDesktopPortable.exe\n', encoding='utf-8')
            before = ini.read_bytes()
            with self.assertRaisesRegex(RuntimeError, 'Legacy GitHubDesktopPortableVhick AppID'):
                official.prepare(Path(td))
            self.assertEqual(ini.read_bytes(), before)
            self.assertFalse((root/'help.html').exists())
            self.assertFalse((Path(td)/'GitHubDesktopPortableVhick').exists())

    def test_installer_identity_and_filename_consistent(self):
        for workflow in (ROOT/'.github/workflows').glob('*.yml'):
            text = workflow.read_text(encoding='utf-8')
            self.assertNotIn('GitHubDesktopPortableVhick', text)
            self.assertIn('source-dir: work/GitHubDesktopPortable', text)
            self.assertIn('isolated-source/GitHubDesktopPortable/', text)
            self.assertIn('^GitHubDesktopPortable_', text)
            self.assertIn('default: r13', text)
        script = (ROOT/'scripts/validate_installer.ps1').read_text(encoding='utf-8')
        self.assertIn("$AppId -cne 'GitHubDesktopPortable'", script)
        self.assertIn('$provenance.folder -cne $AppId', script)
        self.assertIn('"${AppId}_${AppVersion}_official-${Revision}.paf.exe"', script)
        self.assertNotIn('GitHubDesktopPortableVhick', script)

    def test_official_help_and_config_precede_zip(self):
        stage = module('stage')
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / stage.FOLDER
            root.mkdir()
            stage.prepare_package_docs(root)
            helpfile = root / 'help.html'
            configfile = root / 'Other/Source/installer.ini'
            stage.check_help(helpfile.read_text(encoding='utf-8'))
            self.assertIn('GitHubDesktopPortable.exe', helpfile.read_text(encoding='utf-8'))
            self.assertIn('TraceGuard', helpfile.read_text(encoding='utf-8'))
            stage.check_installer_ini(configfile.read_text(encoding='utf-8'))
            original = helpfile.read_bytes(), configfile.read_bytes()
            stage.prepare_package_docs(root)
            self.assertEqual(original, (helpfile.read_bytes(), configfile.read_bytes()))
        source = (ROOT/'scripts/stage.py').read_text(encoding='utf-8')
        self.assertLess(source.index('prepare_package_docs(root)', source.index('def build(')), source.index('with zipfile.ZipFile(zippath'))
        self.assertIn('require_official_docs=True', source)

    def test_old_help_without_body_fails_before_any_config_write(self):
        stage = module('stage')
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            old = root/'help.html'
            old.write_text('<html><h1>Existing GitHub Desktop help</h1></html>', encoding='utf-8')
            before = old.read_bytes()
            with self.assertRaisesRegex(RuntimeError, 'OFFICIAL_HELP_INVALID'):
                stage.prepare_package_docs(root)
            self.assertEqual(old.read_bytes(), before)
            self.assertFalse((root/'Other/Source/installer.ini').exists())

    def test_unsupported_or_legacy_installer_config_is_not_overwritten(self):
        stage = module('stage')
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            legacy = root/'App/AppInfo/installer.ini'
            legacy.parent.mkdir(parents=True)
            legacy.write_text('[MainDirectories]\nRemoveDataDirectory=false\n', encoding='utf-8')
            before = legacy.read_bytes()
            with self.assertRaisesRegex(RuntimeError, 'legacy'):
                stage.prepare_package_docs(root)
            self.assertEqual(legacy.read_bytes(), before)
            legacy.unlink()
            cfg = root/'Other/Source/installer.ini'
            cfg.parent.mkdir(parents=True)
            cfg.write_text(stage.INSTALLER_INI.replace('RemoveAppDirectory=true', 'RemoveAppDirectory=false'), encoding='utf-8')
            before = cfg.read_bytes()
            with self.assertRaisesRegex(RuntimeError, 'Unexpected official installer.ini'):
                stage.prepare_package_docs(root)
            self.assertEqual(cfg.read_bytes(), before)
            self.assertFalse((root/'help.html').exists())

    def test_official_validator_checks_engine_specific_provenance_and_payload(self):
        script = (ROOT/'scripts/validate_installer.ps1').read_text(encoding='utf-8')
        for marker in ('official-3.9.24-source-compiled-bundled-nsis', '$Installer.json', '$Installer.sha256', 'App/GitHubDesktop/GitHubDesktop.exe', 'help.html', 'Unexpected official installer filename or revision', 'Installer contains unexpected Data payload'):
            self.assertIn(marker, script)

if __name__ == '__main__': unittest.main()
