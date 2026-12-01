# GitHub Desktop PortableApps Builder Kit — b1r11 (short official installer path + adaptive Webpack heap)

## Current release b1r11 — read this first (2026-12-01)

- **b1r10 Windows build and ZIP-only publication succeeded for GitHub Desktop 3.7.1.** The official installer failed while opening a Copilot resource. The unnormalized compiler-relative input path was 262 UTF-16 units (normalized 243). This strongly suggests legacy path handling, but the failed isolated file has not been inspected. See `docs/RELEASE-NOTES-b1r11.md`.
- **b1r11 uses a unique short output directory under RUNNER_TEMP** for the shared action in both workflows. The pinned action creates its isolated source below this directory. Source files and the ZIP remain unchanged. A preflight checks readable payload files and projected path lengths; a failure diagnostic checks the reported resource in both source and isolated staging. No OS policy edits, no Copilot removals, and no custom installer fallback.
- **Retry installer only, without a full source build.** Use the exact release tag `portable-ghdesktop-v3.7.1-g534cde99-b31f7ede0-r10-official-ziponly`, source ZIP `GitHubDesktopPortable_3.7.1_x64_r10.zip`, installer revision `r11`, and publish `true`. Original ZIP SHA-256: `ba5cd4dd4dd6d93f937ba806380fa0a46bab4568f5063c1cdd6c808208f3ec5d`. The new PAF retains PackageVersion 3.7.1.10 and has installer revision r11. A new release is created; the original stays unchanged.


- **b1r10 fixes the observed 4 GiB Webpack heap crash.** After a successful locked dependency install, the builder reads physical RAM from the Windows runner and adjusts only the audited `compile:prod` command in the disposable upstream `package.json`. The heap ceiling is 75% of visible physical RAM rounded down to 256 MiB, capped at 10 GiB (roughly 5.75–6 GiB on an 8 GiB runner, 10 GiB on a 16 GiB runner). It logs available memory, warns when headroom is low, checks source drift and records before/after hashes in provenance. This is not a guarantee of available physical memory. No paid-runner switch, repeated automatic builds, or pagefile changes. See `docs/RELEASE-NOTES-b1r10.md`.
- Both workflows use **Universal Portable Package Builder v1.1.0** (`9bf686ec29a46073ca3c27638e62862eb8cc9079`), with `engine: official`, using its bundled PortableApps.com Installer 3.9.24 source and compiler. No external installer EXE download, obsolete `official-tool-*` inputs, or custom-NSIS fallback. Universal Release Publisher v1.1.1 remains unchanged.
- A meaningful root `help.html` (including the required HTML body) and `Other/Source/installer.ini` are generated before ZIP validation. The official generator does not accept `RemoveDataDirectory`; the shared engine excludes Data. `[CheckRunning] CloseEXE=GitHubDesktopPortable.exe` checks the launcher rather than using the custom-engine `running-exe` argument. Actual running-app guard and Data preservation require Windows acceptance tests.
- b1r8's dynamic npm/Yarn support, source compatibility gates, launcher, OAuth and TraceGuard implementation are retained. User-confirmed baseline: b1r7/3.6.11. The b1r9 user run confirms dependency installation but failed at Webpack; b1r10 Windows compilation and ZIP publication are verified by the user-supplied CI log; runtime remains unverified.
- Full build: extract kit into existing repo, replace supplied files, commit/push, run **Build GitHub Desktop PortableApps (source-built x64)** with `upstream_version=3.7.1` (or `latest`), `package_revision=r11`, `publish=true`. If official installer compilation or validation fails, the independently validated ZIP is published under `-ziponly` when publishing is enabled, and the job reports failure.
- Packaging-only retry: use **Repackage validated GitHub Desktop ZIP (installer only)** with the exact existing tag and ZIP filename, `installer_revision=r11`, and `publish=true`. This verifies the original published checksum and adds missing help/config only to disposable extracted staging; it keeps the original ZIP bytes and source identity. Invalid existing help, unexpected configuration, or actual user Data causes a safe failure rather than an overwrite.
- AppID remains `GitHubDesktopPortableVhick`. Only disposable installer staging takes that folder name; the ZIP and root launcher retain `GitHubDesktopPortable`. The official installer may choose an AppID-named destination. Test in a fresh location before updating an existing package. Close all app/launcher processes, verify clean recovery, back up all `Data` and any personal files in managed `App` or `Other` directories. Do not merge active profiles or delete recovery journals. Never delete the last working copy until the new version and profile have been tested. Official installer execution/upgrade, rollback and host credential isolation remain unverified.
- New installer validation checks official engine-specific action outputs, exact filename and metadata, generated provenance and checksum sidecars, PE and embedded application/help files, and rejects unexpected Data payload. Static checks are not real Windows installer execution.

