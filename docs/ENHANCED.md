# ENHANCED operation and limits

Use the [matching image set](../releases/25.12.7-rc1/README.md). All functions below are experimental. A clean configuration is assumed. Back up settings first. Retaining configuration can preserve an old Watchcat rule or an obsolete LED assignment. Check those before enabling LTE. The standalone feed contains packages, while the firmware also installs the integration files.

## Standalone router and Wi-Fi repeater

A clean installation is a standalone router: DHCP and DNS on the LAN, NAT on Ethernet WAN and LTE. On first boot ENHANCED sets metric 20 on wwan0, so Ethernet WAN or a Wi-Fi client uplink is preferred when both are up. LTE takes over when the preferred default route disappears. An uplink that stays up without Internet access does not trigger a switch. dnsmasq also gets `use-stale-cache`: it answers from expired entries and refreshes them. The host name becomes `mr500v1` and umdns answers for `mr500v1.local` on the LAN. Existing values for all three options are kept. Rename one unit if two share a network. On 2026-12-26 LTE took over within 10 seconds when the Wi-Fi uplink went down, and traffic returned to it within 10 seconds. This covers the router and clients in its own subnet. Devices bridged by relayd use the upstream router as their gateway and do not switch.

For a repeater, join the upstream Wi-Fi in *Network > Wireless > Scan*, name the new network `wwan` and assign it to the `lan` firewall zone. The LAN address must be in a different subnet from the upstream network. Then use a wired connection and run:

```sh
uci set network.repeater=interface
uci set network.repeater.proto='relay'
uci add_list network.repeater.network='lan'
uci add_list network.repeater.network='wwan'
uci set network.repeater.ipaddr_network='wwan'
uci add_list umdns.@umdns[0].network='wwan'
uci add_list firewall.@zone[0].network='repeater'
uci set dhcp.lan.ignore='1'
uci set network.wwan0.auto='0'
uci commit
service watchcat disable
reboot
```

Check first that `firewall.@zone[0]` is the `lan` zone. Clients then receive addresses and usually DNS from the upstream router, so the local DNS cache does not affect them. `ipaddr_network` is a local addition to the relayd init script: it passes the current address of `wwan` to relayd, so LAN clients can reach the router at that address. The changes to `dhcp.lan`, `wwan0` and Watchcat stop the second DHCP server, the LTE connection attempts and the LTE recovery. This bridge relays IPv4 only. To manage the router afterwards, use `mr500v1.local`, the address it receives from the upstream network or a static address in the LAN subnet.

Flow offload stays disabled. Do not combine it with SQM. The hardware engine of the MT7621 only forwards between Ethernet ports: the kernel driver refuses flows that leave through the USB modem, and the Wi-Fi drivers of this board do not support the wireless path (WED). It can help only with an Ethernet WAN, which has not been measured here. Software offload can be tried by hand with an Ethernet WAN or a fast LTE link.

## LTE status

netifd and comgt-ncm remain responsible for the data connection. The native Fibocom profile sets PDP context and mode. No ModemManager, 3ginfo-lite poller, modem initialization daemon or independent AT recovery loop runs. NCM setup and teardown acquire an exclusive flock. A busy sampler skips its turn, except that it publishes the offline state without the lock when wwan0 is down. The reader also checks the configured control device, protocol, USB identity 2cb7:0a05 and presence of the coordinated NCM script. A different USB mode or updated stock NCM script can disable sampling.

On interface events and once per minute via cron, sms-tool reads GTCCINFO and GTCAINFO. LuCI Status > Overview and the LEDs consume the same sample. `mr500-lte status` prints timestamp, radio state, primary band, secondary band, RSRP in dBm, RSRQ in dB and SINR in dB. A dash means unavailable. Check the timestamp before relying on the sample. The cache is in volatile storage. It excludes cell, subscriber and modem identifiers.

