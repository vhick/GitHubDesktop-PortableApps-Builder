# b1r10 — adaptive Webpack build heap

## Observed failure

User-submitted GitHub Actions log `logs_126119120551.zip`, 2026-12-01, resolves `release-3.7.1` at `534cde998b8afb4f3b829e1ec6d6dbb27f360f4e`, detects npm and Node 24.22.2, and successfully completes locked dependency installation and native dependency builds. Step 10 runs the upstream production Webpack command with `NODE_OPTIONS='--max_old_space_size=4096'`. V8 runs out of heap near 4 GiB and the source build exits 134. The official installer and publisher are not reached. The logs do not establish total runner RAM or repository visibility. Other npm warnings are nonfatal in this run; they may need review if a future build changes npm behavior.

## Correction

- `scripts/configure_build_heap.py` verifies the exact upstream `scripts.compile:prod` command (audited against 3.7.1 and 3.6.11), replacing only the numeric heap ceiling in the root package.json. It refuses changed commands, ambiguous properties, incompatible existing upstream heap demands, insufficient RAM, and repeat/conflicting patches. No lockfiles or dependencies are modified.
- `scripts/build_source.ps1` uses `Get-CimInstance Win32_OperatingSystem` to read visible/free physical memory after dependency installation. The ceiling is 75% of visible RAM rounded down to 256 MiB, capped at 10240 MiB; refuse budgets below 5120 MiB. An 8192 MiB runner yields 6144 MiB; an 8191 MiB runner yields 5888 MiB. A 16384 MiB runner yields 10240 MiB. Warn if free memory is below the selected ceiling plus 512 MiB. The heap ceiling is not a reservation; other processes, native allocations, and the OS still use memory. No fixed 8/12 GiB assumption, changes to pagefile, paid runner, memory security settings or automatic retry.
- Preserve npm/Yarn original upstream build invocation. Setting global NODE_OPTIONS alone is insufficient because cross-env sets its own value in compile:prod. The adapter runs after locked installation and before production build. It adds before/after package.json hashes and memory budget to source-patch-manifest.json and source-identity.json. These files are already included in the package; lockfile checks run again before and after compile.
- Both shared action pins and official engine, launcher, source portability patcher, dependency detector, stage and installer validators are unchanged. The packaging-only workflow is unchanged; it cannot fix this source build failure. Full source-build workflow default revision becomes r10.

## Retry

Extract b1r10 into the existing builder repository, replacing files (including .github). Commit/push, run the full build with upstream_version=3.7.1, package_revision=r10, publish=true. Look for `Runner RAM: ... Webpack heap: 4096 -> ... MiB` before the production command, and check that the command prints the new heap value. If another heap failure happens, inspect this line, the GC statistics, and whether the runner is public (16 GiB standard) or private (8 GiB standard). Do not change repo visibility just for memory; review lower-memory compilation or an authorized runner instead. No validated application ZIP exists from the failed b1r9 run. Preserve Data on any later install/upgrade.

## Evidence

40 local offline tests, including 6 new heap-adapter tests. They validate selection, exact npm/Yarn command replacement, lockfile and provenance integrity, fail-closed behavior and script order. Windows CIM/PowerShell, full production compilation, actual launcher, installer compilation, runtime and publication are not tested here. User-confirmed fallback remains b1r7/3.6.11.

## Sources

- https://github.com/desktop/desktop/blob/release-3.7.1/package.json
- https://github.com/desktop/desktop/blob/release-3.6.11/package.json
- https://nodejs.org/api/cli.html#--max-old-space-sizesize-in-mib
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