See `docs/RELEASE-NOTES-b1r11.md`, `docs/RELEASE-NOTES-b1r10.md`, `docs/RELEASE-NOTES-b1r9.md` and `docs/VALIDATION.md` for exact integration and validation. Historical release notes retain the old versions and are not current setup instructions.

**Selected mode:** PORTABLEAPPS only. **Target architecture:** Windows x64.

This independent repository builds **GitHub Desktop from the exact stable upstream tag** (automatically resolved newest published stable, or explicitly selected stable X.Y.Z), adds an early in-process Electron profile redirection, compiles a genuine Win64 root launcher, stages a PortableApps-compatible package, independently validates a ZIP, invokes the pinned shared official-source installer action, then publishes using the pinned Universal Release Publisher.

This kit is **not** an official GitHub Desktop portable distribution. b1r6 was user-confirmed working with browser OAuth sign-in and b1r7 was subsequently user-confirmed working with 3.6.11. These confirmations do not apply to 3.7.1 or b1r10. No Windows application executable or release was produced while authoring b1r11; the uploaded b1r10 CI log confirms compilation and ZIP publication. Full portability across machines remains unproven. It is intentionally conservative about credentials, authentication protocol handling, and notifications; see `docs/PORTABILITY-AUDIT.md` and `docs/VALIDATION.md` before relying on it.

## b1r7 — dynamic stable release + strict source-compatibility gates (2026-11-21)

**User-reported failure:** `logs_121437119019.zip` successfully resolves and downloads `release-3.6.11` (commit prefix `0102f49a` in the Windows log), but `scripts/patch_source.py` rejects it solely because the former adapter hard-coded `3.6.10`. Before b1r7, `latest` also had a separate `--adapter-max 3.6.10` cap, so selecting `latest` would not build the newest stable version.

**b1r7 behavior:** `latest` chooses the highest **published** stable `release-X.Y.Z` using numeric sorting. An explicit `3.6.11` remains accepted. The patcher no longer compares the version against a fixed maximum; instead it checks the checked-out source's application identity/license, stable version, early Electron bootstrap point, seven exact portability patch anchors, development OAuth identity and callback, and Electron single-instance routing. **All source preflight checks pass before any source file is changed.** A missing/duplicated/changed anchor causes a hard failure, not a best-effort edit. The actual Windows compiler, compiled-OAuth and package validators still run independently.

GitHub Desktop 3.6.11's official release notes list Git 2.56.1 as its stable change. The source for 3.6.11 retains the audited exact patch anchors and OAuth formula. This makes it a suitable target for the dynamic adapter, and the user subsequently confirmed b1r7 worked with 3.6.11; this does not establish exhaustive runtime or cross-machine portability. Future stable versions can only proceed when the same structural and OAuth contracts remain valid. Passing those checks does not guarantee runtime compatibility after broader upstream changes.

**Preserve the b1r6 fixes:** The b1r6 Windows C++ launcher, `x-github-desktop-dev-auth://` callback, explicit consent, per-user reversible registration, process-tree tracking, legacy recovery journals, and Data safety are unchanged. **Never delete existing `Data/` or `Data/TraceGuard/` during a version upgrade.**

**Use:** In Actions select `upstream_version=latest` (or `3.6.11`), `package_revision=r7`, and `publish=true`. An installer-only retry cannot fix this source patcher failure. See `docs/RELEASE-NOTES-b1r7.md` for exact steps and verification limits.

## b1r6 correction — actual source-built OAuth protocol (2026-11-13)

**Root cause verified in `release-3.6.10` upstream source:** `app/app-info.ts` sets `__DEV_SECRETS__ = true` when `DESKTOP_OAUTH_CLIENT_SECRET` is not provided (as in this community builder). `app/src/main-process/main.ts` then expects `x-github-desktop-dev-auth://`, NOT the `x-github-desktop-auth://` production URI that b1r4/b1r5 registered. The browser cannot complete authorization when the application and handler expect different schemes. The built-in upstream development OAuth client is used unchanged; this kit does not inject a fake secret or borrow the official production client secret. See upstream source files:

