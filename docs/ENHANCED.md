# ENHANCED operation and limits

Use the ENHANCED files of the [release](https://github.com/massimomazzariol/mr500-openwrt/releases). All functions below are experimental. A clean configuration is assumed. Back up settings first. Retaining configuration can preserve an old Watchcat rule or an obsolete LED assignment. Check those before enabling LTE.

## Standalone router and Wi-Fi repeater

A clean installation is a standalone router: DHCP and DNS on the LAN, NAT on Ethernet WAN and LTE. On first boot ENHANCED sets metric 20 on wwan0, so Ethernet WAN or a Wi-Fi client uplink is preferred when both are up. mwan3 moves the devices to the next connection when one is gone or has no Internet, see below. dnsmasq also gets `use-stale-cache`: it answers from expired entries and refreshes them. The host name becomes `mr500v1` and umdns answers for `mr500v1.local` on the LAN. Existing values for all three options are kept. Rename one unit if two share a network.

*Network > Quick setup* switches between the four uses described in the [README](../README.md#quick-setup). It edits the normal OpenWrt configuration, so every value stays visible in the other LuCI pages:

| Setting | With SIM backup | Wi-Fi only | SIM only | Extend the home network |
|---|---|---|---|---|
| Wi-Fi client (`wwan`) | On, `wan` zone, metric 10 | On, `wan` zone, metric 10 | Off | On, `lan` zone |
| SIM (`wwan0`) | On, metric 20 | Off | On, metric 20 | Unchanged |
| DHCP server on the LAN | On | On | On | Off |
| relayd bridge (`network.repeater`) | Off | Off | Off | On |
| mwan3 watches | Cable, Wi-Fi, SIM | Cable, Wi-Fi | Cable, SIM | Nothing |
| mwan3-wifi-guard | On | On | Off | Off |
| umdns name | LAN | LAN | LAN | LAN and `wwan` |

In all four, one access point per radio gets the chosen name and password. WPA2/WPA3 mixed mode is set unless a secure mode is already in use. The page first saves a backup in `/root/before-quick-setup.tar.gz`, then applies everything in one step and restarts, without the timed rollback of LuCI: the address of the browser changes in most cases, so that rollback would undo every change. Restore it with `sysupgrade -r /root/before-quick-setup.tar.gz` and a restart. It holds passwords and a new run overwrites it.

Two packages switch between the connections:

- [mwan3](https://openwrt.org/docs/guide-user/network/wan/multiwan/mwan3) of OpenWrt, not modified. It pings 1.1.1.1 and 9.9.9.9 through each connection and uses the first one that works: cable, joined Wi-Fi, SIM. After a change it clears the connection table, so that devices reconnect at once. The cable and the Wi-Fi are checked every five seconds, the SIM once a minute to save data. The settings are in */etc/config/mwan3*, in LuCI in *Network > MultiWAN Manager*. All connections are watched with IPv4, the cable with IPv6 too.
- [mwan3-wifi-guard](https://github.com/massimomazzariol/mwan3-wifi-guard), made for this project. OpenWrt stops the access points of a radio while the Wi-Fi client on that radio searches for its network. This is by design: both must share one channel. When the joined Wi-Fi is gone, this service pauses the client, so the access point stays on and the devices can use the SIM. It looks for the network every 30 seconds and joins when it hears it.

Both write their messages to the system log. Quick setup changes only the `enabled` options of mwan3. In the bridge all of them are off. What was tested is in the [test register](HARDWARE-CHECKLIST.md), until now only in a virtual machine.

Good to know:

- IPv6 works through the cable only. When the cable has no Internet, IPv6 is refused at once and the devices continue with IPv4. IPv6 from another connection, for example a tunnel, needs its own interface in mwan3
- A VPN for all traffic keeps all traffic while it is up, and WireGuard changes connection together with the devices. mwan3 alone sends everything past such a VPN. When the VPN is switched off, the traffic leaves without it, as in OpenWrt without mwan3: this is not a kill switch
- Slow is not gone: a connection that works badly stays in use. The quality check of mwan3 is off, because a full line looks like a broken one. SQM is the better tool there

In the bridge, clients receive addresses and DNS from the upstream router and use it as their gateway, so there is no LTE backup for them and the local DNS cache is not used. relayd relays IPv4 only. `ipaddr_network` is a local addition to the relayd init script: it passes the current address of `wwan` to relayd, so LAN clients can reach the router at that address or at `mr500v1.local`. If the upstream Wi-Fi is gone, use a static address in the LAN subnet and a cable.

Flow offload stays disabled. Do not combine it with SQM. The hardware engine of the MT7621 only forwards between Ethernet ports: the kernel driver refuses flows that leave through the USB modem, and the Wi-Fi drivers of this board do not support the wireless path (WED). It can help only with an Ethernet WAN, which has not been measured here. Software offload can be tried by hand with an Ethernet WAN or a fast LTE link.

## LTE status

netifd and comgt-ncm remain responsible for the data connection. The native Fibocom profile sets PDP context and mode. No ModemManager, 3ginfo-lite poller, modem initialization daemon or independent AT recovery loop runs. NCM setup and teardown acquire an exclusive flock. A busy sampler skips its turn, except that it publishes the offline state without the lock when wwan0 is down. The reader also checks the configured control device, protocol, USB identity 2cb7:0a05 and presence of the coordinated NCM script. A different USB mode or updated stock NCM script can disable sampling.

On interface events and once per minute via cron, sms-tool reads GTCCINFO and GTCAINFO. LuCI Status > Overview and the LEDs consume the same sample. `mr500-lte status` prints timestamp, radio state, primary band, secondary band, RSRP in dBm, RSRQ in dB and SINR in dB. A dash means unavailable. Check the timestamp before relying on the sample. The cache is in volatile storage. It excludes cell, subscriber and modem identifiers.

LuCI rates RSRP, RSRQ and SINR with the LTE limits of the [Teltonika recommendations](https://wiki.teltonika-networks.com/view/Mobile_Signal_Strength_Recommendations). They are a general guide, not limits of this modem. One sample every five minutes is kept for the 24-hour charts, in RAM, so the charts start empty after a restart.

## Encrypted DNS

https-dns-proxy sends the DNS requests to [Quad9](https://quad9.net/privacy/policy/) over HTTPS. It is installed but switched off. Turn it on in *Services > HTTPS DNS Proxy*, or run:

```sh
service https-dns-proxy enable
service https-dns-proxy start
nslookup -type=txt proto.on.quad9.net 127.0.0.1
```

The last command must answer `doh`. The operator can no longer read the DNS requests, but it still sees the addresses you connect to and often the site name. Quad9 sees the requests, says it does not record IP addresses, and blocks known malicious sites. Another provider can be chosen in LuCI.

While it is on, `force_dns` also redirects LAN clients that ask another DNS server on port 53. Port 853 is left open, so a phone with its own private DNS keeps working. The package's test query to its author's site after each start is switched off. In repeater mode clients use the DNS of the upstream router, and the redirect has not been tested there.

If Quad9 cannot be reached, names stop resolving until the service is stopped. After a restart of the service, stopping it can leave `127.0.0.1#5053` in the dnsmasq servers. Names still resolved in that state.

A settings backup does not contain the on or off state of the service. After restoring one on a clean installation, run the two commands above again, or the router itself cannot resolve names.

## SMS and USSD

`mr500-lte sms` prints the messages on the SIM, `sms send NUMBER TEXT` sends one, `sms delete INDEX` deletes one and `ussd CODE` sends a code. *Network > SMS and USSD* uses these commands. They take the same lock as the connection setup and give up after five seconds when the modem is busy, for example while it searches for a network. sms-tool prints Latin-1 letters and has no euro sign: the page corrects both. It cannot send accents or messages in several parts.

## WireGuard, SQM and Wi-Fi schedule

All three come from OpenWrt and do nothing until configured.

- WireGuard: *Network > Interfaces > Add new interface*, protocol *WireGuard VPN*
- SQM: *Network > SQM QoS*. Set the interface of the uplink and speeds a little below the real ones. Speeds over LTE change, so test them. SQM uses the processor for every packet
- Wi-Fi schedule: *Services > WiFi Schedule*. It turns both radios off, which also drops a joined Wi-Fi. With the SIM as backup the router stays online

## SIM data usage

vnStat counts the traffic of `usb0`, the modem interface. LuCI shows it in *Status > Data usage*. The database is in `/etc/vnstat` on flash, is saved every 15 minutes and is kept by an upgrade that keeps settings. A power cut loses at most the last 15 minutes. Days and months follow the time zone in *System > System*. The operator may count differently, so treat the totals as an estimate.

The same page can hold the data plan: gigabytes per month, renewal day (1 to 28) and what happens when it is used up. *Only show it* is the default. *Turn the SIM off until the renewal* stops the SIM, and Watchcat with it, and starts both again on the renewal day. **It is not exact.** The router and the operator count in different ways, and use of the SIM in another device is missing, so enter a little less than the real plan.

`mr500-plan` checks it every minute, without modem access. It adds the days of vnStat since the renewal and what `usb0` counted after the last save, with 1 GB as 1000 MB. After a start the SIM can be on for five minutes even with a used up plan, so that the clock is set before the decision. The setting is in `/etc/config/mr500`, the result in `/var/run/mr500-plan`.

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

When the network closes the SIM connection, `/etc/hotplug.d/iface/90-mr500-lte` connects again after five seconds. It leaves alone an interface stopped or restarted on purpose, and a connection that was up for less than two minutes. Watchcat handles the other cases.

Watchcat uses restart_iface on @wwan0. The sample configuration sends IPv4 ICMP probes to 1.1.1.1 and 9.9.9.9 every minute with a 15-minute failure window and timer reset. No router reboot is configured. Change or disable probes in LuCI Services > Watchcat if the operator blocks ICMP, IPv6 alone is available or probing external hosts is unsuitable. Watchcat resolves the device only when it starts and falls back to default routing if wwan0 is not up yet. The interface hotplug script therefore restarts a running Watchcat on each wwan0 ifup, which also starts a new failure window. On 2026-12-25 it recovered one real LTE stall on the router. Recovery without another uplink has not been tested.

At login `fastfetch` shows a summary of the system in place of the OpenWrt banner and of the table of `apk` commands. Its lines are in `/etc/fastfetch/config.jsonc`. To turn it off, run `touch /etc/profile.d/fastfetch.hush`. To see the table again, remove `/etc/profile.d/apk-cheatsheet.hush`.

Use htop for OS-reported meters and iperf3 for controlled throughput tests. No throughput server is enabled by this profile. Configure a relay bridge explicitly when needed.

## Attribution and licensing

The [thezedt FG621 observations](https://github.com/thezedt/mr500v1-openwrt/tree/6040243/lte-advanced/usr_share) informed the field positions, measurement conversions, secondary-carrier state and band numbering. The sampler, locking, status display and LED policy are local implementations. The [kristofer84 build kit](https://github.com/kristofer84/archer-mr600-openwrt/tree/abe63ff/build-kit) informed the repeatable build and unattended connection review. No third-party firmware, helper packages, calibration templates or MR600 port assignments were imported.

The Wi-Fi schedule recipe names the PRPL license, with a permissive text in its LICENSE file, and wireguard-tools and sqm-scripts are GPL-2.0. Other feed recipes declare Apache-2.0 for sms-tool, the two additional LuCI applications/protocols and the Footstrap theme, GPL-2.0 for relayd and Watchcat, GPL-2.0-or-later for htop and comgt, BSD-3-Clause for iperf3, MIT for fastfetch, MIT for ncurses and GCC runtime exceptions for libatomic. Keep lm-sensors' GPL/LGPL notices and both the sysfsutils command GPL and library LGPL notices. The NCM patch follows comgt licensing. Local integration code follows the project license. The corresponding source and the notices are attached to each release.
