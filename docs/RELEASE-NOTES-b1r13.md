# b1r13 — Windows filesystem identity test correction (2026-12-02)

The supplied `logs_126244095688.zip` reports a failure before upstream download: `test_official_staging_protects_nonempty_data_and_preserves_appid`, line 437, `self.assertEqual(result, source)`. The paths differ by the Windows 8.3 alias `RUNNER~1` versus `runneradmin`. 46 of 47 tests passed.

The production staging script already resolves the workspace correctly. Replace the lexical comparison with `self.assertTrue(result.samefile(source))`, retain every existing data and AppID assertion, and add a real alternate-spelling filesystem fixture (existing directory followed by `..`) with a negative check for an unrelated directory. This models path identity without requiring Windows 8.3 aliases on the local test host. No self-tests disabled. Python reference: https://docs.python.org/3/library/pathlib.html#pathlib.Path.samefile

Both workflow defaults are now r13. All production scripts, source patches, launcher, shared action pins, and installer engine remain unchanged. The desired AppID, ZIP root, and default installer folder remain `GitHubDesktopPortable`. The collision warning and existing Data migration instructions in README still apply.

Run the full source build with upstream_version=3.7.1, package_revision=r13, publish=true. The old r10 ZIP uses the former AppID, so it is not suitable for the current packaging-only workflow.

Windows CI, real installer destination, runtime sign-in, and upgrade tests remain unverified for this revision.
