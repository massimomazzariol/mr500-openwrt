#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Validate and preserve a completed MR500 build before changing the profile."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from validate_image import audit

tree, out = (Path(arg).resolve() for arg in sys.argv[1:])
target = tree / 'bin/targets/ramips/mt7621'
receipt = json.loads((tree/'source-revision.json').read_text())
lock = json.loads((Path(__file__).resolve().parents[1]/'sources.lock.json').read_text())
info = json.loads((target/'profiles.json').read_text())
if (info['version_number'] != lock['base_tag'][1:] or info['version_code'] != lock['base_version']
        or info['linux_kernel']['vermagic'] != lock['kernel_vermagic']
        or receipt['base_revision'] != lock['base_revision'] or receipt['feeds'] != lock['feeds']):
    sys.exit('Release metadata mismatch')
images = info['profiles']['tplink_mr500-v1-eu']['images']
if sorted(i['type'] for i in images) != ['factory','kernel','sysupgrade']:
    sys.exit('Incomplete image set')
manifest, = target.glob('*tplink_mr500-v1-eu.manifest')
packages = {line.split()[0] for line in manifest.read_text().splitlines()}
required = {'htop','libsensors5','watchcat','luci-app-watchcat','sms-tool','iperf3','relayd','luci-proto-relay','umdns','vnstat2','luci-app-https-dns-proxy','luci-theme-footstrap','wpad-mbedtls','luci-app-sqm','luci-app-wifischedule','luci-proto-wireguard','fastfetch'}
if not {'luci-ssl','luci-proto-ncm','comgt-ncm','kmod-mt7615e','kmod-mt7603'} <= packages or 'modemmanager' in packages:
    sys.exit('Incorrect base package set')
enhanced = 'lte' in receipt['profiles']
if (enhanced and not required <= packages) or (not receipt['profiles'] and required & packages):
    sys.exit('Image does not match the requested profile')
unsquash = tree/'staging_dir/host/bin/unsquashfs4'
results = {}
for img in images:
    path = target/img['name']
    result = audit(path, unsquash)
    if result['sha256'] != img['sha256'] or result['bytes'] != img['size']:
        sys.exit('Image differs from profiles.json')
    if enhanced and img['type'] != 'kernel':
        def read(name):
            return subprocess.check_output([unsquash, '-o', str(result['rootfs_physical'] - 0x20000), '-cat', path, name])
        if read('lib/netifd/proto/ncm.sh').count(b'mr500-at.lock') != 2:
            sys.exit('Missing NCM coordination')
        for f in (tree/'files').rglob('*'):
            if f.is_file() and read(str(f.relative_to(tree/'files'))) != f.read_bytes():
                sys.exit('Incorrect overlay content for ' + str(f))
    results[path.name] = result
if len({r['dtb_sha256'] for r in results.values()}) != 1:
    sys.exit('Device trees disagree')
out.mkdir(parents=True)
for path in [manifest, target/'profiles.json', *target.glob('*.buildinfo'), tree/'.config', tree/'source-revision.json']:
    shutil.copyfile(path, out/path.name)
for name in results:
    shutil.copyfile(target/name, out/name)
    if hashlib.sha256((out/name).read_bytes()).hexdigest() != results[name]['sha256']:
        sys.exit('Archive copy mismatch')
(out/'SHA256SUMS').write_text(''.join(f"{r['sha256']}  {name}\n" for name,r in sorted(results.items())))
(out/'validation.json').write_text(json.dumps(results,indent=2)+'\n')
print(out, len(packages), 'packages')
