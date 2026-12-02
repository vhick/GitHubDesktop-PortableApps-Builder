# b1r10 current validation status (2026-12-01)

| Stage | Status | Evidence |
|---|---|---|
| b1r9 Windows dependency installation | USER-RUN LOG INSPECTED / WINDOWS-COMPILED (native dependencies only) | `logs_126119120551.zip`, Step 10, npm install and native compilation succeeded; not an application build |
| b1r9 Webpack production build | FAILED/BLOCKED | V8 heap near 4096 MiB; exit 134 |
| Exact 3.7.1 and 3.6.11 build script | SOURCE-INSPECTED | Both use a 4096 MiB inline heap option |
| b1r10 heap adapter, provenance and lockfile preservation | STATIC-VALIDATED | Offline fixtures for npm and Yarn, 8/16 GiB memory budgets, rejection of drift, repeat guard, build ordering |
| b1r10 Windows memory query and production compilation | NOT YET VERIFIED | Requires hosted Windows run; no Windows PowerShell available here |
| b1r10 launcher, portable application, OAuth, data and recovery | NOT YET VERIFIED | Existing code preserved; 3.7.1 needs Windows runtime testing |
| Official installer v1.1.0 and release publisher v1.1.1 | SOURCE-INSPECTED (b1r9); NOT YET VERIFIED in user build | Steps were not reached in submitted run |

40 offline tests passed. Both workflow YAML files parsed, ZIP integrity and extracted test suite checked. No generated EXE or PAF, no publication. No guarantee the larger heap will be sufficient on all runners. See `RELEASE-NOTES-b1r10.md`. The older status sections below are historical.

---

# b1r9 current validation status (2026-12-01)

| Stage | Status | Evidence |
|---|---|---|
| Working previous baseline | USER-CONFIRMED | b1r7 with upstream 3.6.11; prior b1r6 browser authentication |
| Package builder v1.1.0 exact release and commit | SOURCE-INSPECTED | Tagged action, build.ps1, build-official.ps1, generator and common.ps1 |
| Root HTML / installer config contracts | SOURCE-INSPECTED / STATIC-VALIDATED | Offline fixtures exercise valid body, missing config, invalid existing help/config, nonempty Data and AppID staging |
| npm/Yarn adaptation | STATIC-VALIDATED (retained b1r8) | Offline detector and source fixtures; no hosted 3.7.1 run performed here |
| Windows source and launcher compilation | NOT YET VERIFIED for b1r9 | Requires hosted Windows job |
| Official 3.9.24 source compilation and archive validation | NOT YET VERIFIED | New pinned shared action and independent validator not executed on Windows |
| Installer destination, running-app guard, upgrade/rollback and Data | NOT YET VERIFIED | Requires manual Windows tests in disposable locations |
| Browser OAuth, multiple accounts, credentials, shutdown | NOT YET VERIFIED for 3.7.1 | Previous user confirmations do not establish compatibility of new upstream |
| Release publication | NOT YET VERIFIED | No publication performed in authoring environment |

Local checks: 34 offline Python tests passed. No Windows runner or PowerShell runtime is available here. No generated Windows EXEs or PAF files are included in the builder kit. The official template is used through the shared action; no official distribution approval or signing is claimed. See b1r9 release notes. All subsequent historical status entries refer to older revisions.

---

## b1r7 dynamic stable-release adapter status

- **FILE-INSPECTED:** Submitted run `logs_121437119019.zip` resolved `release-3.6.11` (upstream commit prefix `0102f49a`), then failed at source patch Step 9 before compiling. It reports `No audited patch adapter for 3.6.11; supported upstream version: 3.6.10`.
- **SOURCE-INSPECTED:** `release-3.6.11` upstream source retained the seven source patch anchors, early main-process import, dev OAuth-client switch, and the single-instance protocol handler flow. Official changelog identifies a bundled Git update to 2.56.1.
- **STATIC-VALIDATED:** b1r7 local unit fixtures exercise stable resolver selection (including 3.6.11), exact 3.6.10 and 3.6.11 patch points, conservative future-version compatibility, OAuth drift rejection, and all-or-nothing preflight for an altered notification anchor.
- **NOT YET VERIFIED:** Real hosted Windows 3.6.11 compilation, launcher PE, app GUI, OAuth callback, login persistence, host-state isolation, portable ZIP/installer execution and release publication.
- **USER-CONFIRMED (prior baseline only):** b1r6 source-built portable app and browser sign-in reportedly worked. That evidence does not automatically carry forward to 3.6.11.

---

# Build-stage verification matrix — status at kit authoring

