# Licensing and binary publication audit

## Stable 25.12.7 base, experimental MR500 RC1, 2026-12-21

The [package inventory](../releases/25.12.7-rc1/packages.json) covers all 171 UPSTREAM packages and the 14 additions. An empty source field denotes a core or feed recipe with in-tree inputs. APK labels are preserved for traceability. The source files and their notices govern redistribution. [Contributors and patch origins](CREDITS-AND-PROVENANCE.md) and [LTE references](ENHANCED.md) distinguish code from design references.

- Preserve GPL and LGPL source, license texts, patches, configuration and build scripts for the shipped versions, including Linux, BusyBox, comgt-ncm, htop, relayd and Watchcat. Preserve the ability to replace LGPL libraries. sysfsutils commands use GPLv2 and libsysfs uses LGPLv2.1. lm-sensors includes GPL utilities and LGPL library code.
- The libc runtime comes from musl under MIT terms despite the toolchain package label. libgcc and libatomic use the GCC Runtime Library Exception 3.1 with GPLv3. Keep COPYING.RUNTIME. Retain the source notices for Mbed TLS, the MPL certificate data, Apache components including LuCI and sms-tool, and BSD, ISC, MIT and Zlib components. Include the LuCI NOTICE.
- This product includes software developed by Computing Services at Carnegie Mellon University (http://www.cmu.edu/computing/). Preserve PPP COPYING and associated license files.
- The [four MediaTek firmware files](../releases/25.12.7-rc1/firmware-hashes.json) match the mt76 source archive in both sysupgrades. Preserve the original binaries and distribute the complete Ralink/MediaTek firmware/LICENSE with its disclaimer, restrictions and non-endorsement terms. The APK driver label cannot replace these terms.

Local staging includes the pinned core and five feeds, 116 download archives including all 55 referenced package sources, checksums, and a notices companion. Sixteen archives without a separate notice detected by filename are included intact in the companion to preserve inline notices. Two unrelated Broadcom downloads are excluded. Ship the kit with the exact patches, profiles, checksums and build records alongside these materials. Keep the historical standalone diagnostic outside the RC1 binary set. This inventory covers the two firmware profiles. Final asset selection, source delivery and publication approval remain pending.

## Historical snapshot 20261009 only

The frozen firmware is an aggregate of separately licensed OpenWrt/Linux components, not a single work covered solely by this repository's LICENSE. Root LICENSE applies to project-owned scripts/documentation; file-specific upstream terms remain authoritative.

The publication audit of the first release (OpenWrt main snapshot, `20261009`) inventories **131 UPSTREAM packages** and resolves their build recipes and source archives. Linux/kernel modules, BusyBox and other GPL components have corresponding source, modifications and build configuration supplied through the release's source bundle and this repository. LGPL components (including ubus/uci) have original source/license terms and build recipes; the source permits rebuilding and replacing libraries. musl uses MIT terms; libgcc is supplied under GPLv3 with the GCC Runtime Library Exception 3.1. Mbed TLS offers Apache-2.0 OR GPL-2.0-or-later; original dual-license notices remain supplied. Other BSD/ISC/MIT/Zlib notices remain in their source archives and binary license companion.

The MediaTek Wi-Fi firmware has **separate non-open-source binary redistribution terms**. Its license permits unmodified binary redistribution with copyright/disclaimer, non-endorsement and other conditions. Each installed blob in the frozen image was compared byte for byte with the licensed original mt76 archive. The complete unchanged MediaTek notice accompanies the binary assets in `LICENSE-NOTICES.tar.gz`; it is not relabeled GPL or modified. No claim of unrestricted reverse-engineering permission is made for these blobs.

PPP's required acknowledgment is retained: This product includes software developed by Computing Services at Carnegie Mellon University (http://www.cmu.edu/computing/). PPP's original COPYING and BSD/GPL license files accompany the release. Other package acknowledgments/notices remain supplied as well.

The historical release included the following assets at its release location.

- `mr500-corresponding-source-20261009.tar.gz`: exact core/feed source snapshots and 107 original source archives, with original copyright/license files. Restricted, unrelated Broadcom archives are excluded.
- `LICENSE-NOTICES.tar.gz`: unchanged attribution/license texts, including the MediaTek firmware notice and PPP acknowledgment.
- `BUILD-METADATA-upstream-20261009.tar.gz`: full resolved configuration, package manifest, pinned revisions, image hashes, source inventory and notices-verification receipt.
- `SHA256SUMS`, `SOURCES-SHA256SUMS` and `RELEASE-SHA256SUMS`.

The shared device/formatter changes are the two repository patches. Binary/source links, source preparation and build scripts are in README and docs/BUILD.md; corresponding source is actually delivered, rather than relying solely on an upstream URL or disclaimer. All original license/attribution/modification notices remain applicable. The diagnostic's original source and musl/GCC runtime sources are also supplied.

No OEM TP-Link firmware, extracted proprietary library, real device dump, calibration, credential or unreviewed third-party material is published here. Eligibility was checked against retained source/license evidence, not inferred from a private repository setting. Image checks found no embedded private signing key, personal build path or nonempty authorized_keys. Native image contents and hashes were not changed during publication.
