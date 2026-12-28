#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a pinned OpenWrt source tree for the MR500, without building or flashing.

Clones OpenWrt at the commit in sources.lock.json, fetches the pinned feeds,
applies the device patches and writes .config from the UPSTREAM seed plus any
optional profiles (profiles/optional/<name>/).
"""
import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess

D = pathlib.Path(__file__).resolve().parents[1]
OPTIONAL = D / 'profiles/optional'


def git(*args, cwd):
    return subprocess.run(['git', *args], cwd=cwd, check=True, text=True,
                          capture_output=True).stdout.strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_lte_files(tree):
    # Windows bind mounts may advertise every source file as world-writable.
    overlay = tree / 'files'
    shutil.copytree(OPTIONAL / 'lte/files', overlay, dirs_exist_ok=True)
    overlay.chmod(0o755)
    for path in overlay.rglob('*'):
        path.chmod(0o755 if path.is_dir() or path.name in ('mr500-lte', 'mr500-leds', 'mr500-scan', 'mr500-uplink', 'reset') else 0o644)


def install_package_patches(tree, profile):
    """Copy hash-checked package patches; refuse if the package source moved."""
    manifest = json.loads((profile / 'package-patches.json').read_text())
    recipe = tree / manifest['package']
    makefile = (recipe / 'Makefile').read_text().splitlines()
    variable = 'PKG_VERSION' if 'source_hash' in manifest else 'PKG_SOURCE_VERSION'
    if variable + ':=' + manifest['source_version'] not in makefile:
        raise SystemExit(f'{profile.name}: {manifest["package"]} is not at {manifest["source_version"]}')
    if 'source_hash' in manifest and 'PKG_HASH:=' + manifest['source_hash'] not in makefile:
        raise SystemExit(f'{profile.name}: unexpected upstream archive')
    target = recipe / 'patches'
    target.mkdir(exist_ok=True)
    for row in manifest['patches']:
        source = profile / 'patches' / row['file']
        if digest(source) != row['sha256']:
            raise SystemExit(f'{profile.name}: patch hash mismatch: {row["file"]}')
        if (target / row['file']).exists():
            raise SystemExit(f'{profile.name}: package patch already present: {row["file"]}')
        shutil.copyfile(source, target / row['file'])
    if 'tree_patch' in manifest:
        source = profile / manifest['tree_patch']['file']
        if digest(source) != manifest['tree_patch']['sha256']:
            raise SystemExit(f'{profile.name}: patch hash mismatch: {source.name}')
        git('apply', str(source), cwd=tree)


def main():
    names = sorted(p.name for p in OPTIONAL.iterdir() if p.is_dir() and p.name != 'lte')
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('output', type=pathlib.Path, help='new directory; the tree is created in OUTPUT/openwrt')
    a.add_argument('--with', dest='profiles', action='append', default=[], choices=names,
                   help='optional profile to include (repeatable)')
    args = a.parse_args()
    lock = json.loads((D / 'sources.lock.json').read_text())
    args.output = args.output.resolve()
    if args.output.exists():
        raise SystemExit('Output must be new; existing files are never overwritten')
    args.output.mkdir(parents=True)
    tree = args.output / 'openwrt'

    git('clone', '--depth', '1', '--branch', lock['base_tag'], lock['source_url'], str(tree), cwd=args.output)
    if git('rev-parse', 'HEAD', cwd=tree) != lock['base_revision']:
        raise SystemExit(f'{lock["base_tag"]} does not resolve to {lock["base_revision"]}')
    if (tree / 'version').read_text().strip() != lock['base_version']:
        raise SystemExit('OpenWrt version file differs from sources.lock.json')

    if (tree / 'version.date').read_text().strip() != lock['epoch'] or (tree / 'feeds.conf.default').read_text() != (D / 'feeds.conf').read_text():
        raise SystemExit('Release date or feed pins differ from the official tag')
    shutil.copyfile(D / 'feeds.conf', tree / 'feeds.conf')
    subprocess.run(['./scripts/feeds', 'update', '-a'], cwd=tree, check=True)
    feeds = {feed: git('rev-parse', 'HEAD', cwd=tree / 'feeds' / feed) for feed in lock['feeds']}
    if feeds != lock['feeds']:
        raise SystemExit(f'Feed revisions differ from sources.lock.json: {feeds}')

    for patch in sorted((D / 'patches/upstream').glob('*.patch')):
        git('apply', str(patch), cwd=tree)

    install_package_patches(tree, D / 'profiles/upstream')
    config = (D / 'profiles/upstream/seed.config').read_text()
    for name in args.profiles:
        profile = OPTIONAL / name
        if (profile / 'package-patches.json').exists():
            install_package_patches(tree, profile)
        config += (profile / 'seed.config').read_text()
    (tree / '.config').write_text(config)
    (tree / 'source-revision.json').write_text(json.dumps(
        {'base_revision': lock['base_revision'], 'feeds': feeds, 'profiles': args.profiles}, indent=2) + '\n')
    print(tree.resolve())
    print('Source/configuration prepared. No compilation, device access or flashing performed.')


if __name__ == '__main__':
    main()
