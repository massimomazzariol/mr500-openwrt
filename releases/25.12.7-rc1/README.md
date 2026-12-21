# MR500 EU V1 experimental port RC1

See the [sysupgrade comparison, validation limits and package changes](REVIEW.md).

RC1 is the local MR500 port revision. The base is the official **stable OpenWrt v25.12.7** release, Linux 6.12.122 and r33553-be3d18fc70. Both profiles use the five recorded feed commits, GCC 14.3.0, musl and SOURCE_DATE_EPOCH 1797698925. The images are locally built and have no OpenWrt project endorsement or physical qualification.

On 2026-12-21 the OpenWrt Git server and GitHub mirror agreed on annotated tag 518da4126f057300c676aa27d5f722af57475eab and commit 9b2171e9c4934faed2e074f9075c26686b55b505. GnuPG verified the release tag with signing subkey CB3D3FB8071DF89C179B0B43F1B767859CB2EBC7 and the official ramips/mt7621 download checksum list with 92C561DE55AE6552F3C736B82B0151090606D1D9 against the pinned OpenWrt keyring. Owner trust was not assigned independently. These signatures cover upstream inputs only.

| Build | Packages | Initramfs bytes | Factory bytes | Sysupgrade bytes | Estimated overlay |
|---|---:|---:|---:|---:|---:|
| [UPSTREAM](SHA256SUMS) | 171 | 8,174,785 | 16,252,928 | 8,389,209 | 7.5 MiB |
| [ENHANCED](enhanced/SHA256SUMS) | 185 | 8,499,804 | 16,252,928 | 8,782,425 | 7.125 MiB |

Factory is padded to the full 15,872 KiB limit. SquashFS occupies 4,908,414 and 5,244,660 bytes respectively. Overlay estimates precede JFFS2 overhead. RAM, RF behavior, mobile service, temperature and endurance require hardware tests. All six DTBs match. Metadata uses compatibility 2.0.

Keep the directories separate. Image basenames are identical. Root-level build records describe UPSTREAM. [ENHANCED](enhanced/) includes its own manifest, checks and [15-package feed hashes](enhanced/APK-SHA256SUMS). ENHANCED-SHA256SUMS in this directory records the earlier nine-package trial only. Do not mix feeds. Local package signatures and key material affect byte reproducibility.