- https://github.com/desktop/desktop/blob/release-3.6.10/app/app-info.ts
- https://github.com/desktop/desktop/blob/release-3.6.10/app/src/main-process/main.ts
- https://github.com/desktop/desktop/blob/release-3.6.10/app/src/lib/api.ts

**b1r6 changes:** The compiled launcher temporarily registers only `HKCU\Software\Classes\x-github-desktop-dev-auth` after existing `Data/AuthRedirectConsent.txt=enabled`; its new rollback file is `Data/TraceGuard/AuthDevProtocolRecovery.bin`. On startup it FIRST examines and conditionally restores the *old* b1r4/b1r5 `x-github-desktop-auth` handler using the existing `AuthProtocolRecovery.bin` journal; if recovery is conflicted it halts without touching another app's handler. The development handler is journaled, conditionally restored on clean shutdown, and protected by the existing process mutex. `scripts/build_source.ps1` fails if custom OAuth credentials are injected because they would invalidate the source/launcher identity. `scripts/stage.py` checks that `resources/app/main.js` actually includes the development callback scheme. No changes to installed applications or HKLM are intended.

**Upgrade:** Close and back up the entire portable folder (especially `Data`). Replace only the application and launcher components from the **r6** ZIP or install carefully over the same directory. Keep the old `Data/TraceGuard/AuthProtocolRecovery.bin` journal; b1r6 uses it for safe legacy cleanup. Never delete or edit recovery journals to bypass a conflict. Close installed GitHub Desktop while testing and do not run either app as Administrator. When signed in, close the portable app and verify the launcher exits and the handler is restored.

If sign-in still fails after b1r6, while the portable app is open, run `Other\Source\Diagnose-Browser-SignIn.cmd`. It only reads existing protocol registrations and writes `Data\TraceGuard\AuthDiagnostics.txt` containing yes/no checks and token-free status labels. Share that file, not your browser callback URL. If Windows blocks scripts by policy, do not disable protection merely to run this optional diagnostic.

**Historical status of the b1r6 authoring phase:** Subsequent user testing confirmed browser sign-in worked with b1r6. The b1r7/3.6.11 build was subsequently user-confirmed working. Do not send OAuth `code`, `state`, callback URLs or unredacted application logs when reporting failures.

## Historical: b1r5 launcher correction (superseded OAuth registration)

**Actual user evidence:** b1r4 launches GitHub Desktop's GUI, but the browser authorization never returns successfully. Task Manager shows `GitHubDesktopPortable.exe` still alive after the GUI closes. The provided `Data/AuthRedirectConsent.txt` contains `enabled`; the TraceGuard status says a second launcher found the authentication mutex already owned. The supplied recovery journal was successfully parsed, showing no prior per-user auth protocol key existed. This does **not** prove what Windows currently has registered.

**Identified code bug:** b1r4 uses `WaitForSingleObject(job, INFINITE)` after the app's process exits. A Windows Job Object is **not** ordinarily signaled merely because its active process count reaches zero. That design can leave a launcher process stuck indefinitely and the temporary callback handler unrecovered. Callback-only launches have the same job wait and can also remain stuck. See Microsoft's Job Objects documentation.

**b1r5 fix:** The **main** launcher now waits for `GitHubDesktop.exe`, then queries Job Object **ActiveProcesses** until the tracked tree empties. Callback-only launches start the same packaged application with their quoted `--protocol-launcher` URL, close handles, and exit promptly without taking the registry mutex. Concurrent **ordinary** launches that cannot acquire the session mutex now stop rather than silently starting an untracked instance. No forced termination is used. If process tracking fails, the guard preserves its recovery journal rather than restoring an uncertain state. An isolated C++ Windows job fixture runs in CI, and token-free status messages identify which stage the callback reached.

**Important upgrade from a stranded b1r4 launcher:** Close the GUI, confirm any remaining `GitHubDesktopPortable.exe` belongs to **this portable folder**, and end only that stranded launcher in Task Manager. **Back up the entire Data directory and do not delete `Data/TraceGuard/AuthProtocolRecovery.bin`.** Replace `App/`, `Other/` and the root launcher from the new r6 package, keeping Data untouched. On first new launch the journal is evaluated, and the prior handler restored only where ownership can be established; then the new session can register its own temporary callback using existing consent. If registry ownership differs, the launcher must leave the conflict and journal for manual review. The sign-in result still needs Windows GUI testing (and the b1r5 handler was later proven to have the wrong scheme).

