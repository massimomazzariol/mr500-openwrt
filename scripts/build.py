#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a source tree prepared by prepare_source.py (UPSTREAM plus any selected optional profiles)."""
import argparse,json,pathlib,subprocess,os
D=pathlib.Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--tree',type=pathlib.Path,required=True);a.add_argument('--jobs',type=int,default=2);a.add_argument('--preflight-only',action='store_true');args=a.parse_args();tree=args.tree.resolve()
lock=json.loads((D/'sources.lock.json').read_text());restored=json.loads((tree/'source-revision.json').read_text());assert restored['base_revision']==lock['base_revision'] and restored['feeds']==lock['feeds']
assert (tree/'.config').is_file() and (tree/'target/linux/ramips/dts/mt7621_tplink_mr500-v1-eu.dts').is_file()
print('Prepared pinned UPSTREAM source/configuration found; review host requirements in docs/BUILD.md')
if not args.preflight_only:
 env=dict(os.environ,SOURCE_DATE_EPOCH=lock['epoch'],TZ='UTC',LC_ALL='C')
 seed = (tree/'.config').read_bytes()
 for cmd in [['./scripts/feeds','update','-i'],['./scripts/feeds','install','-a']]:
  subprocess.run(cmd,cwd=tree,env=env,check=True)
 # Feed indexing can resolve .config before the LuCI packages are visible.
 (tree/'.config').write_bytes(seed)
 subprocess.run(['make','defconfig'],cwd=tree,env=env,check=True)
 resolved = set((tree/'.config').read_text().splitlines())
 for profile in ['upstream', *['optional/' + name for name in restored['profiles']]]:
  for line in (D/'profiles'/profile/'seed.config').read_text().splitlines():
   if line.startswith('CONFIG_') and line not in resolved:
    raise SystemExit('Missing configuration: ' + line)
 # Host tools and toolchain first: on a new tree a parallel build of everything can race on their folders.
 for goal in [['tools/install'],['toolchain/install'],[]]:
  subprocess.run(['make',f'-j{args.jobs}','V=s',*goal],cwd=tree,env=env,check=True)
 for suffix in ['initramfs-kernel','squashfs-factory','squashfs-sysupgrade']:
  p, = (tree/'bin/targets/ramips/mt7621').glob(f'*tplink_mr500-v1-eu-{suffix}.bin')
  subprocess.run(['python3',str(D/'scripts/validate_image.py'),str(p),'--unsquashfs',str(tree/'staging_dir/host/bin/unsquashfs4')],check=True)
