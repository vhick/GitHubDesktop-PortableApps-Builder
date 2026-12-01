#!/usr/bin/env python3
"""Prepare disposable, verified staging for the shared official installer engine.
Never operate on an installed application or a user Data folder.
"""
import configparser
from pathlib import Path
import argparse
from stage import APP_ID, FOLDER, walk_no_links, prepare_package_docs, validate_app_identity



def prepare(workspace):
    workspace = Path(workspace).resolve(strict=True)
    source = workspace / FOLDER
    if not source.is_dir() or source.name != APP_ID:
        raise RuntimeError('Expected disposable AppID-matched staging folder')
    walk_no_links(source)
    ini = source / 'App/AppInfo/appinfo.ini'
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(ini, encoding='utf-8-sig')
    validate_app_identity(cfg)
    data = source / 'Data'
    if data.exists() and any(not p.is_dir() for p in data.rglob('*')):
        raise RuntimeError('Refusing to include any actual user Data in installer staging')
    # New ZIPs already contain validated help/config. Add missing files only
    # in disposable current-identity staging. Original ZIP stays unchanged.
    prepare_package_docs(source)
    # The ZIP root and AppID now match; no rename or second staging folder.
    return source


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', type=Path, default=Path('work'))
    args = parser.parse_args()
    print(f'Official installer input: {prepare(args.workspace)}')
