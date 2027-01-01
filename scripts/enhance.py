#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extend a prepared, archived UPSTREAM tree in place, keeping dl and staging_dir."""
import json
import pathlib
import shutil
import sys
from prepare_source import D, OPTIONAL, copy_lte_files, digest, git, install_package_patches

tree = pathlib.Path(sys.argv[1]).resolve()
lock = json.loads((D / 'sources.lock.json').read_text())
receipt = tree / 'source-revision.json'
state = json.loads(receipt.read_text())
if state['profiles'] or state['base_revision'] != lock['base_revision'] or git('rev-parse', 'HEAD', cwd=tree) != lock['base_revision']:
    sys.exit('Expected an unextended UPSTREAM tree at the locked revision')
for name, ref in lock['feeds'].items():
    if git('rev-parse', 'HEAD', cwd=tree/'feeds'/name) != ref:
        sys.exit(f'Unexpected revision of {name}')
for row in json.loads((D/'profiles/upstream/package-patches.json').read_text())['patches']:
    if digest(tree/'package/kernel/mt76/patches'/row['file']) != row['sha256']:
        sys.exit('Unexpected mt76 backport')
profiles = ['htop-sensors', 'relayd-fixes', 'diagnostics', 'lte']
lte = OPTIONAL/'lte'
if (tree/'files').exists() or (tree/'.config.upstream').exists():
    sys.exit('Refusing to overwrite an existing overlay or saved configuration')
guard = tree/'package/mwan3-wifi-guard'
git('clone', '--quiet', lock['mwan3_wifi_guard']['url'], str(guard), cwd=tree)
git('checkout', '--quiet', lock['mwan3_wifi_guard']['revision'], cwd=guard)
patches = [str(lte/'ncm.patch'), str(lte/'fastfetch.patch')]
git('apply', '--check', *patches, cwd=tree)
config = (D/'profiles/upstream/seed.config').read_text()
for name in profiles:
    profile = OPTIONAL/name
    if (profile/'package-patches.json').exists():
        install_package_patches(tree, profile)
    config += '\n' + (profile/'seed.config').read_text()
git('apply', *patches, cwd=tree)
copy_lte_files(tree)
# A second build in the same folder adds every CA certificate again, with _2 in its name.
for old in tree.glob('build_dir/target-*/ca-certificates-*'):
    shutil.rmtree(old)
shutil.copyfile(tree/'.config', tree/'.config.upstream')
(tree/'.config').write_text(config)
state['profiles'] = profiles
receipt.write_text(json.dumps(state, indent=2) + '\n')