**Diagnostic after sign-in attempt:** Open `Data/TraceGuard/AuthProtocolStatus.txt`. `AUTH HANDLER ACTIVE` confirms our registration step succeeded, `CALLBACK INVOKED` means Windows launched our handler (not proof GitHub Desktop accepted it), `CALLBACK SPAWN FAILED` means its child process could not start, and `CLEAN EXIT` means prior handler restoration completed. Do not share OAuth links, codes, tokens, or unredacted app logs. Read `docs/RELEASE-NOTES-b1r5.md` for detailed evidence and acceptance steps.

**Validation:** local tests and kit structure only at authoring time; the new b1r5 Windows PE, job fixture, login flow and installer upgrade are NOT YET VERIFIED. The shared pinned actions are unchanged; the version-limited adapter was replaced in b1r7.

## Historical: b1r4 sign-in attempt (incorrect for community OAuth build)

**Problem reproduced by user:** The b1r3 program launches and opens the browser, but after GitHub authorization the browser never returns to the portable application. The b1r3 source patch explicitly stopped registering all Windows schemes. GitHub Desktop 3.6.10 uses `x-github-desktop-auth://` for OAuth callbacks; without an active Windows handler, authentication cannot finish.

**Fix:** The real root C++ launcher now prompts on first normal launch for permission to manage **one** user-level URL scheme for the session: `HKCU\Software\Classes\x-github-desktop-auth`. The YES choice is recorded as `Data/AuthRedirectConsent.txt` and used on subsequent starts; NO is also remembered. A separate **Other/Source/Configure-Browser-SignIn.cmd** can be used later to change that preference through the compiled launcher, without modifying or executing any arbitrary registry script.

With consent, the launcher preserves the original handler command and `URL Protocol` value (including exact value types/bytes and whether the corresponding keys existed) in a durable `Data/TraceGuard/AuthProtocolRecovery.bin` **before changing the registry**. It points callbacks at the real root `GitHubDesktopPortable.exe --protocol-launcher "%1"`, which forwards them to the packaged application with the portable environment. The source-built application still suppresses broad automatic registration of `x-github-client`, `github-windows` and unrelated schemes.

After complete application/child-process shutdown, the launcher restores the saved handler **only if its own exact command is still the registered command**. It avoids overwriting any registry value another program has changed, removes only newly created empty keys, and retains a recovery journal for a conflicted/interrupted operation. The next launch retries idempotent recovery; a registry conflict blocks a new override. A process mutex prevents two portable copies from registering the callback at the same time. The callback subprocess never modifies the registry or asks again.

**Limitations:** The installed GitHub Desktop will not receive that scheme's sign-in callbacks while the portable session owns it. Running installed/portable concurrently is not advised. Windows UserChoice overrides, mismatched elevation, browser prompts or external handlers may still prevent sign-in; the fix does not guarantee success without real GUI testing. GitHub credential storage and notifications remain separately unverified. No permanent association, elevation, HKLM edit, shell shortcut cleanup or broad registry sweep is used.

**Validation:** 16 local Python static/regression tests pass. b1r4's C++ compile and isolated Windows registry fixture are configured in CI but have NOT run in this environment. Do not call this a runtime-confirmed sign-in fix until the user completes the Windows flow.

## b1r3 correction (2026-11-12)

The user's b1r2 GitHub Actions logs showed a **successful complete GitHub Desktop 3.6.10 Electron source build** and a failure in the **separate C++ launcher compilation** step. `compile_launcher.ps1` created a transient batch file, then launched it with nested PowerShell/CMD quoting. Windows CMD split the Visual Studio path containing spaces and failed before invoking `cl.exe`.

b1r3 replaces the brittle batch file with Microsoft's documented Visual Studio `Launch-VsDevShell.ps1` in the current PowerShell process, then invokes `cl.exe` directly using argument-array boundaries and checks the resulting x64 PE. The change is confined to the launcher compiler step and regression tests; no upstream source adapters, data handling or shared actions are changed. No completed b1r3 Windows build or GUI runtime test is claimed.

## Quick start with GitHub Desktop (no local compiler required)

