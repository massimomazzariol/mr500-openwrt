# Release notes

## 25.12.7 RC1 · 2026-12-21

Local UPSTREAM build completed on Ubuntu 24.04 with GCC 14.3.0 and musl. [Validation](releases/25.12.7-rc1/validation.json) covers the 8,174,785-byte initramfs, 16,252,928-byte factory and 8,389,209-byte sysupgrade. The 7.5 MiB overlay estimate is before JFFS2 overhead. All three images share the same DTB. Four malformed fixtures were rejected. No hardware testing on this version.

The [optional feed](releases/25.12.7-rc1/ENHANCED-SHA256SUMS) contains nine APKs including dependencies. Its signed repository index was checked with the build public key. An offline install into an extracted root with scripts disabled succeeded. Individual APK files are not separately signed. Keep the feed isolated from other builds because patched package names and versions match the base recipes.

Source candidate for review. No hardware qualification or publication. [OpenWrt changes](https://github.com/openwrt/openwrt/compare/v25.12.6...v25.12.7) include Linux 6.12.122, wireless association changes and a separate mt7915 fix. Updated firmware-utils and four feeds. Video, mt76 and relayd source pins remain unchanged. The two device patches still apply. The MT7663 correction is carried separately. The build now rejects missing seed options and missing images.

## 25.12.6 · hardware trial 2026-12-20

Linux 6.12.112, r33311-981c978eff. The initramfs and sysupgrade images passed limited tests. Factory remains untested. See the [checklist](docs/HARDWARE-CHECKLIST.md) and [checksums](releases/25.12.6/SHA256SUMS).

The October r36880 snapshot remains historical. Its metadata and license evidence apply only to that release.
