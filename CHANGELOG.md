# Release notes

## Not released yet

Patch 006, for both versions: when a joined Wi-Fi drops the router for about a second, OpenWrt stops and starts the access points of that radio. The driver forgets the connected devices, but hostapd kept them in its list and did not tell them, so they stayed without network for several minutes. They are now told to connect again. The change comes from OpenWrt main, by Felix Fietkau. Tested in a virtual machine. An image with it runs on the router since 2027-01-01, but the fault has not been tested there yet.

ENHANCED now uses mwan3 from OpenWrt, not modified, to change between cable, joined Wi-Fi and SIM, with the page *Network > MultiWAN Manager*. New: a cable without Internet behind it no longer blocks the change. [mwan3-wifi-guard](https://github.com/massimomazzariol/mwan3-wifi-guard) keeps the own Wi-Fi on while the joined one is gone. Together they replace the service `mr500-uplink`. Quick setup switches them, and settings kept from an older image are converted at the first boot. Tested in a virtual machine, not on the router yet.

With mwan3, a WireGuard VPN for all traffic now really carries all traffic and changes connection with the devices. mwan3 alone sends everything past it. IPv6 is refused at once when the cable has no Internet, so devices do not wait. The cable gets route metric 5, because a VPN has 0. Tested in a virtual machine.

New in *Status > Data usage*: the data plan of the SIM with its renewal day. The page shows how much is used and can turn the SIM off until the renewal. The count is an estimate.

Building ENHANCED in the tree of UPSTREAM could put every CA certificate in the image twice. `enhance.py` now removes that package folder first. The v25.12.7 images are not affected.

The documentation was read again from start to end. The installation guide now has every step. Outdated statements about sensors, modem and failover are corrected.

## v25.12.7

First release with images tested on hardware, on one router. Both sysupgrade images were installed clean and checked. The two initramfs images were not started. It contains everything listed below. The older notes keep the state of their day.

ENHANCED now shows a summary of the system at login, made by fastfetch 2.73.1, in place of the banner and of the table of apk commands. The recipe is the one proposed to OpenWrt in [openwrt/packages#27949](https://github.com/openwrt/packages/pull/27949). The records of earlier candidates moved out of the repository and stay in its history.

## Faster return of the SIM connection in ENHANCED

On 2026-12-28 the mobile network closed the connection twice, exactly four hours after it started, and Watchcat brought it back only after 15 minutes. A hotplug script now reconnects a few seconds after such a loss. Watchcat still covers a connection that is up but does not work. The cron job of the LTE status no longer writes a line per minute, which had filled half of the system log.

## Kernel modules from the official server, SMS, WireGuard, SQM and Wi-Fi schedule

Both images now use the kernel settings of the official 25.12.7 build and get the same kernel fingerprint, `056a353a2942e6b1168b526f60e3c1e1`. Kernel packages of the official server, for example for VPN and QoS, were refused before. The build stops if the fingerprint differs. ENHANCED adds a page for SMS and USSD, and WireGuard, SQM and Wi-Fi schedule from OpenWrt, all off until configured.

## Buttons, WPS and Footstrap

The WIFI ON/OFF button did nothing in both images: its key code, KEY_WLAN, has no handler in OpenWrt. It is now KEY_RFKILL, which turns both radios off or on. In ENHANCED a short press of WPS/RESET starts WPS and ten seconds restore the defaults, where OpenWrt restarts on a short press and resets after five seconds. WPS needs the complete wpad-mbedtls, which replaces wpad-basic-mbedtls. Quick setup turns WPS on for both access points, except for WPA3-only ones. ENHANCED starts with the Footstrap theme from the LuCI feed. A theme chosen later is kept.

## relayd without local patches in ENHANCED

The two relayd patches, openwrt/relayd#1 and #2, are gone and both pull requests are closed. With two repeaters in a row, the first patch stopped clients of the second one from getting an address. The fault they worked around is in the rt2x00 Wi-Fi driver of another router: see [openwrt/openwrt#27949](https://github.com/openwrt/openwrt/pull/27949). ENHANCED now builds the official relayd source. Only the `ipaddr_network` addition to its start script stays. UPSTREAM does not include relayd and is unchanged.

## Local LED behaviour for ENHANCED

The LAN LED blinked with Wi-Fi traffic because it followed the whole LAN bridge, and the WAN LED stayed off on LTE. A new service, mr500-leds, restores the meaning in the TP-Link user guide: LAN for a connected cable, WAN for any active uplink and Wi-Fi for an active radio. The LEDs are steady while the network is quiet, blink calmly from 10 KB/s and faster from 1 MB/s. On first boot the two unchanged board assignments are removed. Custom LED assignments are kept. UPSTREAM is unchanged. The [README](README.md) explains the reasons. On the router the service gave the expected states with an LTE session, an active Wi-Fi and no LAN cable. The LAN LED followed a cable link going up and down.

## Local fix for the 5 GHz multicast stall in both images

On MT7663 the access point could stop sending all broadcast and multicast frames until the radio was restarted. mt76 commit `7474835fe8a8` by Facundo Karanik fixes this and is now carried unchanged as patch 0303. With multicast-to-unicast conversion off, the previous driver stalled after about three minutes. The patched one ran for one hour without a stall. The wireless defaults of the image are unchanged.

## Local Wi-Fi repeater and no-SIM fixes for both images

On a radio that is also a Wi-Fi client, an access point added or changed by a settings reload never came on air until the radio was restarted. Three OpenWrt main commits by Felix Fietkau fix this in hostapd and are now backported as patch 004. An x86 virtual machine and the router showed the fault with the stock package. With the fixed one, 18 of 18 cases passed in the virtual machine and 10 of 10 on the router. The fixed program was mounted temporarily and no image was flashed.

Without a SIM, netifd restarted the modem about every 12 seconds. Patch 005 makes ncm wait while the modem reports that no SIM is inserted and check again every 30 seconds. The wait was tested on the router without a SIM. A real SIM was tested later the same day. The local packages have release numbers one above the official ones.

## Local first-boot defaults for ENHANCED

LTE now has route metric 20, so Ethernet WAN or a Wi-Fi client uplink is preferred when both are up. dnsmasq answers from expired cache entries while refreshing them. The default host name is mr500v1 and umdns answers for mr500v1.local. Values already configured are kept. relayd accepts ipaddr_network, so the router stays reachable at its upstream address in repeater mode. The [profile guide](docs/ENHANCED.md) describes the standalone and repeater setups. Failover was tested on 2026-12-26. Archived images do not contain these defaults.

## Local LTE recovery and status fixes for ENHANCED

Watchcat resolved @wwan0 once at startup. If the modem attached later, probes followed the default route and a working Ethernet WAN could hide an LTE outage. ENHANCED now restarts a running Watchcat when wwan0 comes up. The router log showed the failed resolution on 2026-12-23. On 2026-12-25 it recovered one real LTE stall on the router.

Without a SIM the retrying NCM setup held the AT lock almost continuously, so the sampler never wrote the offline state. A lost connection could therefore leave old status and LEDs in place. The sampler now publishes offline without the lock. Archived images do not contain either fix.

## Local MT7663E update for OpenWrt 25.12.7

Both profiles now build kmod-mt7615-common r5. PCIe MT7663 no longer advertises 160 MHz or 80+80 MHz. Hardware testing confirmed VHT80 association with a 160 MHz AP and WPA2 connectivity after the station credential was corrected. The module was tested on ENHANCED. The rebuilt images have separate offline checks and have not been flashed. The archived RC1 images remain unchanged.

## MR500 port RC1 on stable OpenWrt v25.12.7 · 2026-12-21

RC1 identifies the port only. [ENHANCED](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/enhanced/validation.json) now ships as an independent initramfs, factory and sysupgrade set with 185 installed packages. The [profile guide](docs/ENHANCED.md) describes the LTE and recovery behavior. The [signed feed index and APK checksums](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/enhanced/APK-SHA256SUMS) cover 15 packages including coordinated comgt-ncm.

Local UPSTREAM build completed on Ubuntu 24.04 with GCC 14.3.0 and musl. [Validation](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/validation.json) covers the 8,174,785-byte initramfs, 16,252,928-byte factory and 8,389,209-byte sysupgrade. The 7.5 MiB overlay estimate is before JFFS2 overhead. All three images share the same DTB. Four malformed fixtures were rejected. No hardware testing on this version.

The earlier [trial feed](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/ENHANCED-SHA256SUMS) contains nine APKs including dependencies. Its signed repository index was checked with the build public key. An offline install into an extracted root with scripts disabled succeeded. Individual APK files are not separately signed. Keep the feed isolated from other builds because patched package names and versions match the base recipes.

Source candidate for review. No hardware qualification or publication. [OpenWrt changes](https://github.com/openwrt/openwrt/compare/v25.12.6...v25.12.7) include Linux 6.12.122, wireless association changes and a separate mt7915 fix. Updated firmware-utils and four feeds. Video, mt76 and relayd source pins remain unchanged. The two device patches still apply. The MT7663 correction is carried separately. The build now rejects missing seed options and missing images.

## 25.12.6 · hardware trial 2026-12-20

Linux 6.12.112, r33311-981c978eff. The initramfs and sysupgrade images passed limited tests. Factory remains untested. See the [checklist](docs/HARDWARE-CHECKLIST.md) and [checksums](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.6/SHA256SUMS).

The October r36880 snapshot remains historical. Its metadata and license evidence apply only to that release.
