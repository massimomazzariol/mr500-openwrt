# Prepare and build UPSTREAM

Both UPSTREAM and ENHANCED include the hash-checked MT7663 temperature and VHT width patches in `profiles/upstream`. The separate package recipe patch increments only `kmod-mt7615-common` to r5. For this release, check the image manifest for `kmod-mt7615-common - 6.12.122.2026.03.19~39c960c3-r5`. Other mt76 packages stay at r4.

The source base is OpenWrt v25.12.7. `sources.lock.json` pins the OpenWrt commit, the feed commits, the relayd and firmware-utils versions and `SOURCE_DATE_EPOCH` (the release `version.date`).

```sh
python3 scripts/prepare_source.py /absolute/new-build
python3 scripts/build.py --tree /absolute/new-build/openwrt --preflight-only
python3 scripts/build.py --tree /absolute/new-build/openwrt --jobs 2
```

The UPSTREAM seed includes LuCI with HTTPS, as in official release images. Add optional profiles with `--with`, once per profile:

```sh
python3 scripts/prepare_source.py /absolute/new-build --with relayd-fixes
```

Preparation clones OpenWrt at tag `v25.12.7` and checks that it resolves to the locked commit and version. It fetches the feeds pinned in `feeds.conf` and checks every feed commit. It applies `patches/upstream/*.patch`, then writes `.config` from `profiles/upstream/seed.config` plus the `seed.config` of each selected profile. A profile with `package-patches.json` copies hash-checked patches into that package, and stops if the package source version differs from the one the patches were written for. The output directory must be new. Nothing is compiled, and no device is accessed.

`build.py` runs `make defconfig`, so the resolved configuration is generated on the build host. `python3 scripts/test_prepare_source.py` and `python3 scripts/test_board_files.py` run the offline profile and board-file checks. Physical checks are listed in [HARDWARE-CHECKLIST.md](HARDWARE-CHECKLIST.md).

Host requirements: Linux x86-64, GNU build tools, GCC/G++, GNU make, Perl, Python 3.12 or newer, Git, patch/quilt, pkgconf, flex/bison, ncurses development files, zstd/xz/bzip2, OpenSSL development files and usual OpenWrt build prerequisites. Budget at least 16 GiB of build space plus source storage and several GiB RAM. Clone this repository on Linux, or with `core.autocrlf=false`: `.gitattributes` keeps patches byte-exact, but older clones may still hold CRLF copies.

Package-signing private keys are not part of this repository and must be generated independently. Signing keys and host/tool versions can change rebuilt bytes.

## ENHANCED

The kernel seed sets builder and buildhost to keep host identifiers out of the version string. The 25.12.7 feed index reports recursive Kconfig dependencies for unselected dnsdist variants, luci-app-weechat, knot-resolver, snort3 and openappid. The build checks every requested seed assignment after defconfig. Investigate these feed diagnostics before enabling any affected package.

The upstream base is the [stable release](https://github.com/openwrt/openwrt/tree/v25.12.7). RC1 is our port revision. Start with the unextended UPSTREAM build above. Archive its three images before generating ENHANCED in the same Linux tree. The tree must contain patch 005. Prepare a new one if it is older. Both profiles use identical file names.

```sh
tree=/absolute/new-build/openwrt
python3 scripts/archive_profile.py "$tree" /absolute/releases/UPSTREAM
python3 scripts/test_lte.py
python3 scripts/enhance.py "$tree"
python3 scripts/build.py --tree "$tree" --jobs 10
python3 scripts/archive_profile.py "$tree" /absolute/releases/ENHANCED
```

The archive paths must be new. The conversion saves .config.upstream and changes the NCM recipe, package patches, root overlay and source receipt. Run it once on a dedicated UPSTREAM tree. A saved .config alone cannot revert the recipe changes. For an incremental ENHANCED rebuild after editing the overlay, update the tree overlay using copy_lte_files from prepare_source.py before building. Do not apply a clean target between profiles.

Installed htop uses libsensors when initialization succeeds and direct hwmon otherwise. The 15 standalone APKs correspond to the 14 manifest additions plus the modified comgt-ncm. Collect them from bin/packages/mipsel_24kc and bin/targets/ramips/mt7621/packages. Use the same build key to sign the index with apk mkndx. Keep the key private. The LTE overlay is part of the firmware and is not installed by adding APKs alone.

Keep the working tree, dl, staging_dir and build_dir together on native Linux storage. Reuse unchanged builds incrementally. Share only hash-verified downloads between revisions. Save the resolved configuration, package manifest, version, feeds, source patches, corresponding source, license notices, public keys and SHA256SUMS before changing profile. Keep one current work tree per active ABI. Retire temporary duplicates only after matching the archived digest. Never prune signing keys, calibration backups or hardware-tested artifacts.

## First release (OpenWrt main snapshot)

The `experimental-upstream-20261009` images were built on OpenWrt `main` at `bb6df54d9d` (`r36880`). To restore that exact source from its corresponding-source bundle, check out the `archive/snapshot-r36880` branch and follow its `docs/BUILD.md`. The checksums of those images remain in this branch:

```sh
sha256sum -c releases/upstream-20261009/SHA256SUMS
python3 scripts/test_validator.py path/to/openwrt-ramips-mt7621-tplink_mr500-v1-eu-squashfs-factory.bin
python3 scripts/validate_image.py path/to/image.bin --unsquashfs /path/to/unsquashfs
```

Run the checksum command in the image asset directory, using the repository manifest's absolute path if needed. None of these commands writes hardware.