| Stage | Status | Actual evidence available |
| --- | --- | --- |
| Mode selection and upstream 3.6.10 source architecture | SOURCE-INSPECTED | GitHub source and official release documentation |
| Source paths for Electron userData/logs and protocol registration | SOURCE-INSPECTED | `main.ts`, `get-log-path.ts`, `notifications.ts` |
| Shared Package Builder v1.0.0 interface and behavior | SOURCE-INSPECTED | Exact tag `action.yml`, `build.ps1`, `common.ps1`, NSIS source |
| Shared Publisher v1.1.1 interface and release collision protection | SOURCE-INSPECTED | Exact `action.yml`, `publish.py` and release page |
| Offline Python source patch, workflow string and ZIP-negative tests | STATIC-VALIDATED if local unit suite succeeds | `python -m unittest discover -s tests -v` output |
| GitHub-hosted Windows source compilation and native dependency installation | WINDOWS-COMPILED (b1r2 user-run) | Logs `logs_117102594875.zip`: successful Yarn install and Electron packager output |
| Actual Win64 C++ root launcher compilation | FAILED/BLOCKED (b1r2); USER-CONFIRMED (b1r3 base launcher); NOT YET VERIFIED (b1r4 new launcher) | b1r2 logs show CMD quoting error; b1r3 uses Developer PowerShell but has not been built yet |
| Actual GitHub Desktop app launched from root launcher | NOT YET VERIFIED | Requires interactive Windows GUI test |
| Electron profile, Chromium and Git global data containment | NOT YET VERIFIED | Requires runtime file-system monitoring |
| Host credential-store isolation / authentication persistence | NOT YET VERIFIED; known risk | keytar/GCM behavior may be host-bound |
| TraceGuard foreign host-data recovery | NOT IMPLEMENTED / NOT CLAIMED | Early profile redirection used; no host-scavenging logic |
| ShellGuard protocol cleanup | STATIC-VALIDATED (b1r4); WINDOWS-RUNTIME NOT YET VERIFIED | Opt-in, per-user auth scheme journal/conditional restoration; broad automatic source registrations still disabled |
| Notification and browser sign-in success | NOT YET VERIFIED; potential failures | Manual GUI/OS integration testing required |
| Independently validated ready-to-extract PortableApps ZIP | NOT YET VERIFIED | Build script contains tests; no large Windows app bytes created here |
| Shared custom-NSIS installer generation | NOT YET VERIFIED | GitHub Actions must run |
| Installer file PE/embedded integrity | NOT YET VERIFIED | independent checker included, but no compiled installer available |
| Interactive installer upgrade, rollback, relocation | NOT YET VERIFIED | Manual Windows checklist |
| Publisher dry run and final release publication | NOT YET VERIFIED | Workflow invokes pinned publisher; no GitHub Release created |

## Observed failed b1r1 build and b1r2 remedy

- **FAILED/BLOCKED (b1r1 user-run, 2026-11-12):** `yarn install` postinstall TypeScript TS7016 cannot find `glob` declarations, plus TS7006 in callback parameters. No GitHub Desktop EXE/ZIP/installer was produced.
- **SOURCE-INSPECTED:** Upstream 3.6.10 root `package.json` declares `@types/glob` in `devDependencies`, used by `script/post-install.ts`.
- **SOURCE-INSPECTED:** Yarn Classic ignores `devDependencies` when `NODE_ENV=production` unless overridden.
- **STATIC-VALIDATED (b1r2 only):** Dependency install now uses development env plus `--production=false` before switching to production build; regression tests enforce this order.
- **WINDOWS-COMPILED (b1r2 user-run):** Upstream GitHub Desktop source build generated `work/source/dist/GitHubDesktop-win32-x64` with exit code 0. This does not demonstrate launch or portability.
- **FAILED/BLOCKED (b1r2 user-run):** Separate C++ launcher compilation failed before `cl.exe` due to nested CMD quoting and Visual Studio paths with spaces.
- **STATIC-VALIDATED (b1r3):** Launcher compilation now calls supported Visual Studio Developer PowerShell and MSVC directly without temporary batch/cmd quoting; regression tests assert this design.
- **USER-CONFIRMED (b1r3 base launcher); NOT YET VERIFIED (b1r4 new launcher):** Real MSVC launcher output, PortableApps ZIP and installer, interactive runtime.

The kit ZIP itself is a *source builder kit*, not a compiled PortableApps application. Static tests do not prove Windows runtime safety, and an Actions build success will still not prove GUI/OS integration.

## Potential failure causes worth investigating first

