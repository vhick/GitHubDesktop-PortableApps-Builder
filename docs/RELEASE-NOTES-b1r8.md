# b1r8 — 2026-12-01

## Failure and fix

The submitted logs_126106933507.zip show 25 self-tests passed, then release-3.7.1 was resolved, and source retrieval stopped at get_source.ps1 line 18: Missing expected yarn.lock. This was not a release resolver or source-portability patch failure. No app/installer was built in that run.

3.7.1 upstream package.json uses npm scripts and specifies npm >=11.17.0. Root and app package-lock.json use lockfileVersion 3. script/npm.ts detects npm ci and selects frozen nested app ci; upstream CI uses npm ci with TARGET_ARCH and npm_config_arch. Node 24.22.2 bundles npm 11.19.1. We preserve lifecycle scripts, use npm ci --include=dev --foreground-scripts before npm run build:prod, and check lockfile hashes before and after. Older Yarn builds continue to use the upstream vendored Yarn and explicit developer dependencies. Unknown or conflicting managers/lockfiles and insufficient npm versions fail closed. Source patch anchors, OAuth guard and launcher have not been changed.

## Official installer

Both workflows now invoke the existing immutable Universal Portable Package Builder v1.0.0 (0112c35580e83b37eb8757ebcb949274e1631a04), engine official, with official distribution 3.9.18, SHA-256 8dc84002f08ae7bf31dd2f422f6f173b6b8ba2371fd508a9876e13f2eb6ef75a, from the PortableApps SourceForge project. This version was selected because the vendor checksum was available in the retrieved official product page; it is not the latest version. No custom NSIS fallback. Do not replace URL or digest independently. The action checks hash and PE, extracts the unmodified compiler and bounds execution. The official compiler may display prompts or reject existing metadata; this is still an experimental shared-action engine. Official-tool provenance does not imply endorsement or certification of this third-party app. The installer tool binary was not downloaded/run here.

Preserve AppID GitHubDesktopPortableVhick, root launcher and ZIP name. After independently validating ZIP, rename only disposable staging to match AppID (the pinned shared action searches for an installer using the staging folder prefix; official installer names by AppID). Add help.html and installer.ini with RemoveDataDirectory=false; reject any actual user Data. The validated installer alone is copied to release staging after checksum and PE/archive checks. Existing ZIP is untouched. Actual official installer target folder may differ from the old custom installer: test in a new folder. Do not automatically transfer credentials or recovery journals across hosts or mix directories. Source release tag includes -official and builder revision, preventing collisions with prior custom engine releases. If official preparation/build/validation fails, publish only validated ZIP under -ziponly when publish=true and mark build failed. Repackage-only reuses ZIP+checksum without recompiling; it also uses official, leaves original release intact.

## Sources (inspected)
- https://raw.githubusercontent.com/desktop/desktop/release-3.7.1/package.json
- https://raw.githubusercontent.com/desktop/desktop/release-3.7.1/package-lock.json
- https://raw.githubusercontent.com/desktop/desktop/release-3.7.1/app/package-lock.json
- https://raw.githubusercontent.com/desktop/desktop/release-3.7.1/script/post-install.ts
- https://raw.githubusercontent.com/desktop/desktop/release-3.7.1/script/npm.ts
- https://raw.githubusercontent.com/desktop/desktop/release-3.7.1/.github/actions/setup-ci-environment/action.yml
- https://raw.githubusercontent.com/nodejs/node/v24.22.2/deps/npm/package.json
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.0.0/action.yml
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.0.0/scripts/build-official.ps1
- https://raw.githubusercontent.com/vhick/Portable-Package-Builder/v1.0.0/scripts/build.ps1
- https://portableapps.com/apps/development/portableapps.com_installer (vendor-published 3.9.18 hash)
- https://sourceforge.net/projects/portableapps/files/PortableApps.com%20Installer/PortableApps.comInstaller_3.9.18.paf.exe/download
- https://portableapps.com/manuals/PortableApps.comLauncher/ref/paf/installer.html

## Evidence

30 local tests (including five new regression tests) and both YAML files: STATIC-VALIDATED. Source definitions and action inputs: SOURCE-INSPECTED. Tests use synthetic fixtures, not a complete upstream checkout. Windows compilation, official installer generation, actual installed destination/upgrade/data preservation, sign-in including multiple accounts, notification and publication: NOT YET VERIFIED. No claim of official package certification. Run full build with 3.7.1/r8 first; test ZIP before any installer upgrade. Keep a known-good b1r7 package and full Data backup. No launcher or OAuth code was modified.
