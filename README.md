# OpenWrt for the TP-Link Archer MR500 V1 (EU)

![OpenWrt for the Archer MR500, with the front LEDs as shown by ENHANCED](docs/images/banner.svg)

[![Status: experimental](https://img.shields.io/badge/status-experimental-orange)](#read-this-first)
[![OpenWrt 25.12.7](https://img.shields.io/badge/OpenWrt-25.12.7-00B5E2?logo=openwrt&logoColor=white)](https://github.com/openwrt/openwrt/tree/v25.12.7)
[![Linux 6.12.122](https://img.shields.io/badge/Linux-6.12.122-333333?logo=linux&logoColor=white)](docs/BUILD.md)
[![Target ramips/mt7621](https://img.shields.io/badge/target-ramips%2Fmt7621-555555)](docs/HARDWARE-AND-GEOMETRY.md)
[![Testers wanted](https://img.shields.io/badge/testers-wanted-008672?logo=github&logoColor=white)](https://github.com/massimomazzariol/mr500-openwrt/issues)
[![License GPL-2.0](https://img.shields.io/badge/license-GPL--2.0-blue)](LICENSE)

An independent, experimental port of official OpenWrt **25.12.7** (ramips/mt7621, Linux 6.12.122) to the TP-Link Archer MR500 V1 EU, a 4G+ router with a Fibocom FG621-EA modem. This is not an official OpenWrt or TP-Link project

**Contents:** [Read this first](#read-this-first) · [Two versions](#two-versions) · [What works](#what-works) · [Changes and origins](#what-was-changed-and-where-it-comes-from) · [Tests](#how-it-was-tested) · [Installation](#installation) · [LTE](#setting-up-lte) · [Build](#build-it-yourself) · [Credits](#credits)

## Read this first

I own one Archer MR500 V1 EU and everything here was developed and tested on it. I installed OpenWrt for the first time through the serial console (UART), so the board has to be opened. Other units, other hardware versions and other mobile operators may behave differently. If you try it, please [open an issue](https://github.com/massimomazzariol/mr500-openwrt/issues) with your hardware version and result, good or bad. Remove serial numbers, IMEI, SIM numbers and passwords first

> [!WARNING]
> A mistake can leave the router unusable. No image of the version described here is published yet. The [October 2026 prerelease](https://github.com/massimomazzariol/mr500-openwrt/releases/tag/experimental-upstream-20261009) is older and was never tested on hardware. Installation needs a serial console and a private backup of the flash. Do not use the TP-Link web updater and do not force an upgrade. Read [installation and recovery](INSTALL.md) first

![The open Archer MR500 V1 EU used for this project](docs/images/board.jpg)

*The router used for all the tests, opened. The serial number is covered. I also replaced its thermal pads, so the temperatures reported here may differ from those of an untouched unit*

## Two versions

| | UPSTREAM | ENHANCED |
|---|---|---|
| Aim | As close as possible to official OpenWrt | The same base with additions for daily use |
| Board support, protected flash layout, LuCI over HTTPS | Yes | Yes |
| LTE through the standard OpenWrt `ncm` protocol | Yes | Yes |
| [Wi-Fi and modem fixes](#what-was-changed-and-where-it-comes-from) | Yes | Yes |
| Signal bars and 4G+ LED, LTE status page with signal charts, band selection | No | Yes |
| SIM data usage by hour, day and month | No | Yes |
| LAN, WAN and Wi-Fi LEDs as in the TP-Link guide | No | Yes |
| Automatic LTE reconnection (Watchcat) | No | Yes |
| Wi-Fi repeater tools, htop with temperatures, iperf3 | No | Yes |

See the [ENHANCED guide](docs/ENHANCED.md) for setup and limits

### The LuCI pages added by ENHANCED

*Status > Data usage* shows how much traffic the SIM used

![SIM data usage page with totals for today, yesterday, this month and last month, and bar charts by hour, day and month](docs/images/data-usage.png)

*Status > Overview* rates the LTE signal and shows how it changed in the last 24 hours

![Mobile network section with ratings, limits and 24-hour charts for RSRP, RSRQ and SINR](docs/images/mobile-network.png)

*Both pictures show the real pages with example data. They are not measurements*

## What works

State on 26 December 2026, ENHANCED on 25.12.7. The [evidence register](docs/HARDWARE-CHECKLIST.md) has dates and limits for every item.

| Function | State |
|---|---|
| Boot from flash, settings kept after an upgrade | Works |
| Gigabit Ethernet, SSH, LuCI | Works |
| 5 GHz and 2.4 GHz access points, WPA2 and WPA3 | Works |
| Access point and Wi-Fi client on the same radio (repeater) | Works on 2.4 GHz |
| LTE with a real SIM | Works. Tested with one operator |
| LTE reconnection after a stall | Worked once, on a real stall |
| LEDs in ENHANCED | Work |
| Switching between a main connection and LTE | Worked once, within 10 seconds each way, for the router and its own network |
| Long-term stability, full LTE speed, carrier aggregation | Not tested yet |
| Factory image, return to the TP-Link firmware | Not tested |

## What was changed and where it comes from

Everything not listed here is official OpenWrt 25.12.7. "Taken from" means that the authors named did the work and this project only brought it to this version. "Made here" means written for this project

### In both versions

| Change | Why | Origin |
|---|---|---|
| Board support for the MR500 | OpenWrt does not support this router | Made here, on the OpenWrt MR600 V2 support by Linos Giannopoulos. [thezedt's MR500 work](https://github.com/thezedt/mr500v1-openwrt) was the main hardware reference |
| Protected flash layout | Keeps the factory calibration and addresses out of reach of an upgrade | Made here |
| Native LTE setup | The modem works through the standard OpenWrt `ncm` protocol, set up in LuCI | Modem profile taken from OpenWrt (kddred, Fredrik Hallin). Integration made here |
| Wi-Fi temperature | The MT7663 sensor always read zero | Taken from Linux mt76, by Ahmed Naseef |
| 5 GHz broadcast and multicast stall | Broadcast stopped until the radio was restarted | Taken from mt76, by Facundo Karanik |
| Repeater access point stays silent | An access point added while the radio was a Wi-Fi client never came on air | Taken from OpenWrt main, three changes by Felix Fietkau |
| 5 GHz client limited to 80 MHz | The router could not join a network that also offers 160 MHz | Made here |
| Waiting for a SIM | Without a SIM the modem was restarted about every 12 seconds | Made here |

### Only in ENHANCED

| Change | Why | Origin |
|---|---|---|
| LTE status page with ratings and 24-hour charts, signal bars, band selection | LuCI shows none of this | Made here, using sms-tool. thezedt's modem notes informed the values |
| SIM data usage by hour, day and month, in *Status > Data usage* | See how much of the plan is used | Page made here, totals counted by vnStat from OpenWrt |
| Safe sharing of the modem port | Status reads and the connection could disturb each other | Made here |
| LTE reconnection | LTE can stop passing traffic while still connected | Watchcat from OpenWrt. It now follows the modem when it reconnects, made here |
| LTE as the backup connection | Ethernet WAN or a Wi-Fi client is preferred when both are up | Made here, configuration only |
| LAN, WAN and Wi-Fi LEDs | See [below](#leds-why-enhanced-differs-from-upstream) | Made here |
| htop with temperatures | Shows the sensors of the router | htop 3.5.3, with a [patch made here](https://github.com/massimomazzariol/htop) |
| `mr500v1.local` name, DNS answers during short outages | Easier access, fewer interruptions | umdns and dnsmasq from OpenWrt, configuration made here |
| Repeater mode | OpenWrt images do not include it | relayd from OpenWrt. Only its start script has an [addition made here](docs/ENHANCED.md#standalone-router-and-wi-fi-repeater) |
| iperf3 | Speed tests | From OpenWrt, unchanged |

Patches are kept as separate files with their authors. See [full credits and commit numbers](docs/CREDITS-AND-PROVENANCE.md)

## How it was tested

Faults were reproduced before the fix where possible, then the same test was repeated with it. All results come from one router

| Test | Before | After |
|---|---|---|
| Access point added while the radio is a Wi-Fi client | Never on air | 10 of 10 on the router, 18 of 18 in a virtual machine |
| Continuous 5 GHz multicast | Stopped after about 3 minutes | One hour without a stall |
| Joining a 5 GHz network that offers 160 MHz | Failed on both attempts | Joined on both boots, 122 of 122 pings |
| MT7663 temperature | Zero | 54 to 61 °C, with replaced thermal pads |
| Modem without a SIM | A restart every 12 seconds | One log line, no restarts |
| LTE with a real SIM | - | Pings 20 of 20, 10 MB in 14 seconds with a weak signal |
| LTE stall | - | Recovered without help, back 9 seconds after the restart |
| LAN LED with a cable link | Blinked without a cable | On after about one second, off within two |

Before installation, every image also goes through automatic checks of its layout, size limit, device identity and upgrade protection. Damaged or mismatched images must be refused. The scripts are in this repository

Not everything is covered yet: see [what works](#what-works) and the [evidence register](docs/HARDWARE-CHECKLIST.md), which also records failures and limits

## LEDs: why ENHANCED differs from UPSTREAM

UPSTREAM follows the usual OpenWrt setup, taken from the MR600 V2. OpenWrt assigns one network device to a LED. The LAN LED is assigned to the `br-lan` bridge, which includes Wi-Fi, so it blinks without any cable. The WAN LED follows the Ethernet WAN port only and stays off on LTE. ENHANCED restores the meaning given in the [TP-Link user guide](https://static.tp-link.com/upload/manual/2022/202206/20220623/1910013017_Archer%20MR500(EU)_UG_REV1.0.0.pdf), pages 3 and 4:

| LED | UPSTREAM | ENHANCED |
|---|---|---|
| LAN | Follows the LAN bridge, Wi-Fi included, and blinks with traffic | Steady when a device is connected to a LAN port |
| WAN | Follows the Ethernet WAN port and blinks with traffic | Steady when any connection provides a default route: LTE, Ethernet WAN or a Wi-Fi client |
| Wi-Fi | Blinks with 5 GHz traffic | Steady when either radio is active |

A small service, `mr500-leds`, checks the state every two seconds. The WAN LED shows that a connection is up. It does not prove that Internet access works. A LED configured in *System > LED Configuration* is left to the user

## Installation

This is the path used for the first installation on 20 December 2026. No other path has been tested, including the TP-Link web page and the factory image.

```mermaid
flowchart LR
    A[Open the router and connect a 3.3 V UART adapter] --> B[Load the initramfs image into RAM over TFTP]
    B --> C[Back up the whole flash]
    C --> D[Install the sysupgrade image in LuCI]
    D --> E[Restart without the serial cable]
```

| Serial header J1 | Serial cable in use |
|---|---|
| <img src="docs/images/uart-pins.jpg" alt="Pins of the J1 serial header: TX, RX, GND and VCC, which stays open" width="480"> | <img src="docs/images/uart-connected.jpg" alt="Three wires on J1, with the fourth wire left unconnected" width="240"> |

Loading the initramfs image writes nothing to the flash: the image runs from RAM. The backup matters because the flash holds the Wi-Fi calibration and addresses of your unit, which cannot be downloaded again. Later updates were installed over the network, with settings kept. Follow the full [installation and recovery notes](INSTALL.md)

## Setting up LTE

1. Insert the SIM with the router switched off
2. In LuCI open *Network > Interfaces > wwan0*. Enter the APN given by your operator, and the PIN if the SIM has one
3. Save and apply

**If LTE connects but no traffic passes, check the APN first.** With an empty APN the test SIM registered and received an address, but no traffic reached the Internet. It worked as soon as the APN was set.

The same page sets the PDP type (IPv4, IPv6 or both) and the network mode. The username and password fields have no effect on this modem, so an APN that requires them does not connect. OpenWrt writes the APN and starts the data call. It does not change the modem firmware or its USB mode. SMS is not supported in LuCI.

The modem uses the Fibocom profile added to OpenWrt in `71118d6522`. A settings-keeping upgrade from the `20261009` images moves their DHCP-based `wwan0` to `ncm`. Customized settings are left alone

### Set the time zone for the data usage charts

*ENHANCED only.* OpenWrt starts in UTC, so the hours, days and months in *Status > Data usage* would not change at your midnight

In *System > System* choose your *Timezone*, then save and apply. No restart is needed. Do this at the first setup: traffic counted before the change stays under the old hours

## Build it yourself

[Build instructions](docs/BUILD.md) start from the official v25.12.7 tag. The [lock file](sources.lock.json) pins every source. The board ID is `tplink,mr500-v1-eu`. Firmware is limited to 15,872 KiB by the [protected layout](docs/HARDWARE-AND-GEOMETRY.md), which keeps this unit's factory data out of reach. Official OpenWrt images and the attended upgrade service do not support this profile. Keep signing keys private.

The [RC1 records](releases/25.12.7-rc1/) hold checksums and build evidence of an earlier candidate, without the fixes made after 21 December

## Credits

[thezedt](https://github.com/thezedt/mr500v1-openwrt) for the MR500 work, [kristofer84](https://github.com/kristofer84/archer-mr600-openwrt) for the MR600 build kit, and the OpenWrt and mt76 authors. See the [full credits](docs/CREDITS-AND-PROVENANCE.md). The [read-only diagnostic](docs/DIAGNOSTIC.md) is separate from the firmware

## License

Copyright 2026 Massimo Mazzariol, https://github.com/massimomazzariol/mr500-openwrt

Project scripts and documentation are GPL-2.0-only. Files with their own notice, such as the GPL-2.0-or-later device tree, keep it. See [licenses and corresponding source](docs/LICENSING.md)