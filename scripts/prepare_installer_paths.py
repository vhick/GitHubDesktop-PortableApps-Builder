#!/usr/bin/env python3
"""Keep the pinned v1.1.0 official NSIS compiler's isolated stage short.

The shared action places its isolated copy under output-dir/_upb_work/
official/isolated-source/<AppID>. Do not change payload paths or vendor code.
"""
import argparse
import ntpath
import os
from pathlib import Path
import tempfile
from stage import APP_ID, walk_no_links

# Conservative legacy Windows limit (259 visible UTF-16 code units + NUL).
MAX_VISIBLE = 259
ISOLATED_SUFFIX = r"_upb_work\official\isolated-source"
KNOWN_RESOURCE = r"App\GitHubDesktop\resources\app\copilot\builtin-skills\customize-cloud-agent\SKILL.md"


def units(value):
    return len(str(value).encode("utf-16-le")) // 2


def projected_paths(output, relative):
    stage = ntpath.join(str(output), ISOLATED_SUFFIX, APP_ID)
    relative = str(relative).replace("/", "\\")
    return (
        ntpath.join(stage, relative),
        ntpath.join(stage, r"Other\Source\..\..", relative),
    )


def inspect_payload(source, output):
    source = Path(source).resolve(strict=True)
    if source.name != APP_ID or not source.is_dir():
        raise RuntimeError("Unexpected official source folder")
    walk_no_links(source)
    longest = (0, "")
    count = 0
    for item in source.rglob("*"):
        rel = item.relative_to(source)
        # v1.1.0 explicitly excludes the root Data directory.
        if rel.parts[0].casefold() == "data":
            continue
        if item.is_file():
            with item.open("rb") as stream:
                stream.read(1)  # fail early on inaccessible files
            count += 1
        elif not item.is_dir():
            raise RuntimeError(f"Unexpected payload entry: {rel}")
        # Count both normalized and conservative unnormalized NSIS input paths.
        for path in (str(item), *projected_paths(output, rel.as_posix())):
            length = units(path)
            if length > longest[0]:
                longest = (length, path)
    if not count:
        raise RuntimeError("Empty installer source")
    print(f"NSIS_PATH_PREFLIGHT: {count} readable files; longest projected/source path "
          f"{longest[0]} UTF-16 units: {longest[1]}")
    if longest[0] > MAX_VISIBLE:
        raise RuntimeError("NSIS_PATH_TOO_LONG: shorten the runner staging root; do not remove application files")
    resource = source.joinpath(*KNOWN_RESOURCE.split("\\"))
    print(f"Previously failing Copilot resource present: {resource.is_file()}")
    return longest


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--github-output", type=Path, required=True)
    args = p.parse_args()
    runner_temp = os.environ.get("RUNNER_TEMP")
    if not runner_temp:
        raise RuntimeError("RUNNER_TEMP missing; this script requires a hosted runner")
    temp = Path(runner_temp).resolve(strict=True)
    # New exclusive directory per invocation, not a reusable shared path.
    output = Path(tempfile.mkdtemp(prefix="paf-", dir=temp))
    print(f"SHORT_OFFICIAL_OUTPUT: {output}")
    inspect_payload(args.source, output)
    with args.github_output.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"output_dir={output}\n")


if __name__ == "__main__":
    main()
