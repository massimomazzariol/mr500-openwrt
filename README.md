# OpenWrt for the TP-Link Archer MR500 V1 (EU)

An independent, experimental port of official OpenWrt **25.12.7** (ramips/mt7621, Linux 6.12.122) to the TP-Link Archer MR500 V1 EU, a 4G+ router with a Fibocom FG621-EA modem. This is not an official OpenWrt or TP-Link project.

> [!WARNING]
> All tests ran on one unit. No image of the version described here is published yet. The [October 2026 prerelease](https://github.com/massimomazzariol/mr500-openwrt/releases/tag/experimental-upstream-20261009) is older and was never tested on hardware. Installation needs a serial console and a private backup of the flash. Do not use the TP-Link web updater and do not force an upgrade. Read [installation and recovery](INSTALL.md) first.

## Two versions

| | UPSTREAM | ENHANCED |
|---|---|---|
| Aim | As close as possible to official OpenWrt | The same base with additions for daily use |
| Board support, protected flash layout, LuCI over HTTPS | Yes | Yes |
| LTE through the standard OpenWrt `ncm` protocol | Yes | Yes |
| Wi-Fi and modem fixes listed below | Yes | Yes |
| Signal bars and 4G+ LED, LTE status page, band selection | No | Yes |
| LAN, WAN and Wi-Fi LEDs as in the TP-Link guide | No | Yes |
| Automatic LTE reconnection (Watchcat) | No | Yes |
| Wi-Fi repeater tools, htop with temperatures, iperf3 | No | Yes |

See the [ENHANCED guide](docs/ENHANCED.md) for setup and limits.

## What works

State on 25 December 2026, ENHANCED on 25.12.7. The [evidence register](docs/HARDWARE-CHECKLIST.md) has dates and limits for every item.

| Function | State |
|---|---|
| Boot from flash, settings kept after an upgrade | Works |
| Gigabit Ethernet, SSH, LuCI | Works |
| 5 GHz and 2.4 GHz access points, WPA2 and WPA3 | Works |
| Access point and Wi-Fi client on the same radio (repeater) | Works on 2.4 GHz |
| LTE with a real SIM | Works. Tested with one operator |
| LTE reconnection after a stall | Worked once, on a real stall |
| LEDs in ENHANCED | Work |
| Switching between a main connection and LTE | Not tested yet |
| Long-term stability, full LTE speed, carrier aggregation | Not tested yet |
| Factory image, return to the TP-Link firmware | Not tested |

## Fixes on top of OpenWrt 25.12.7

| Problem | Fix | In |
|---|---|---|
| The MT7663 radio could not join some 5 GHz networks, because the driver tried 160 MHz | Limit it to 80 MHz | Both |
| 5 GHz broadcast and multicast could stop until the radio was restarted | mt76 commit `7474835fe8a8` by Facundo Karanik | Both |
| An access point added while the same radio was a Wi-Fi client never came on air | Three OpenWrt main commits by Felix Fietkau | Both |
| The MT7663 temperature always read zero | mt76 patch by Ahmed Naseef, reads the correct field | Both |
| Without a SIM, the modem was restarted about every 12 seconds | Wait for a SIM, check every 30 seconds | Both |

The [changelog](CHANGELOG.md) describes the tests behind each fix.

### LEDs: why ENHANCED differs from UPSTREAM

UPSTREAM follows the usual OpenWrt setup, taken from the MR600 V2. OpenWrt assigns one network device to a LED. The LAN LED is assigned to the `br-lan` bridge, which includes Wi-Fi, so it blinks without any cable. The WAN LED follows the Ethernet WAN port only and stays off on LTE. ENHANCED restores the meaning given in the [TP-Link user guide](https://static.tp-link.com/upload/manual/2022/202206/20220623/1910013017_Archer%20MR500(EU)_UG_REV1.0.0.pdf), pages 3 and 4:

| LED | UPSTREAM | ENHANCED |
|---|---|---|
| LAN | Follows the LAN bridge, Wi-Fi included, and blinks with traffic | Steady when a device is connected to a LAN port |
| WAN | Follows the Ethernet WAN port and blinks with traffic | Steady when any connection provides a default route: LTE, Ethernet WAN or a Wi-Fi client |
| Wi-Fi | Blinks with 5 GHz traffic | Steady when either radio is active |

A small service, `mr500-leds`, checks the state every two seconds. The WAN LED shows that a connection is up. It does not prove that Internet access works. A LED configured in *System > LED Configuration* is left to the user.

## Setting up LTE

1. Insert the SIM with the router switched off.
2. In LuCI open *Network > Interfaces > wwan0*. Enter the APN given by your operator, and the PIN if the SIM has one.
3. Save and apply.

**If LTE connects but no traffic passes, check the APN first.** With an empty APN the test SIM registered and received an address, but no traffic reached the Internet. It worked as soon as the APN was set.

The same page sets the PDP type (IPv4, IPv6 or both) and the network mode. The username and password fields have no effect on this modem, so an APN that requires them does not connect. OpenWrt writes the APN and starts the data call. It does not change the modem firmware or its USB mode. SMS is not supported in LuCI.

The modem uses the Fibocom profile added to OpenWrt in `71118d6522`. A settings-keeping upgrade from the `20261009` images moves their DHCP-based `wwan0` to `ncm`. Customized settings are left alone.

## Wi-Fi repeater and relayd

ENHANCED includes `relayd` for repeater mode, with two local patches proposed as [relayd#1](https://github.com/openwrt/relayd/pull/1) and [relayd#2](https://github.com/openwrt/relayd/pull/2). Neither is merged. In later tests with two repeaters in a row, the first patch stopped clients of the second repeater from getting an address. Both are being reviewed again and may be removed before a release.

## Build it yourself

[Build instructions](docs/BUILD.md) start from the official v25.12.7 tag. The [lock file](sources.lock.json) pins every source. The board ID is `tplink,mr500-v1-eu`. Firmware is limited to 15,872 KiB by the [protected layout](docs/HARDWARE-AND-GEOMETRY.md), which keeps this unit's factory data out of reach. Official OpenWrt images and the attended upgrade service do not support this profile. Keep signing keys private.

The [RC1 records](releases/25.12.7-rc1/) hold checksums and build evidence of an earlier candidate, without the fixes made after 21 December.

## Credits

[thezedt](https://github.com/thezedt/mr500v1-openwrt) for the MR500 work, [kristofer84](https://github.com/kristofer84/archer-mr600-openwrt) for the MR600 build kit, and the OpenWrt and mt76 authors. See the [full credits](docs/CREDITS-AND-PROVENANCE.md). The [read-only diagnostic](docs/DIAGNOSTIC.md) is separate from the firmware.

## License

Copyright 2026 Massimo Mazzariol, https://github.com/massimomazzariol/mr500-openwrt

Project scripts and documentation are GPL-2.0-only. Files with their own notice, such as the GPL-2.0-or-later device tree, keep it. See [licenses and corresponding source](docs/LICENSING.md).
