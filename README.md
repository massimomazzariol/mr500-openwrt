# TP-Link Archer MR500 V1 EU

Independent experimental port for OpenWrt ramips/mt7621. **25.12.6 passed a limited physical trial on one EU V1 unit on 20 December 2026.** The base is **official stable OpenWrt v25.12.7**. RC1 labels only this experimental MR500 port. Neither profile has been tested on hardware on 25.12.7. No factory image was tested. Do not use the stock web updater or force an upgrade.

The tested path was UART/U-Boot, TFTP initramfs, then LuCI sysupgrade. The device cold-booted from NOR without UART. Gigabit Ethernet, SSH, LuCI, persistent overlay and a 5 GHz AP worked. LTE data, RF performance, recovery and endurance remain open. See the [evidence register](docs/HARDWARE-CHECKLIST.md), [installation and recovery notes](INSTALL.md) and [changes](CHANGELOG.md).

## Source and build

Read the [offline upgrade results and exact profile differences](releases/25.12.7-rc1/REVIEW.md) and [distribution terms](docs/LICENSING.md) before selecting a candidate.

[25.12.7 RC1 build evidence](releases/25.12.7-rc1/) includes image and optional package checksums. The candidate is for offline review. The previous [25.12.6 image hashes](releases/25.12.6/SHA256SUMS) identify the hardware trial pair and untested factory container.

[Build UPSTREAM](docs/BUILD.md) from v25.12.7, r33553-be3d18fc70, Linux 6.12.122. The [lock](sources.lock.json) pins all five feeds. The dedicated board ID is `tplink,mr500-v1-eu`. The [protected layout](docs/HARDWARE-AND-GEOMETRY.md) limits firmware to 15,872 KiB and requires compatibility 2.0. Preserve this unit's factory data. Official images and the attended upgrade service do not target this custom profile.

**UPSTREAM** includes the board port, protected NOR layout, native NVMEM, LuCI HTTPS, NCM and the MT7663 driver fix. Use it for board review.

**ENHANCED** is a complete firmware image with the same base and driver changes. It adds [LTE monitoring and band controls](docs/ENHANCED.md), signal LEDs, Watchcat, htop with libsensors and hwmon, patched relayd and iperf3. Build matching kernel packages locally and keep signing keys private.

## LTE modem

The Fibocom FG621-EA is driven by OpenWrt's `ncm` protocol (`comgt-ncm`), with the Fibocom profile added upstream in `71118d6522` and tested on the ASUS 4G-AX56, which has the same modem. The default `wwan0` interface uses the AT port `/dev/ttyUSB0` and is in the `wan` firewall zone. `ncm` finds the data netdev from the USB device, so it works whether the modem exposes it as `usb0` (NCM) or `eth1` (RNDIS).

In LuCI, *Network > Interfaces > wwan0* sets the SIM PIN, APN, PDP type (IPv4, IPv6 or both) and the network mode (LTE, UMTS or automatic). The authentication, username and password fields are ignored on this modem: the upstream Fibocom profile sends no credentials, so an APN that requires PAP/CHAP does not connect. In UPSTREAM the 4G LED follows the `wwan0` link, unless a 4G LED is configured in *System > LED Configuration*. A sysupgrade that keeps settings from the `20261009` images moves their DHCP-on-`eth1` `wwan0` to `ncm` and drops their stale 4G LED entry; customized settings are left alone.

Not covered by official LuCI: signal strength, operator and SIM status, SMS and band locking. UPSTREAM leaves the three signal LEDs undriven. Only USB enumeration has been confirmed; see the [hardware checklist](docs/HARDWARE-CHECKLIST.md). On connect, `ncm` writes the PDP context (`AT+CGDCONT`) and starts the data call (`AT+GTRNDIS`); it does not change the modem USB mode or firmware.

## Optional profiles

The complete ENHANCED build combines these components with the LTE overlay. See [build instructions](docs/BUILD.md).

| Profile | Adds |
|---|---|
| `relayd-fixes` | `relayd` and its LuCI protocol `luci-proto-relay` ("Relay bridge"), with two package patches for Wi-Fi client relay bridges: directed ARP host-expiry probes ([openwrt/relayd#2](https://github.com/openwrt/relayd/pull/2)) and DHCP replies unicast to the client `chaddr` ([openwrt/relayd#1](https://github.com/openwrt/relayd/pull/1)), and an init script option that keeps the local address in step with a DHCP uplink. See [openwrt/openwrt#24446](https://github.com/openwrt/openwrt/issues/24446) |
| `htop-sensors` | Installed htop 3.5.3 with libsensors and direct hwmon fallback |
| `diagnostics` | Watchcat, LuCI configuration and iperf3 |

The relayd patches are not merged upstream yet. They apply only to relayd `708a76fa`, the version that v25.12.7 ships, and preparation stops if the package source differs. The image-size gate (`check-size`, 15,872 KiB) still applies to every combination.


## References

See [credits](docs/CREDITS-AND-PROVENANCE.md) for thezedt's MR500 work, kristofer84's MR600 build kit and upstream authors. The [read-only diagnostic](docs/DIAGNOSTIC.md) is separate from the firmware.

## Licensing

Project scripts and documentation: GPL-2.0-only. Existing source-specific notices, including GPL-2.0-or-later DTS, remain authoritative. The earlier reference repository declares GPLv3; its photographs, documents, helper scripts, firmware and logs are not copied into this export. See [licenses and corresponding source](docs/LICENSING.md). Disclaimers do not replace redistribution obligations.
