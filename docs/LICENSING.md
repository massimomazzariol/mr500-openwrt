# Licenses and corresponding source

The scripts and documentation of this repository are GPL-2.0-only, see [LICENSE](../LICENSE). Files with their own notice keep it. The firmware is a collection of separate programs, each under its own license. [Contributors and patch origins](CREDITS-AND-PROVENANCE.md) name who wrote what

## What comes with a release

| File | Content |
|---|---|
| `mr500-source-*.tar` | OpenWrt and the five package feeds at the pinned commits, and the original source archive of every package in the images |
| `mr500-notices-*.tar.gz` | Unchanged license and copyright texts, the MediaTek firmware license included |
| `mr500-build-info-*.tar.gz` | Configuration, package list, source revisions and image checks of both versions |

The patches, profiles and build scripts are in this repository, at the tag of the release

## Points to keep in mind when you redistribute

- Linux, BusyBox, comgt, htop, relayd, Watchcat and other programs are GPL, and some libraries are LGPL. Pass on their source, the patches and the build scripts with the images
- The Wi-Fi firmware of MediaTek is not open source. It may be redistributed unmodified, with its license text, which excludes any endorsement. The four files in the images are the same as in the mt76 source archive
- musl is MIT. libgcc and libatomic use GPLv3 with the GCC Runtime Library Exception 3.1. Mbed TLS, the certificate list (MPL), LuCI and sms-tool (Apache-2.0) and the BSD, ISC, MIT and Zlib components keep their notices
- This product includes software developed by Computing Services at Carnegie Mellon University (http://www.cmu.edu/computing/)

No TP-Link firmware, calibration data or other content of a real router is published here
