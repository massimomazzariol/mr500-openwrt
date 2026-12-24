#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Offline checks for the optional package-patch profiles in prepare_source.py."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import prepare_source as ps

PROFILE = ps.OPTIONAL / 'relayd-fixes'


class PackagePatches(unittest.TestCase):
    def test_pinned_packages(self):
        for profile in (ps.D / 'profiles/upstream', ps.OPTIONAL / 'htop-sensors'):
            manifest = json.loads((profile / 'package-patches.json').read_text())
            with tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                recipe = root / manifest['package']
                recipe.mkdir(parents=True)
                makefile = recipe / 'Makefile'
                version = manifest['source_version']
                if 'source_hash' in manifest:
                    makefile.write_text(f'PKG_VERSION:={version}\nPKG_HASH:=wrong\n')
                    with self.assertRaises(SystemExit):
                        ps.install_package_patches(root, profile)
                    makefile.write_text(f'PKG_VERSION:={version}\nPKG_HASH:={manifest["source_hash"]}\n')
                else:
                    makefile.write_text(f'PKG_SOURCE_VERSION:={version}\n')
                ps.install_package_patches(root, profile)
                for patch in manifest['patches']:
                    self.assertEqual(ps.digest(recipe / 'patches' / patch['file']), patch['sha256'])

    def tree(self, version):
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        manifest = json.loads((PROFILE / 'package-patches.json').read_text())
        recipe = tmp / manifest['package']
        recipe.mkdir(parents=True)
        (recipe / 'Makefile').write_text(f'PKG_SOURCE_VERSION:={version}\n')
        (recipe / 'files').mkdir()
        hunk = (PROFILE / 'relay-init.patch').read_text().splitlines()[3:]
        (recipe / 'files/relay.init').write_text(''.join(x[1:] + '\n' for x in hunk if x[0] == ' '))
        return tmp, recipe, manifest

    def test_installs_hash_checked_patches(self):
        tmp, recipe, manifest = self.tree(json.loads((PROFILE / 'package-patches.json').read_text())['source_version'])
        ps.install_package_patches(tmp, PROFILE)
        for row in manifest['patches']:
            self.assertEqual(ps.digest(recipe / 'patches' / row['file']), row['sha256'])
        self.assertIn('ipaddr_network', (recipe / 'files/relay.init').read_text())

    def test_relay_address_follows_network(self):
        added = [x[1:] for x in (PROFILE / 'relay-init.patch').read_text().splitlines()[2:] if x.startswith('+')]
        body = '\n'.join(added).replace('. /lib/functions/network.sh', ':')
        stubs = """config_get() { eval "$1=\\$NETWORK"; }
network_flush_cache() { :; }
network_get_ipaddr() { [ "$2" = wwan ] && [ -n "$CURRENT" ] && eval "$1=\\$CURRENT"; }
start() { local cfg=relay ipaddr="$STATIC"
"""
        for static, network, current, expected in [
                ('', '', '', ''), ('192.0.2.1', '', '192.0.2.9', '192.0.2.1'),
                ('', 'wwan', '192.0.2.9', '192.0.2.9'), ('192.0.2.1', 'wwan', '192.0.2.9', '192.0.2.9'),
                ('192.0.2.1', 'wwan', '', '')]:
            result = subprocess.run(['sh', '-c', stubs + body + '\necho "$ipaddr"; }\nstart'], text=True, check=True,
                                    capture_output=True, env={'STATIC': static, 'NETWORK': network, 'CURRENT': current})
            self.assertEqual(result.stdout.strip(), expected)

    def test_refuses_other_package_version(self):
        tmp, _, _ = self.tree('0000000000000000000000000000000000000000')
        with self.assertRaises(SystemExit):
            ps.install_package_patches(tmp, PROFILE)

    def test_refuses_existing_patch(self):
        tmp, recipe, manifest = self.tree(json.loads((PROFILE / 'package-patches.json').read_text())['source_version'])
        (recipe / 'patches').mkdir()
        (recipe / 'patches' / manifest['patches'][0]['file']).write_text('other')
        with self.assertRaises(SystemExit):
            ps.install_package_patches(tmp, PROFILE)

    def test_lock_matches_feeds_conf(self):
        lock = json.loads((ps.D / 'sources.lock.json').read_text())
        pins = dict(line.split()[1:3] for line in (ps.D / 'feeds.conf').read_text().splitlines() if line.strip())
        self.assertEqual({k: v.split('^')[1] for k, v in pins.items()}, lock['feeds'])


if __name__ == '__main__':
    unittest.main()
