# Sysupgrade review, 2026-12-21

These results apply to the MR500 EU V1 sysupgrades identified by [full hashes and partition tuples](comparison.json). RC1 is the port revision on stable v25.12.7.

| Image | Revision | Linux | uImage bytes | SquashFS bytes used | Total bytes |
|---|---|---|---:|---:|---:|
| Tested 25.12.6 | r33311-981c978eff | 6.12.112 | 3430975 | 4884474 | 8389209 |
| UPSTREAM | r33553-be3d18fc70 | 6.12.122 | 3447514 | 4908414 | 8389209 |
| ENHANCED | r33553-be3d18fc70 | 6.12.122 | 3447514 | 5244660 | 8782425 |

The first two images have the same aligned end and SquashFS offset (3473408). Padding absorbs the growth of both components. The decompressed Linux banner matches the installed modules directory. The kernel SHA256 and used SquashFS SHA256 both change across releases. The two RC1 kernels match. The root filesystem release agrees with fwtool metadata.

## Upgrade from the tested baseline

All three DTBs match byte for byte. Only the 16252928-byte firmware region from 0x020000 up to but excluding 0xfa0000 is intended for upgrade. U-Boot, dualconfig, ispconfig, romfile, config, filler and radio retain their boundaries and protections. Neither target needs a layout migration.

The [six validation results](gates.json) use the extracted 25.12.6 validator, platform, common and fwtool shell code with MIPS BusyBox, fwtool, jshn and UCI under QEMU user emulation. Filesystem paths were redirected and board name and system UCI were supplied as fixtures. FORCE and IGNORE_MINOR_COMPAT were zero. Both targets passed with tplink,mr500-v1-eu and compatibility 2.0 for SAVE_CONFIG 0 and 1. Both rejected a 1.0 fixture with retention. The signature flag reflects optional baseline policy without ucert. It does not authenticate these local binaries.

No flash writes, live UCI inspection or boot tests were performed. Before upgrading, back up configuration, check the board and verify the selected hash after copying. Run `uci -q get 'system.@system[0].compat_version'` and `sysupgrade -T /tmp/<selected-sysupgrade.bin>` on the device at test time using the actual filename. Stop on a missing or unexpected version, rejection or force prompt. Retained settings can override [ENHANCED defaults](../../docs/ENHANCED.md). Acceptance does not test migration or available RAM.

## UPSTREAM to ENHANCED

The [UPSTREAM manifest](installed-packages.manifest) and [ENHANCED manifest](enhanced/installed-packages.manifest) agree with their respective installed APK databases. All 171 common names retain their versions. There are no removals or version changes. The 14 additions bring the total to 185.

| Added package | Version |
|---|---|
| htop | 3.5.3-r1 |
| iperf3 | 3.22-r1 |
| libatomic1 | 14.3.0-r5 |
| libiperf3 | 3.22-r1 |
| libncurses6 | 6.4-r3 |
| libsensors5 | 3.6.2-r6 |
| libsysfs2 | 2.1.0-r4 |
| luci-app-watchcat | 26.351.65177~4574ce5 |
| luci-proto-relay | 26.351.65177~4574ce5 |
| relayd | 2025.10.04~708a76fa-r1 |
| sms-tool | 2025.08.23~491ffdb0-r1 |
| sysfsutils | 2.1.0-r4 |
| terminfo | 6.4-r3 |
| watchcat | 1-r25 |

Two common APK identities differ despite equal versions. `comgt-ncm 0.32-r37` adds [locking](../../docs/ENHANCED.md) to ncm.sh. For `luci-base 26.351.65177~4574ce5` only the installed database checksum field differs. Common package scripts match by content after normalizing APK identifiers. A stock package replacement can discard local changes.

The [filesystem comparison](files.json) covers regular file bytes, symlink targets and modes. It found 86 additions, no removals and five changes. The NCM script and the board LED hotplug handler change behavior. The remaining three are APK world, installed records and the scripts archive. The hotplug override comes from the firmware overlay. The [package inventory](packages.json) records ENHANCED installed sizes, recipe origins, source names and APK license labels. See the [license review](../../docs/LICENSING.md) for exceptions.