1. On github.com, create an **empty, separate** repository, e.g. `GitHubDesktop-PortableApps-Builder`. Do not fork `desktop/desktop`. Choose public or private. Do not generate a README from GitHub's creation screen.
2. In GitHub Desktop, select **File → Clone Repository → URL**, then paste your empty repository URL; choose a local folder.
3. Extract this kit ZIP **into that repository's root**. Ensure `.github/workflows/build-portableapps.yml` exists; on Windows, hidden dot folders may not be visible unless hidden files are shown.
4. In GitHub Desktop, verify all added files, enter a commit message, choose **Commit to main**, and **Push origin**. No `git init` and no local compiler are required.
5. In the browser, open the new repository → **Actions** → **Build GitHub Desktop PortableApps (source-built x64)** → **Run workflow**.
6. Leave `upstream_version=latest` and `package_revision=r11`. Keep `publish=true` to create a downloadable release after both ZIP and installer checks. The workflow is manual by default and may consume substantial Windows Actions minutes.
7. Inspect the Actions job logs. It downloads source/submodules and compiles the real Electron Windows app; successful compilation alone does **not** mean portability is verified.
8. Once the workflow **succeeds**, open the repository's **Releases** page. Download the `GitHubDesktopPortable_..._x64_r11.zip` and its `.paf.exe` installer. The publisher creates `SHA256SUMS.txt` containing the actual SHA-256 for both assets.
9. Extract the ZIP to a regular folder or USB drive, or run the independent PortableApps-style installer. In the PortableApps Platform, refresh the app menu. Start `GitHubDesktopPortable.exe` **in the package root**.
10. Your retained profile and Git global config are under `GitHubDesktopPortable/Data/`. To upgrade, close GitHub Desktop, **back up Data**, replace `App/`, `Other/` and the root launcher while preserving `Data/` unchanged; or select the **same existing portable folder** in the installer. Never merge installed `%APPDATA%` profiles automatically.
11. Rollback: fully exit the app, back up `Data`, restore old `App`, `Other`, and launcher together. A newer profile/database schema may not work with an older app; never discard the newer Data backup.

## b1r2 — correction for submitted b1r1 GitHub Actions logs

The b1r1 run failed at `source-build-and-package / 10_Build actual modified GitHub Desktop application from source` while executing upstream `script/post-install.ts`. Errors TS7016 and TS7006 for `glob` arose because b1r1 set `NODE_ENV=production` **before** Yarn Classic installed dependencies, unintentionally excluding upstream `devDependencies` (`@types/glob`). This kit sets `NODE_ENV=development` while installing, passes explicit `--production=false` to root Yarn, verifies the real `@types/glob` declarations, and switches to production mode only for `build:prod`. No changes to upstream lockfiles, `skipLibCheck`, `transpileOnly`, or fabricated `.d.ts` stubs. The test suite checks this ordering.

**Evidence:** The diagnosis was confirmed from the b1r1 logs and upstream/Yarn source. The subsequent user-run b1r2 workflow **successfully completed GitHub Desktop source compilation**, then failed in the separate C++ launcher compiler (corrected in b1r3). GUI operation, ZIP, installer and portability remain unverified.

## What it does

