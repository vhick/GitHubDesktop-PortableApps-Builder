# b1r9 — use Universal Portable Package Builder v1.1.0

Supersedes b1r8 installer integration, while retaining its adaptive npm/Yarn build and all previously working portability source/launcher code. b1r7 with GitHub Desktop 3.6.11 remains the last user-confirmed working baseline.

## Verified shared action contract

- Tag `v1.1.0` resolves to commit `9bf686ec29a46073ca3c27638e62862eb8cc9079`. Both workflows pin that commit.
- `engine: official` compiles the bundled PortableApps.com Installer 3.9.24 NSIS template with its bundled compiler. Omit `official-source-dir` to use bundled sources. Removed `official-tool-url` and `official-tool-sha256` (obsolete).
- The source generator reads `Other/Source/installer.ini`. Supported keys for this application are `RemoveAppDirectory`, `RemoveOtherDirectory`, `CheckRunning.CloseEXE`, `CheckRunning.CloseName`. `RemoveDataDirectory` is unsupported. Data is excluded by shared action before vendor compilation. `running-exe` is only passed to the custom NSIS branch in shared build.ps1; official uses `[CheckRunning]` instead. We explicitly check the root launcher which is designed to remain alive for the app's lifetime. Actual guard behavior is not verified.
- Root `help.html` must contain a real HTML document and body; new staging produces it before ZIP. The shared action checks it and does not generate it.
- Shared action outputs `official-installer-file`, `official-installer-sha256`, `app-id`, `app-version` are used directly. Shared output naming is `<source folder>_<PackageVersion>_official-<revision>.paf.exe`; staged folder remains `GitHubDesktopPortableVhick`. Independent validation compares the exact filename, metadata, SHA256 sidecar, JSON provenance, PE and archive listing. A compiled real installer has not been produced or tested here.
- Release Publisher v1.1.1 SHA remains unchanged. No custom engine fallback. ZIP-only failure handling retained.

## Retry without rebuilding

Run the packaging-only workflow using the exact published release tag, ZIP filename and a fresh installer revision `r9`. It checks publisher SHA256SUMS.txt, extracts to fresh disposable staging, and creates missing help/config there without altering the original ZIP. Existing invalid/conflicting help or config is refused instead of overwritten. Full build is required if no validated ZIP exists. An earlier b1r8 official staging folder is not itself a supported repackaging source.

## Evidence and limits

34 offline tests passed (local Python; no GUI or Windows execution). Both workflow YAML files parsed; kit archive checked and extracted for repeat tests. Existing upstream app patches, launcher sources, build_source.ps1, resolver and detector preserved byte-for-byte. No claim that official installer compilation, actual setup, upgrade, rollback, notifications, multi-account sign-in or publication has passed for this revision. Preserve entire Data and backup any personal files in managed App/Other before upgrading. Test destination identity and install/upgrade in a disposable Windows location. Official vendor-template compilation does not confer PortableApps.com certification or GitHub endorsement.

## Primary sources inspected

- https://github.com/vhick/Portable-Package-Builder/releases/tag/v1.1.0
- https://github.com/vhick/Portable-Package-Builder/commit/9bf686ec29a46073ca3c27638e62862eb8cc9079
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/action.yml
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/README.md
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/scripts/build.ps1
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/scripts/build-official.ps1
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/scripts/generate-official-config.py
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/scripts/common.ps1
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.1.0/tests/test-official.ps1
