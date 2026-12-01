#!/usr/bin/env python3
"""Adapt only the audited upstream compile:prod heap limit on a disposable checkout."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re

# Both release-3.6.11 (Yarn) and release-3.7.1 (npm) use this command.
COMMAND = re.compile(
    r"cross-env NODE_ENV=production TS_NODE_PROJECT=script/tsconfig\.json "
    r"NODE_OPTIONS='--max[-_]old[-_]space[-_]size=(?P<heap>[0-9]+)' "
    r"webpack --config app/webpack\.production\.ts"
)

def select_heap(total_mib: int) -> int:
    # Reserve at least a quarter of physical RAM for Windows, non-heap memory,
    # npm/Yarn and compiler workers. This is a ceiling, not a reservation or
    # guarantee of available memory. Cap at 10 GiB for standard hosted builds.
    if total_mib <= 0:
        raise RuntimeError('Cannot determine runner physical memory')
    heap = min(10240, (total_mib * 3 // 4) // 256 * 256)
    if heap < 5120:
        raise RuntimeError(f'Runner RAM insufficient for increased Webpack heap: {total_mib} MiB visible; use a supported Windows runner')
    return heap


def configure(source: Path, manifest: Path, total_mib: int, free_mib: int) -> dict:
    budget = select_heap(total_mib)
    if not 0 <= free_mib <= total_mib:
        raise RuntimeError('Invalid runner free-memory reading')
    path = source / 'package.json'
    before = path.read_bytes()
    text = before.decode('utf-8')
    package = json.loads(text)
    old = package.get('scripts', {}).get('compile:prod')
    match = COMMAND.fullmatch(old) if isinstance(old, str) else None
    if not match:
        raise RuntimeError('Upstream compile:prod command changed: review Webpack heap adapter before building')
    upstream_heap = int(match['heap'])
    if upstream_heap > budget:
        raise RuntimeError(f'Upstream requires {upstream_heap} MiB heap, above runner budget {budget} MiB; review runner capacity')
    new = old[:match.start('heap')] + str(budget) + old[match.end('heap'):]
    # Preserve other scripts, JSON formatting and newlines. Refuse ambiguous matches.
    token = json.dumps(old, ensure_ascii=False)
    pattern = re.compile(r'("compile:prod"\s*:\s*)' + re.escape(token))
    hits = list(pattern.finditer(text))
    if len(hits) != 1:
        raise RuntimeError('Expected exactly one audited compile:prod JSON property')
    hit = hits[0]
    updated = text[:hit.start()] + hit.group(1) + json.dumps(new, ensure_ascii=False) + text[hit.end():]
    expected = json.loads(text)
    expected['scripts']['compile:prod'] = new
    if json.loads(updated) != expected:
        raise RuntimeError('Unexpected package.json change')
    previous = json.loads(manifest.read_text(encoding='utf-8-sig'))
    if not isinstance(previous, list) or any(not isinstance(item, dict) for item in previous):
        raise RuntimeError('Invalid source patch manifest')
    if any(item.get('file') == 'package.json' for item in previous):
        raise RuntimeError('Heap adapter already applied or conflicting root package.json patch')
    after = updated.encode('utf-8')
    record = {
        'file': 'package.json', 'kind': 'build-only-webpack-heap',
        'before_file_sha256': hashlib.sha256(before).hexdigest(),
        'after_file_sha256': hashlib.sha256(after).hexdigest(),
        'upstream_heap_mib': upstream_heap, 'selected_heap_mib': budget,
        'runner_visible_ram_mib': total_mib, 'runner_free_ram_mib': free_mib,
        'compile_prod_before': old, 'compile_prod_after': new,
    }
    path.write_bytes(after)
    manifest.write_text(json.dumps(previous + [record], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return record


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--total-mib', type=int, required=True)
    p.add_argument('--free-mib', type=int, required=True)
    a = p.parse_args()
    print(json.dumps(configure(a.source, a.manifest, a.total_mib, a.free_mib)))