- Source: a GitHub release tag matching numeric stable `X.Y.Z` only, followed by a `git fetch` of the **exact ref** and recording its full commit SHA and root/app/vendor dependency lockfile SHA-256 values.
- Source adapter: `scripts/patch_source.py` supports `3.6.11` and future published stable source versions only if exact application, OAuth, launch, and patch contracts pass. It rejects missing/duplicated anchors before writing any file. New upstream layouts require manual review.
- Profile: `patches/portable-bootstrap.ts`, imported before normal main-process imports, sets Electron `userData`, `sessionData`, logs and portable AUMID inside `Data/Profile` **before app startup**.
- Git: the compiled launcher passes process-local `HOME`, `GIT_CONFIG_GLOBAL`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME` under `Data/GitHome` to GitHub Desktop and its descendants, without changing Windows system variables.
- Shell: the source patch suppresses broad automatic URL registration. The **compiled launcher**, only with user consent, temporarily overrides the single `x-github-desktop-dev-auth` user handler, preserving/restoring the previous handler conditionally and journaling crash recovery. It never alters HKLM, installed shortcuts, `x-github-client` or `github-windows`.
- Updates: the Squirrel updater is disabled in portable mode, because it assumes a normal installed app and could overwrite that installation.
- Notifications: a separate portable CLSID is chosen to avoid reusing the installed app's Squirrel toast CLSID. Native toast activation still requires separate Windows integration, and click-to-open is not verified.
- Launcher: MSVC C++17 Win64 PE launches the packaged `GitHubDesktop.exe` with argument forwarding, waits for the application, and attempts to wait for descendants. No remote control, process injection, broad cleanup, or automatic elevation.
- Stage: original upstream icon is copied from verified source; 16/32 pixel PNGs are derived from it. Installer identity is independent of official GitHub Desktop and official PortableApps distribution.
- ZIP: verified with Python `zipfile.testzip()`, PE header/architecture, required resources, PortableApps metadata, and safe entry names.
- Installer: generated only by the pinned `vhick/Portable-Package-Builder@v1.1.0` **official** engine of the composite action, pinned in workflow to verified immutable commit SHA.
- Publisher: only `vhick/portable-release-publisher@v1.1.1`, pinned to immutable SHA, with dry-run before real publication; default pruning OFF.

## Major known constraints — READ BEFORE USE

1. **GitHub browser sign-in is enabled only with informed permission.** b1r6 sign-in worked in user testing; 3.7.1 runtime sign-in is not yet verified. First startup asks whether to enable a temporary per-user `x-github-desktop-dev-auth` callback. Select YES for browser authentication. On clean exit the previous handler is restored; if it changed externally, the launcher protects the newer setting and leaves its recovery journal. This development scheme normally differs from the production GitHub Desktop callback, but another development build could conflict; Windows browser/UserChoice settings may still block callbacks. Do not use this package as your sole Git client until end-to-end tests pass.
2. **Credential data may remain on the host.** `keytar` / Windows Credential Manager, Git Credential Manager, Windows DPAPI, SSH-agent, Git/SSH credentials, external tools, Git hooks and downloaded repository paths are not proven entirely contained under `Data`. Sign-in on a different computer may require reauthentication. No unsafe plaintext-token migration is included.
3. **Notifications are not proven fully working.** Windows toast activation/click callbacks typically require OS registration. This package avoids borrowing the installed application's identity, but cannot claim full notification activation portability without an opt-in Windows integration and manual test.
4. **Do not assume no Windows traces.** Windows shell caches, Recent Items, Jump Lists, file dialogs, Prefetch, notifications, OS credential storage, and external apps may create user-managed or OS-managed state. No broad deletion of those areas is attempted.
5. **Source compilation is heavy.** Upstream uses Node/Electron, native modules and npm or vendored Yarn. The kit does not download or ship a precompiled Windows GitHub Desktop binary.
6. **Unverified future releases:** `latest` resolves the newest published stable upstream tag, but the source patcher checks strict source/OAuth contracts and blocks incompatible changes. Passing static checks still requires Windows compilation and manual authentication/portability testing for every new version.
7. **Signing and branding:** This unofficial rebuilt executable is **unsigned by GitHub, Inc.** The launcher and installer are community binaries. Antivirus warnings are possible. The source icon is used with original attribution; do not claim GitHub endorsement.

## Packaging-only retry without recompilation

If a source-built ZIP was already published but its installer failed, open **Actions → Repackage validated GitHub Desktop ZIP (installer only)**. Enter the exact existing builder-repository release tag (`...-ziponly` if the installer failed), the exact ZIP filename, and `installer_revision=r11`. The workflow downloads `SHA256SUMS.txt` and that ZIP from **this same builder repository**, checks the exact SHA-256, extracts the validated contents, prepares root help and the supported installer configuration, invokes the shared official-source installer action, and publishes an independent `-installer-r11-official` release. It never recompiles GitHub Desktop or downloads an unverified external package.

## Workflows, filenames and dependencies

- `.github/workflows/build-portableapps.yml`: one hosted Windows 2022 source-build job with a manual dispatcher; `.github/workflows/repackage-only.yml` is the packaging-only retry path. No paid runner, PAT, local compiler, or committed generated binaries.
- `scripts/resolve_release.py`: GitHub REST API stable resolver, correct numeric version sorting and explicit 404 handling.
- `scripts/get_source.ps1`: pinned upstream Git source checkout and lockfile provenance record.
- `scripts/patch_source.py`, `patches/portable-bootstrap.ts`: fail-closed source modification and audit manifest.
- `scripts/build_source.ps1`: detect npm or Yarn from verified lockfiles, use npm ci with dev dependencies or vendored Yarn `install --frozen-lockfile --production=false` with `NODE_ENV=development` (including upstream nested app install), verify `@types/glob`, then `NODE_ENV=production` for `build:prod` with community signing disabled.
- `scripts/compile_launcher.ps1`, `launcher/GitHubDesktopPortable.cpp`: actual C++17 compiler blueprint for root PE.
- `scripts/stage.py`: source-built application, icon, data layout, PortableApps metadata, ZIP verification and SHA256 build manifest.
- `scripts/validate_installer.ps1`: independently check installer PE/archive/hash after the shared builder.
- `tests/test_kit.py`: controlled fail-closed source/ZIP tests. These are **static test fixtures, not interactive GUI tests**.

## If the workflow fails

- **Source compatibility rejected:** inspect the first `scripts/patch_source.py` error (identity, OAuth contract, early init, or exact patch anchor). Never bypass it or force a blind replacement. An exact stable version such as 3.6.11 is now supported when source shape matches.
- **npm/Yarn install / native dependency fails:** inspect the failing module and Node toolchain in Actions logs. Preserve full error text, do not skip errors or disable integrity verification.
- **Compilation fails:** check script build/webpack errors and `work/source/.node-version`. Never substitute a mock binary.
- **Installer failure:** ZIP verification may still have succeeded. With `publish=true`, the ZIP is published in a separately labeled `-ziponly` release and the job still fails; `.paf.exe` must not be advertised as successful.
- **GUI/profile issues:** run the acceptance checklist in `docs/WINDOWS-ACCEPTANCE.md` before using this on valuable repositories.

## External primary sources

- Upstream: https://github.com/desktop/desktop and https://github.com/desktop/desktop/releases
- Source paths and Windows data: https://github.com/desktop/desktop/blob/development/docs/installation.md
- PortableApps format: https://portableapps.com/development/portableapps.com_format
- Shared package builder v1.1.0: https://github.com/vhick/Portable-Package-Builder/releases/tag/v1.1.0
- Shared release publisher v1.1.1: https://github.com/vhick/portable-release-publisher/releases/tag/v1.1.1

### License

Builder source is MIT-licensed. GitHub Desktop's upstream source declares MIT, while bundled dependencies/assets can have separate notices. Actual upstream source license is copied into the generated package; inspect dependency licenses and trademark/branding policy before redistribution. This is independent community packaging.

## Browser sign-in acceptance (preserved from user-confirmed b1r6)

1. Close any normally installed GitHub Desktop; do **not** run either copy as Administrator.
2. Preserve your existing `GitHubDesktopPortable/Data` directory, and install the freshly built application ZIP or installer into the same folder.
3. Run **GitHubDesktopPortable.exe** from the root. If prompted, select **YES** for the temporary authentication handler; existing `enabled` consent is reused without a new prompt. The choice is saved in `Data/AuthRedirectConsent.txt`.
4. Select **Sign in to GitHub.com**, complete browser authorization, and accept the browser prompt to open the application. Confirm the account becomes visible inside the **portable** GitHub Desktop.
5. Close the portable app **completely**. The launcher waits for all its job descendants to exit and conditionally restores the previous `HKCU\Software\Classes\x-github-desktop-dev-auth` command. If the previous command was absent, it removes only its own empty keys.
6. To review or turn off consent later, run `Other\Source\Configure-Browser-SignIn.cmd`. This only invokes the compiled root launcher in settings mode. Select **NO** to stop overriding the protocol on subsequent sessions.
7. A recovery or conflict message means the launcher has deliberately left an ambiguous registry state unchanged. Preserve both `Data\TraceGuard\AuthProtocolRecovery.bin` (legacy) and `Data\TraceGuard\AuthDevProtocolRecovery.bin` (current); do not force registry replacements. Inspect `Data\TraceGuard\AuthProtocolStatus.txt` and compare handler ownership before resolving the conflict.

For read-only diagnostics in Windows Command Prompt, use `reg query "HKCU\Software\Classes\x-github-desktop-dev-auth\shell\open\command" /ve` before launch, during the session, and after exit. A missing key before and after is fine. During the opted-in session it should point to the **portable root launcher**, not an installed `GitHubDesktop.exe`. Never paste OAuth callback URLs or authorization codes into bug reports.

**If the browser still won't return to the app:** check Windows browser permission, Default Apps protocol associations, any existing installed instance, and whether browser/portable run at different privilege levels. The GitHub team tracks similar Windows problems in upstream issue #22325. Select NO for temporary registration and use the installed desktop client if your system prohibits this URI callback; do not bypass the Windows UserChoice mechanism.
