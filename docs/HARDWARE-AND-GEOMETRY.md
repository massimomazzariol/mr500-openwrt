# Hardware and protected geometry

MR500 V1 EU: MT7621DAT, 128 MiB DDR3, 16 MiB SPI NOR, MT7530 switch,
MT7603EN 2.4 GHz, MT7613BEN 5 GHz (mt7615/mt7663 driver/firmware family),
Fibocom FG621-EA LTE modem over USB. Exact retail component IDs, GPIO behavior,
port mapping, MAC derivations and modem interface names need hardware checks.
The prototype source follows the earlier community port; it is not an accepted
OpenWrt target. The default modem USB mode is not changed automatically.

| Region | Half-open physical range | Policy |
|---|---|---|
| U-Boot | 0x000000-0x020000 | read-only |
| firmware | 0x020000-0xfa0000 | sole firmware/rootfs/overlay span |
| dualconfig | 0xfa0000-0xfb0000 | read-only, reserved on both profiles |
| ispconfig | 0xfb0000-0xfc0000 | read-only, reserved on both profiles |
| romfile / identity | 0xfc0000-0xfd0000 | read-only |
| config | 0xfd0000-0xfe0000 | read-only |
| filler / vendor data | 0xfe0000-0xff0000 | read-only |
| radio calibration | 0xff0000-0x1000000 | read-only |

Firmware length is `0xf80000` = 16,252,928 bytes = 15,872 KiB (15.5 MiB).
At 64-KiB erase geometry, sectors 2-249 belong to firmware; sectors 0-1 and
250-255 remain protected. Stock 1.11 reserves dualconfig/ispconfig; stock 1.10
allows its rootfs to extend over those addresses. Conservatively reserve them
for both. A stock 1.10 backup/rollback still needs the original full-region data,
including bytes omitted from the new usable firmware span.

The TP-Link tag is 512 bytes; native boot uImage begins at physical 0x20200.
Rootfs placement is aligned dynamically after the kernel; do not hardcode the
old fixture's offset. `openwrt,uimage` splitting accounts for the tag. SquashFS
and JFFS2 overlay are children of the bounded firmware partition and cannot
allocate beyond 0xfa0000 through normal partition-based sysupgrade.
Read-only partition attributes constrain normal MTD paths, not malicious root
access to unrelated raw interfaces.

The image recipe limits factory and sysupgrade to 15,872 KiB, checks sysupgrade
again after metadata, and uses a dedicated `16Mmr500safe` formatter layout.
The formatter leaves alignment/EOF headroom and rejects rootfs overflow.
Factory format is a boot container, **not evidence of stock WebUI acceptance**.
The safe source sets image compatibility 2.0 and the running board's compatibility
version to 2.0. This should reject ordinary upgrades to old 1.x geometry; force
options can bypass policy and must not be used. Both actual metadata and installed
board policy must be checked on a full build and again on hardware.


## Board definitions and remaining tests

The test unit has XM25QH128A NOR. The two radio NVMEM cells start at offsets 0 and 0x8000 within radio. The romfile MAC cell at 0xf100 supplies GMAC0 and 2.4 GHz, with offsets +1 for WAN and -1 for 5 GHz. Verify addresses privately. MT7530 ports 1-3 are lan1-lan3. GMAC1 uses PHY4 for WAN. Validate physical ordering and DSA VLAN filtering on isolated clients.

Active-low LEDs use GPIO 6 for power, 16 for WLAN (phy1tpt), 8 for WAN, 15 for LAN (br-lan), 13/14/10 for signal bars and 18 for the mobile link. Link state cannot establish CA. GPIO 3 is WIFI ON/OFF and emits KEY_RFKILL, handled by rc.button/rfkill. GPIO 4 is WPS/RESET and emits KEY_RESTART. ENHANCED replaces rc.button/reset to start WPS on a short press. Check rc.button and boot-time failsafe behavior on hardware.

The 25.12.7 configuration selects nft-offload and crypto-hw-eip93. Module selection proves neither hardware activity nor a speedup. Test software flow offload separately from Ethernet PPE, leave both off for SQM measurements and check queue counters. USB NCM traffic needs independent tests. Use kernel crypto driver counters before attributing any benefit to EIP93.

## Native sensors

The RC kernel selects CONFIG_HWMON=m and leaves CONFIG_THERMAL unset. The MT7530 MDIO driver is built in. Its reviewed 6.12.122 sources contain no hwmon registration.

MT7663 exposes mt7615 hwmon. The original reading was unusable. The backport changes only MCU response parsing. The reviewed mt7603 sources contain no hwmon registration and the MT7621 board files define no thermal zone. No usable MT7530 or FG621-EA thermal interface has been established here. Physical sensor presence on those parts remains unknown. Do not infer absence from sysfs or treat a file as a working sensor. Check fault status, repeat samples and compare changes with load. Zero degrees can be legitimate on other hardware.

## Modem ownership

The packages feed pins ModemManager 1.24.0 with D-Bus, GLib and PPP, plus optional MBIM, QMI and QRTR. The LuCI frontend does not establish support for this USB composition. No FG621-EA session or resident memory measurement is available for this combination.

Keep netifd/comgt-ncm as the single control path. Use interface events for connection state. The [ENHANCED sampler](ENHANCED.md) shares an exclusive lock with NCM setup and teardown and exposes one timestamped sample to LuCI and LEDs. Keep CA unknown without secondary-cell evidence. Do not start parallel AT polling, band locking, Watchcat recovery or ModemManager by default. Evaluate ModemManager with NCM management disabled, checking actual FG621-EA port selection, reconnects, installed dependency size and resident memory first.
