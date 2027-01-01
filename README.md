# OpenWrt for the TP-Link Archer MR500 V1 (EU)

![Summary shown at login: OpenWrt logo with the version, router, kernel, uptime, processor, temperature, memory and storage](docs/images/fastfetch.png)

[![Status: experimental](https://img.shields.io/badge/status-experimental-orange)](#read-this-first)
[![OpenWrt 25.12.7](https://img.shields.io/badge/OpenWrt-25.12.7-00B5E2?logo=openwrt&logoColor=white)](https://github.com/openwrt/openwrt/tree/v25.12.7)
[![Linux 6.12.122](https://img.shields.io/badge/Linux-6.12.122-333333?logo=linux&logoColor=white)](docs/BUILD.md)
[![Target ramips/mt7621](https://img.shields.io/badge/target-ramips%2Fmt7621-555555)](docs/HARDWARE-AND-GEOMETRY.md)
[![Testers wanted](https://img.shields.io/badge/testers-wanted-008672?logo=github&logoColor=white)](https://github.com/massimomazzariol/mr500-openwrt/issues)
[![Tests](https://github.com/massimomazzariol/mr500-openwrt/actions/workflows/tests.yml/badge.svg)](https://github.com/massimomazzariol/mr500-openwrt/actions/workflows/tests.yml)
[![License GPL-2.0](https://img.shields.io/badge/license-GPL--2.0-blue)](LICENSE)

An independent, experimental port of official OpenWrt **25.12.7** (ramips/mt7621, Linux 6.12.122) to the TP-Link Archer MR500 V1 EU, a 4G+ router with a Fibocom FG621-EA modem. This is not an official OpenWrt or TP-Link project

**Contents:** [Read this first](#read-this-first) · [Two versions](#two-versions) · [What works](#what-works) · [Changes and origins](#what-was-changed-and-where-it-comes-from) · [Tests](#how-it-was-tested) · [Download](#download) · [Installation](#installation) · [Quick setup](#quick-setup) · [Buttons](#buttons) · [LTE](#setting-up-lte) · [SMS](#sms-and-ussd) · [From TP-Link](#coming-from-the-tp-link-firmware) · [Build](#build-it-yourself) · [Credits](#credits)

## Read this first

I own one Archer MR500 V1 EU and everything here was developed and tested on it. I installed OpenWrt for the first time through the serial console (UART), so the board has to be opened. Other units, other hardware versions and other mobile operators may behave differently. If you try it, please [open an issue](https://github.com/massimomazzariol/mr500-openwrt/issues/new/choose) with your hardware version and result, good or bad. Remove serial numbers, IMEI, SIM numbers and passwords first

> [!WARNING]
> A mistake can leave the router unusable. Installation needs a serial console and a private backup of the flash. Do not use the TP-Link web updater and do not force an upgrade. Read [installation and recovery](INSTALL.md) first

![The open Archer MR500 V1 EU used for this project](docs/images/board.jpg)

*The router used for all the tests, opened. The serial number is covered. I also replaced its thermal pads, so the temperatures reported here may differ from those of an untouched unit*

## Two versions

| | UPSTREAM | ENHANCED |
|---|---|---|
| Aim | As close as possible to official OpenWrt | The same base with additions for daily use |
| Board support, protected flash layout, LuCI over HTTPS | Yes | Yes |
| LTE through the standard OpenWrt `ncm` protocol | Yes | Yes |
| [Wi-Fi and modem fixes](#what-was-changed-and-where-it-comes-from) | Yes | Yes |
| Extra packages from the official OpenWrt 25.12.7 server, kernel modules included | Yes | Yes |
| Signal bars and 4G+ LED, LTE status page with signal charts, band selection | No | Yes |
| SIM data usage by hour, day and month, with a limit for the data plan (approximate, not in v25.12.7) | No | Yes |
| [Quick setup page](#quick-setup): Wi-Fi, SIM or both in a few minutes | No | Yes |
| [SMS and USSD page](#sms-and-ussd) | No | Yes |
| WireGuard VPN, traffic priority (SQM) and Wi-Fi hours, off until you set them up | No | Yes |
| Encrypted DNS with Quad9, off until you turn it on | No | Yes |
| LAN, WAN and Wi-Fi LEDs as in the TP-Link guide, with a calm blink for real traffic | No | Yes |
| WPS on the WPS/RESET button, and ten seconds instead of five for a reset | No | Yes |
| [Footstrap](https://github.com/openwrt/luci/tree/openwrt-25.12/themes/luci-theme-footstrap) as the LuCI theme, the standard one stays installed | No | Yes |
| Automatic LTE reconnection (Watchcat) | No | Yes |
| Wi-Fi repeater tools, htop with temperatures, iperf3 | No | Yes |
| System summary at login (fastfetch), the picture at the top of this page | No | Yes |

See the [ENHANCED guide](docs/ENHANCED.md) for setup and limits

### The LuCI pages added by ENHANCED

*Status > Data usage* shows how much traffic the SIM used. Enter your data plan there to see how much is left, or to turn the SIM off when it is used up. It is an estimate, only the count of the operator is valid. The data plan comes with the next release

![SIM data usage page with totals for today, yesterday, this month and last month, and bar charts by hour, day and month](docs/images/data-usage.png)

*Status > Overview* rates the LTE signal and shows how it changed in the last 24 hours

![Mobile network section with ratings, limits and 24-hour charts for RSRP, RSRQ and SINR](docs/images/mobile-network.png)

*Both pictures show the real pages with example data. They are not measurements*

## What works

State on 28 December 2026, ENHANCED on 25.12.7. The [evidence register](docs/HARDWARE-CHECKLIST.md) has dates and limits for every item.

| Function | State |
|---|---|
| Boot from flash, settings kept after an upgrade | Works |
| Gigabit Ethernet, SSH, LuCI | Works |
| 5 GHz and 2.4 GHz access points, WPA2 and WPA3 | Works |
| Access point and Wi-Fi client on the same radio (repeater) | Works on 2.4 GHz, with a [known fault](#known-fault) when the joined Wi-Fi drops |
| LTE with a real SIM | Works. Tested with one operator |
| LTE reconnection after a stall | Worked once, on a real stall |
| LTE reconnection after the operator closes the connection | Works. Two tests and two real cases, back within about 20 seconds |
| Kernel modules and packages from the official OpenWrt server | Accepted by the package manager in a trial run |
| SMS page | Reading works. Sending not tested yet |
| WPS, WireGuard, SQM, Wi-Fi hours | Included, not tested in use on the router yet |
| New, not in v25.12.7: mwan3 for the change of connection, VPN and IPv6 with it, data plan of the SIM | [Tested in a virtual machine](docs/HARDWARE-CHECKLIST.md), not on the router yet |
| LEDs in ENHANCED | Work |
| The four [Quick setup](#quick-setup) choices | Each worked after its restart, one run of two to four minutes |
| SIM as the backup of a Wi-Fi, for the router and its devices | Works in two test runs, back within about 15 seconds. See [Quick setup](#quick-setup) |
| Stability | 3 days and 6 hours without a restart or a kernel error, with the known fault below. Longer use not tested yet |
| Full LTE speed, carrier aggregation | Not tested yet |
| Installation from the TP-Link web page, return to the TP-Link firmware | Not tested |

### Known fault

When the joined Wi-Fi drops the router for a few seconds, devices on the access point of the same radio can stay without network for several minutes, even after the link is back. In *Extend the home network* it happened at every one of 6 short losses between 28 and 31 December 2026: the link returned in about two seconds, the devices after 1 to 12 minutes. Turning the Wi-Fi of a device off and on should bring it back sooner

The code involved is the same in official OpenWrt 25.12.7, so both versions have it. The [fix from OpenWrt main](https://github.com/openwrt/openwrt/commit/282560ecfa379dd83a9906edd616adf158282604) is in the source of this repository and passed the [test in a virtual machine](docs/HARDWARE-CHECKLIST.md). It is not in the v25.12.7 images. The next release will have it, after a test on the router. With *SIM only* no Wi-Fi is joined, so it does not apply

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
| Devices cut off after a short loss of the joined Wi-Fi | See the [known fault](#known-fault). In the source, not in the v25.12.7 images | Taken from OpenWrt main, by Felix Fietkau |
| 5 GHz client limited to 80 MHz | The router could not join a network that also offers 160 MHz | Made here |
| Kernel settings of the official release | Kernel modules from the official server install only on a kernel with the same settings | Taken from the official 25.12.7 build |
| Waiting for a SIM | Without a SIM the modem was restarted about every 12 seconds | Made here |

### Only in ENHANCED

| Change | Why | Origin |
|---|---|---|
| [SMS and USSD page](#sms-and-ussd) in *Network > SMS and USSD* | The TP-Link firmware had it, OpenWrt does not | Page made here, on sms-tool from OpenWrt |
| WireGuard, SQM and Wi-Fi schedule | They replace the VPN, QoS and wireless schedule of the TP-Link firmware | From OpenWrt, unchanged |
| [Quick setup page](#quick-setup) in *Network > Quick setup* | The same steps in LuCI need several pages and some knowledge of networks | Made here, on LuCI forms |
| LTE status page with ratings and 24-hour charts, signal bars, band selection | LuCI shows none of this | Made here, using sms-tool. thezedt's modem notes informed the values |
| SIM data usage by hour, day and month, in *Status > Data usage* | See how much of the plan is used and, if wanted, turn the SIM off at the limit. Approximate | Page made here, totals counted by vnStat from OpenWrt |
| [Encrypted DNS](docs/ENHANCED.md#encrypted-dns), off by default, in *Services > HTTPS DNS Proxy* | The operator cannot read the DNS requests | https-dns-proxy from OpenWrt, unchanged. Quad9 as the only provider is a choice made here |
| Safe sharing of the modem port | Status reads and the connection could disturb each other | Made here |
| LTE reconnection | LTE can stop passing traffic while still connected | Watchcat from OpenWrt. It now follows the modem when it reconnects, made here |
| LTE as the backup connection | Cable first, then Wi-Fi, then SIM. Each one is checked for Internet, and the own Wi-Fi stays on while the joined one is missing | mwan3 from OpenWrt, not modified, and [mwan3-wifi-guard](https://github.com/massimomazzariol/mwan3-wifi-guard), made here |
| LAN, WAN and Wi-Fi LEDs | See [below](#leds-why-enhanced-differs-from-upstream) | Made here |
| [WPS/RESET button](#buttons) | OpenWrt restarts on a short press and erases the settings after five seconds, easy to do when looking for WPS | Made here, on the WPS script of OpenWrt. The complete `wpad-mbedtls` replaces the basic one, which has no WPS |
| Footstrap theme | Clearer menus, also on a phone | From the OpenWrt LuCI feed, unchanged |
| fastfetch at login | Version, uptime, temperature and memory at a glance. `touch /etc/profile.d/fastfetch.hush` turns it off | [fastfetch](https://github.com/fastfetch-cli/fastfetch) 2.73.1. Recipe by Valeriy Kosikhin, [proposed to OpenWrt](https://github.com/openwrt/packages/pull/27949), unchanged. The choice of lines is made here |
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

![Front LEDs as shown by ENHANCED](docs/images/banner.svg)

UPSTREAM follows the usual OpenWrt setup, taken from the MR600 V2. OpenWrt assigns one network device to a LED. The LAN LED is assigned to the `br-lan` bridge, which includes Wi-Fi, so it blinks without any cable. The WAN LED follows the Ethernet WAN port only and stays off on LTE. OpenWrt also blinks for every packet, and the small messages of a home network never stop, so the LED never rests. ENHANCED restores the meaning given in the [TP-Link user guide](https://static.tp-link.com/upload/manual/2022/202206/20220623/1910013017_Archer%20MR500(EU)_UG_REV1.0.0.pdf), pages 3 and 4:

| LED | UPSTREAM | ENHANCED |
|---|---|---|
| LAN | Follows the LAN bridge, Wi-Fi included, and blinks with traffic | On when a device is connected to a LAN port |
| WAN | Follows the Ethernet WAN port and blinks with traffic | On when any connection provides a default route: LTE, Ethernet WAN or a Wi-Fi client |
| Wi-Fi | Blinks with 5 GHz traffic | On when either radio is active |

In ENHANCED these three LEDs also show traffic. They stay steady below 10 KB/s, go dark for a moment about once per second above it, and about three times per second above 1 MB/s.

A small service, `mr500-leds`, checks the state every two seconds. The WAN LED shows that a connection is up. It does not prove that Internet access works. A LED configured in *System > LED Configuration* is left to the user

## Download

The images are in the [releases](https://github.com/massimomazzariol/mr500-openwrt/releases). Take the two files of one version, UPSTREAM or ENHANCED, and compare them with `SHA256SUMS`

| File | Use |
|---|---|
| `mr500-v25.12.7-...-initramfs-kernel.bin` | First installation only. Runs from RAM, through the serial console |
| `mr500-v25.12.7-...-sysupgrade.bin` | Installs OpenWrt from the running initramfs, and updates it later |

Updating within the same version keeps the settings. From ENHANCED to UPSTREAM do not keep them: UPSTREAM has no WPS and no encrypted DNS, and with those settings its Wi-Fi and its DNS do not start

There is no factory image, because installing from the TP-Link web page was never tested. The other files are the source code, the licenses and the build records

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

## Quick setup

*ENHANCED only.* *Network > Quick setup* turns the router into what you need where you are. Pick one of four choices, fill in the names and passwords, press *Save and restart* and wait two minutes

![Quick setup page with the current state at the top, the four choices, the Wi-Fi to join, the own Wi-Fi name and password and the APN](docs/images/quick-setup.png)

*The real page with example data*

| Choice | Use it when | Your devices | If the joined Wi-Fi or its Internet is gone |
|---|---|---|---|
| Wi-Fi with the SIM as backup | There is a Wi-Fi network and you want a safety net | Own network, own Wi-Fi name | The SIM takes over |
| Wi-Fi only | There is a Wi-Fi network and no SIM | Own network, own Wi-Fi name | No Internet until it returns |
| SIM only | There is only mobile coverage | Own network, own Wi-Fi name | Does not matter |
| Extend the home network | Devices must stay in the network of the home router, such as smart home devices | Network of the home router | No Internet until it returns |

**First time, or in a new place**

1. Connect a computer to a LAN port with a cable and open the router page. After a clean installation it is `192.168.1.1`
2. Open *Network > Quick setup*
3. Pick a choice. For Wi-Fi, press *Search networks*, wait about 20 seconds, select the network and type its password. For the SIM, type the APN of the operator
4. Choose the name and password of the router's own Wi-Fi, then press *Save and restart*
5. After two minutes connect to that Wi-Fi and open the address shown by the page. It is `192.168.50.1` when the router still had `192.168.1.1`, because most home routers use the same addresses

To extend a home network choose *Wi-Fi only* first. When the page shows it as connected, the fourth choice appears

**Good to know**

- **Give the router its own Wi-Fi name.** In the first three choices it makes a separate network. With the name of the joined Wi-Fi, phones would jump between two networks that look the same. Only *Extend the home network* can share the name
- **The change to the SIM is almost invisible.** In the test a 2.4 GHz device was back on the Internet after about 15 seconds when the joined Wi-Fi lost its Internet, and after about 10 seconds when that Wi-Fi disappeared. It kept its address, and devices that connected during the outage got one as usual. Calls and downloads in progress can still break, because the public address changes
- When the joined Wi-Fi returns, the router goes back to it by itself. The own Wi-Fi can drop for some seconds on the band in use
- In *Extend the home network*, a device that moves from the home router to this one can get a new address. Use a cable for a device that needs a fixed one
- A network that blocks ping looks like one without Internet, so the SIM is used there
- An Ethernet cable in the WAN port comes before Wi-Fi and SIM. If it has no Internet behind it, the devices move to the Wi-Fi or the SIM after about 30 seconds
- If something goes wrong, a cable in a LAN port reaches the router in the first three choices. The previous configuration is kept in `/root/before-quick-setup.tar.gz`
- A router with a setup that the page does not fully recognize is left alone, and the page says why

The [ENHANCED guide](docs/ENHANCED.md#standalone-router-and-wi-fi-repeater) explains what each choice changes

## Buttons

| Button | Press | UPSTREAM | ENHANCED |
|---|---|---|---|
| WIFI ON/OFF | Any | Turns both radios off or on, also the link to a joined Wi-Fi | The same |
| WPS/RESET | Short, under 3 seconds | Restarts the router when under 1 second | Lets one device join the Wi-Fi with WPS in the next two minutes |
| WPS/RESET | Long | 5 seconds or more erase the settings | 10 seconds or more erase the settings. The power LED blinks when the time is reached. Between 3 and 10 seconds nothing happens |

**Connect a device with WPS** (ENHANCED)

1. Press WPS/RESET briefly and let go
2. Within two minutes start WPS on the device, for example on a printer or a TV

WPS is on after [Quick setup](#quick-setup). It needs WPA2 or WPA2/WPA3, because it cannot hand out a WPA3-only network. Recent phones no longer have WPS

**Turn WPS off or on** (ENHANCED)

- In *Network > Quick setup*, tab *Advanced*, change *WPS button*, then press *Save and restart*
- Without a restart: *Network > Wireless*, *Edit* on each of the two access points, tab *Wireless Security*, *Enable WPS pushbutton, requires WPA(2)-PSK/WPA3-SAE*

**Turn the Wi-Fi off or on**

Press WIFI ON/OFF once. The choice is kept after a restart. If the Internet comes from a joined Wi-Fi, it stops too. While the Wi-Fi is off, a cable in a LAN port reaches the router

**Erase all settings**

1. With the router running, hold WPS/RESET. In ENHANCED hold it for at least 10 seconds, until the power LED blinks. In UPSTREAM 5 seconds are enough
2. Let go. The router restarts by itself. Do not cut the power
3. Connect a computer to a LAN port and open `192.168.1.1`. There is no password and the Wi-Fi is off, as after a clean installation

The same is in *System > Backup / Flash Firmware*, *Perform reset*. Save a backup on the same page first

## Setting up LTE

With ENHANCED, [Quick setup](#quick-setup) does this for you. By hand:

1. Insert the SIM with the router switched off
2. In LuCI open *Network > Interfaces > wwan0*. Enter the APN given by your operator, and the PIN if the SIM has one
3. Save and apply

**If LTE connects but no traffic passes, check the APN first.** With an empty APN the test SIM registered and received an address, but no traffic reached the Internet. It worked as soon as the APN was set.

The same page sets the PDP type (IPv4, IPv6 or both) and the network mode. The username and password fields have no effect on this modem, so an APN that requires them does not connect. OpenWrt writes the APN and starts the data call. It does not change the modem firmware or its USB mode.

The modem uses the Fibocom profile added to OpenWrt in `71118d6522`. A settings-keeping upgrade from the `20261009` images moves their DHCP-based `wwan0` to `ncm`. Customized settings are left alone

**eSIM:** the router is used with a SIM card in its slot. An eSIM plan needs a removable eSIM card (eUICC): load the plan on it with a phone or a USB reader, then insert it like a normal SIM and set the APN. Not tested here. OpenWrt has the `lpac` package to manage such cards. The modem knows the commands it uses, but nobody has tried it with a card

### Set the time zone for the data usage charts

*ENHANCED only.* OpenWrt starts in UTC, so the hours, days and months in *Status > Data usage* would not change at your midnight

In *System > System* choose your *Timezone*, then save and apply. No restart is needed. Do this at the first setup: traffic counted before the change stays under the old hours

## SMS and USSD

*ENHANCED only.* *Network > SMS and USSD* reads, sends and deletes the messages on the SIM, and sends codes such as those that show the credit

![SMS page with two example messages, a form to send one and the answer to a USSD code](docs/images/sms.png)

*The real page with example data*

- Write the number with the country code, for example `+39`. Service numbers of 3 to 5 digits work as they are
- One message has up to 160 plain characters, without accents. Received messages can have accents and any length
- The SIM often holds only 50 messages. Delete old ones, because new ones do not arrive when it is full
- The operator may charge for messages, and some codes change paid services

## Coming from the TP-Link firmware

Where the functions of the original firmware (compared with version 1.7.0) are now. Paths are menus of LuCI, the OpenWrt web page

| TP-Link function | UPSTREAM | ENHANCED |
|---|---|---|
| Quick setup, 3G/4G and Wi-Fi router modes, backup of the connection | By hand in *Network > Interfaces* | *Network > Quick setup* |
| APN, SIM PIN | *Network > Interfaces > wwan0* | The same, the APN also in Quick setup |
| Signal, data statistics, band | - | *Status > Overview*, *Status > Data usage*, [band command](docs/ENHANCED.md#band-control) |
| SMS, USSD | - | *Network > SMS and USSD* |
| Wi-Fi name, password, channel | *Network > Wireless* | The same, name and password also in Quick setup |
| Guest network | By hand: [OpenWrt guide](https://openwrt.org/docs/guide-user/network/wifi/guestwifi/start) | The same |
| Wireless schedule | Install `luci-app-wifischedule` | *Services > WiFi Schedule* |
| WPS, Wi-Fi and reset buttons | [Buttons](#buttons) | [Buttons](#buttons) |
| LED off and night mode | One LED at a time in *System > LED Configuration* | The same |
| LAN address, DHCP, reserved addresses | *Network > Interfaces > lan*, *Network > DHCP and DNS* | The same |
| Port forwarding, port triggering, DMZ, access control, IPv6 firewall | *Network > Firewall*. Port triggering does not exist | The same |
| Parental control | Rules with days and hours in *Network > Firewall > Traffic Rules* | The same |
| UPnP | Install `luci-app-upnp` | The same |
| Dynamic DNS | Install `luci-app-ddns` | The same |
| QoS | Install `luci-app-sqm` | *Network > SQM QoS* |
| OpenVPN server | Install `luci-app-openvpn` and `openvpn-openssl` | The same, or WireGuard in *Network > Interfaces > Add new interface* |
| PPTP server | Left out, it is not secure | Left out |
| Backup, restore, update, log, time, password, HTTPS | *System* and *Status > System Log* | The same |
| Restart at fixed times | A line in *System > Scheduled Tasks* | The same |
| Other languages | Install the package of the language, for example `luci-i18n-base-it` | The same. The pages made here are in English |
| OneMesh, TP-Link cloud, Tether app, TR-069 | Do not exist, they are services of TP-Link or of the operator | Do not exist |

**Install a package:** open *System > Software*, press *Update lists*, type the name in *Filter* and press *Install*. Packages do not survive an upgrade of the firmware, their settings do

**VPN and SIM:** most operators do not give the SIM a public address, so a VPN server on this router cannot be reached from outside through the SIM. A VPN from this router to a server elsewhere works

## Build it yourself

[Build instructions](docs/BUILD.md) start from the official v25.12.7 tag. The [lock file](sources.lock.json) pins every source. The board ID is `tplink,mr500-v1-eu`. Firmware is limited to 15,872 KiB by the [protected layout](docs/HARDWARE-AND-GEOMETRY.md), which keeps this unit's factory data out of reach. Official OpenWrt images and the attended upgrade service do not support this profile. Keep signing keys private.

## Credits

[thezedt](https://github.com/thezedt/mr500v1-openwrt) for the MR500 work, [kristofer84](https://github.com/kristofer84/archer-mr600-openwrt) for the MR600 build kit, and the OpenWrt and mt76 authors. See the [full credits](docs/CREDITS-AND-PROVENANCE.md). To help, read [how to contribute](CONTRIBUTING.md). The [read-only diagnostic](docs/DIAGNOSTIC.md) is separate from the firmware

## License

Copyright 2026 Massimo Mazzariol, https://github.com/massimomazzariol/mr500-openwrt

Project scripts and documentation are GPL-2.0-only. Files with their own notice, such as the GPL-2.0-or-later device tree, keep it. See [licenses and corresponding source](docs/LICENSING.md)