LuCI rates RSRP, RSRQ and SINR with the LTE limits of the [Teltonika recommendations](https://wiki.teltonika-networks.com/view/Mobile_Signal_Strength_Recommendations). They are a general guide, not limits of this modem. One sample every five minutes is kept for the 24-hour charts, in RAM, so the charts start empty after a restart.

## SIM data usage

vnStat counts the traffic of `usb0`, the modem interface. LuCI shows it in *Status > Data usage*. The database is in `/etc/vnstat` on flash, is saved every 15 minutes and is kept by an upgrade that keeps settings. A power cut loses at most the last 15 minutes. Days and months follow the time zone in *System > System*. If the plan does not renew on the first of the month, set `MonthRotate` in `/etc/vnstat.conf`. The operator may count differently, so treat the totals as an estimate.

Three signal LEDs indicate RSRP below -110 dBm, from -110 to below -95, or at least -95 with one, two or three bars respectively. Missing measurements clear the bars. The 4G lamp is steady for a primary carrier without an active secondary report. A state-2 secondary carrier produces a short dark pulse every second for 4G+. Unknown and offline states clear the lamp. Explicit LED assignments in UCI take precedence. These thresholds and flash patterns are local choices.

The `mr500-leds` service drives the LAN, WAN and Wi-Fi LEDs separately from the modem sample. The [README](../README.md#leds-why-enhanced-differs-from-upstream) explains how and why they differ from UPSTREAM.

## AT coordination verified offline on 2026-12-21

The [NCM patch](../profiles/optional/lte/ncm.patch) opens /var/run/mr500-at.lock on descriptor 9 and takes a blocking exclusive lock before setup and teardown. It also releases the lock while setup sleeps between two checks for a SIM. Removing those lines reproduces UPSTREAM ncm.sh, which includes patch 005, exactly. The manufacturer, PIN, APN, PDP and dynamic DHCP paths are unchanged. Watchcat requests an interface restart through the normal network path.

The sampler and band commands take the same exclusive lock without waiting. A sampler that finds wwan0 down needs no AT traffic and skips the lock. If netifd gives no clear up or down answer, it keeps the previous sample. Samples run one at a time under a separate lock. Without a SIM, setup now waits and takes the lock only for a short check every 30 seconds. Before patch 005 netifd retried setup about every 13 seconds and held the lock almost continuously. Contention returns status 1 before opening the modem. Retry a manual operation later. The band read, write and verification share one critical section. After a band change restart the connection with `ifdown wwan0; ifup wwan0`: on the test unit it stayed up without passing traffic. Sampling replaces /var/run/mr500-lte by rename and updates LEDs from the same parsed values. Status and LuCI read the cache without AT traffic. A skipped sample leaves the previous timestamp in place.

With the extracted MIPS BusyBox under QEMU, a held test lock delayed both NCM operations. Releasing it produced the same NO_DEVICE result as UPSTREAM with a missing device fixture and stubbed netifd callbacks. The lock could be reacquired after exit. Both sample and bands 3 exited busy with the lock held, before the offline exception was added. Paths and board identity were supplied by the test harness.

The lock is advisory, shared by all NCM interfaces and has no wait timeout. An inherited descriptor can prolong the lock. Other protocols, manual AT tools and independent modem managers can bypass it. A stock NCM replacement lacks the lock marker and disables coordinated reads. These tests do not establish live attach, reconnect timing, absence of stalls or correct LED operation.

## Band control

Use a wired management connection. Band changes can disconnect the modem and may persist across boots. Record the original modem settings before a change. Do not issue AT requests from another tool while netifd controls the port.

```sh
mr500-lte bands
mr500-lte bands 3 20
mr500-lte bands auto
```

The first command reads the current selection. The second requests B3 and B20 and the last requests automatic selection. The command accepts only 1, 3, 5, 7, 8, 20, 28, 38, 40 and 41. This list reflects the reference integration. It cannot establish local operator or modem support. GTACT preserves the first three mode fields. The modem may normalize the readback. A mismatch is reported as unconfirmed and does not roll back a write. No band selection is forced at boot. Band selection does not guarantee carrier aggregation.

## Recovery and diagnostics

Watchcat uses restart_iface on @wwan0. The sample configuration sends IPv4 ICMP probes to 1.1.1.1 and 9.9.9.9 every minute with a 15-minute failure window and timer reset. No router reboot is configured. Change or disable probes in LuCI Services > Watchcat if the operator blocks ICMP, IPv6 alone is available or probing external hosts is unsuitable. Watchcat resolves the device only when it starts and falls back to default routing if wwan0 is not up yet. The interface hotplug script therefore restarts a running Watchcat on each wwan0 ifup, which also starts a new failure window. On 2026-12-25 it recovered one real LTE stall on the router. Recovery without another uplink has not been tested.

Use htop for OS-reported meters and iperf3 for controlled throughput tests. No throughput server is enabled by this profile. Configure a relay bridge explicitly when needed.

## Attribution and licensing

The [thezedt FG621 observations](https://github.com/thezedt/mr500v1-openwrt/tree/6040243/lte-advanced/usr_share) informed the field positions, measurement conversions, secondary-carrier state and band numbering. The sampler, locking, status display and LED policy are local implementations. The [kristofer84 build kit](https://github.com/kristofer84/archer-mr600-openwrt/tree/abe63ff/build-kit) informed the repeatable build and unattended connection review. No third-party firmware, helper packages, calibration templates or MR600 port assignments were imported.

Feed recipes declare Apache-2.0 for sms-tool and the two additional LuCI applications/protocols, GPL-2.0 for relayd and Watchcat, GPL-2.0-or-later for htop and comgt, BSD-3-Clause for iperf3, MIT for ncurses and GCC runtime exceptions for libatomic. Keep lm-sensors' GPL/LGPL notices and both the sysfsutils command GPL and library LGPL notices. The NCM patch follows comgt licensing. Local integration code follows the project license. A complete corresponding-source and binary notice bundle remains required before public release.