- Version drift: current fail-closed adapter accepts only exact 3.6.10; newer stable tags are intentionally not compiled until source review.
- Upstream Node/Electron native modules, Git submodule downloads, bundled Git and package-manager postinstall may be sensitive to CI toolchain changes.
- b1r3 OAuth browser callback **FAILED IN USER TEST**: missing `x-github-desktop-auth` registration. b1r4 adds opt-in session-scoped registration and crash-safe conditional restoration, but has not yet been Windows-tested.
- Windows credential vault and Git Credential Manager may leave host-bound state despite portable profile paths.
- Native notifications depend on Windows shortcut/CLSID infrastructure and are not fully resolved by `app.setAppUserModelId` alone.
- Squirrel update paths are disabled; upgrades are handled by replacement of package-managed files only.

- **STATIC-VALIDATED (b1r4):** 16 offline Python regression tests, package scripts and opt-in registry guard assertions.
- **NOT YET VERIFIED (b1r4):** Actual new Win64 launcher build, isolated Windows HKCU fixture, real browser authentication, multiple-instance and crash recovery, portable ZIP/installer and publisher.
- **USER-CONFIRMED (b1r3):** Existing GitHub Desktop GUI launched successfully, but browser authentication failed as shown in screenshots.

## b1r4 user-reported defects, b1r5 correction

- **USER-OBSERVED (b1r4):** GUI closes but `GitHubDesktopPortable.exe` remains running; OAuth browser screen does not return a signed-in app.
- **FILE-INSPECTED:** user-provided consent contains `enabled`; TraceGuard status says a second portable launcher could not own the authentication mutex; the AGH4 journal is parseable and reports no pre-existing HKCU auth key. Current registry state is unknown.
- **SOURCE-INSPECTED:** b1r4's normal and callback paths wait indefinitely on the job handle, but Windows job objects do not signal on ordinary active-process-zero. b1r5 replaces this with supported job-accounting API and makes callback-only launch one-shot. Duplicate ordinary launches fail closed.
- **STATIC-VALIDATED (b1r5):** `python -m unittest discover -s tests -v` verifies source invariants and new Windows fixture wiring. This does not execute Win32 code on Linux.
- **NOT YET VERIFIED (b1r5):** real Windows compilation, isolated child/grandchild job fixture, full callback delivery to Electron, browser OAuth, credential persistence, installer upgrades and publisher.

## b1r6 upstream OAuth identity correction

- **SOURCE-INSPECTED:** `app/app-info.ts` chooses `__DEV_SECRETS__ = true` for this source build with no injected OAuth client secret. The matching `app/src/main-process/main.ts` auth protocol is `x-github-desktop-dev-auth`, contrary to b1r4/b1r5's `x-github-desktop-auth` handler.
- **STATIC-VALIDATED:** b1r6 guards the compiled webpack main.js against missing dev-auth scheme; its launcher uses independent old/new registry journals and retains the b1r5 lifecycle fixes. Python tests explicitly assert the scheme contract.
- **NOT YET VERIFIED:** hosted Windows compilation of b1r6, actual browser redirect and token exchange, installer upgrade, registry recovery, installed-app coexistence, publisher.

## b1r11
- WINDOWS-COMPILED and ZIP published (b1r10, user-supplied CI log): GitHub Desktop 3.7.1, launcher, verified ZIP.
- FAILED/BLOCKED: official PAF compiler file-open error, likely legacy long path handling.
- STATIC-VALIDATED (b1r11): short isolated output path and payload preflight tests, workflow integration.
- NOT YET VERIFIED: b1r11 Windows installer compilation, publication, installer execution/upgrade and 3.7.1 GUI/authentication.

## b1r12

- USER-CONFIRMED: b1r11 successful official installer packaging for 3.7.1.
- STATIC-VALIDATED: new matching AppID/root, no staging rename, legacy identity rejection, workflow/installer checks and previous regression fixtures.
- NOT YET VERIFIED: Windows compilation, actual new PAF install destination, runtime, upgrade and collision protection at installation. No automatic foreign-package ownership guard is present.

## b1r13

- FAILED/BLOCKED (b1r12 Windows CI, logs_126244095688.zip): 46 of 47 tests passed; the staging identity assertion compared `runneradmin` to `RUNNER~1`. No upstream build or installer ran.
- SOURCE-INSPECTED: prepare_official.prepare resolves the workspace and returns its existing AppID-matched directory. The test now uses Path.samefile() instead of lexical equality.
- STATIC-VALIDATED / LOCAL FIXTURE: same filesystem object under a noncanonical path containing `..`, and rejection of an unrelated existing directory; this is not an actual Windows 8.3 runtime test. Production scripts and launcher unchanged.
- NOT YET VERIFIED: b1r13 Windows self-tests, compilation, official installer destination, interactive profile/authentication and upgrades.
