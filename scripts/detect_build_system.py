#!/usr/bin/env python3
"""Detect audited dependency systems from real stable source, not version ranges."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def detect(root):
    root = Path(root)
    manifest = json.loads((root / 'package.json').read_text(encoding='utf-8'))
    scripts = manifest.get('scripts', {})
    if not scripts.get('build:prod') or not scripts.get('postinstall'):
        raise RuntimeError('Missing upstream build:prod or postinstall contract')
    node = (root / '.node-version').read_text(encoding='utf-8').strip()
    if not re.fullmatch(r'v?\d+\.\d+\.\d+', node):
        raise RuntimeError('Unsupported upstream Node version format')
    npm_lock = (root / 'package-lock.json').is_file()
    yarn_lock = (root / 'yarn.lock').is_file()
    if npm_lock == yarn_lock or any((root / f).exists() for f in ('pnpm-lock.yaml', 'bun.lock', 'bun.lockb')):
        raise RuntimeError('Unknown or ambiguous root lockfiles; review upstream build system')
    if npm_lock:
        manager = 'npm'
        primary = [root / 'package-lock.json', root / 'app/package-lock.json']
        if not all(p.is_file() for p in primary):
            raise RuntimeError('Missing root/app npm lockfile')
        if (root / 'app/yarn.lock').exists():
            raise RuntimeError('Conflicting app lockfile')
        for p in primary:
            if json.loads(p.read_text(encoding='utf-8')).get('lockfileVersion') != 3:
                raise RuntimeError(f'Unsupported npm lockfile format: {p}')
        minimum = manifest.get('engines', {}).get('npm', '')
        if not re.fullmatch(r'>=\s*\d+\.\d+\.\d+', minimum):
            raise RuntimeError(f'Unsupported npm engine requirement: {minimum!r}')
        locks = primary + sorted((root / 'vendor').glob('*/package-lock.json'))
        if not scripts['build:prod'].startswith('npm run '):
            raise RuntimeError('Unexpected npm production build script')
    else:
        manager = 'yarn'
        minimum = None
        primary = [root / 'yarn.lock', root / 'app/yarn.lock']
        if not all(p.is_file() for p in primary):
            raise RuntimeError('Missing root/app Yarn lockfile')
        if (root / 'app/package-lock.json').exists():
            raise RuntimeError('Conflicting app lockfile')
        locks = primary + sorted((root / 'vendor').glob('*/yarn.lock'))
        if not any((root / 'vendor').glob('yarn-*.js')):
            raise RuntimeError('Missing upstream vendored Yarn')
    declared = manifest.get('packageManager', '')
    if declared and not declared.startswith(manager + '@'):
        raise RuntimeError('packageManager declaration conflicts with lockfile')
    return {'package_manager': manager, 'node_version': node,
            'npm_engine': minimum, 'lockfiles': {p.relative_to(root).as_posix(): digest(p) for p in locks},
            'cache_dependency_paths': [p.relative_to(root).as_posix() for p in locks]}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--tag', required=True)
    p.add_argument('--commit', required=True)
    a = p.parse_args()
    if not re.fullmatch(r'release-\d+\.\d+\.\d+', a.tag) or not re.fullmatch(r'[0-9a-f]{40}', a.commit):
        raise RuntimeError('Invalid source identity')
    meta = detect(a.source)
    meta.update(tag=a.tag, commit=a.commit)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(meta, indent=2))
