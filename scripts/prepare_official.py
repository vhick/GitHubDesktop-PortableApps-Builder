#!/usr/bin/env python3
"""Prepare disposable, verified staging for the shared official installer engine.
Never operate on an installed application or a user Data folder.
"""
import configparser
from pathlib import Path
import argparse
from stage import APP_ID, FOLDER, walk_no_links, prepare_package_docs



def prepare(workspace):
    workspace = Path(workspace).resolve(strict=True)
    source = workspace / FOLDER
    target = workspace / APP_ID
    if not source.is_dir() or target.exists():
        raise RuntimeError('Expected fresh disposable staging, without an existing official staging folder')
    walk_no_links(source)
    ini = source / 'App/AppInfo/appinfo.ini'
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(ini, encoding='utf-8-sig')
    if cfg.get('Details', 'AppID') != APP_ID or cfg.get('Control', 'Start') != 'GitHubDesktopPortable.exe':
        raise RuntimeError('Unexpected application identity')
    data = source / 'Data'
    if data.exists() and any(not p.is_dir() for p in data.rglob('*')):
        raise RuntimeError('Refusing to include any actual user Data in installer staging')
    # New ZIPs already contain validated help/config. For legacy release ZIPs,
    # add only missing files in the disposable extracted stage. Original ZIP stays unchanged.
    prepare_package_docs(source)
    # Preserve historical ZIP folder and AppID. Name the disposable source folder
    # after AppID for official installer filename/destination consistency.
    source.rename(target)
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', type=Path, default=Path('work'))
    args = parser.parse_args()
    print(f'Official installer input: {prepare(args.workspace)}')
