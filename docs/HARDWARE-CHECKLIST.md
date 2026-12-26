# Hardware and release checklist

Each section fixes the date, firmware and evidence for all its rows. PASS applies only to the named observation. Append new dated results without overwriting earlier trials.

## 2026-12-26 · ENHANCED with the new LuCI pages and vnStat · repeater, real SIM

Installed over Wi-Fi with settings kept (`sysupgrade` SHA256 starts with 311ba9ba). Checked about two minutes after the first boot.

| Check | Result | Observation and limit |
|---|---|---|
| Settings backup with the vnStat folder, before | FAIL once | A short-lived database file vanished during the backup. Nothing was installed. |
| Same, keeping only the database file | PASS 3/3 | Repeated right after restarting vnStat. |
| Sysupgrade with settings | PASS once | Back online in about two and a half minutes. The new files run from the image. |
| Home network, both access points, LTE | PASS | No kernel errors. The PC reached the Internet over the router's Wi-Fi. |
| Traffic totals after the upgrade | PASS | The totals and the start date were kept. |
| Long-term stability, clean install, recovery, buttons | NOT TESTED | |

## 2026-12-26 · base, then ENHANCED, both built on 26 December · repeater, real SIM

Base (`sysupgrade` SHA256 starts with 28863429) was installed first, then ENHANCED (c751a1db) over it from a wired PC, with the saved settings. The base was checked at 154 seconds after a cold boot, ENHANCED at 150 and 300 seconds after its first boot.

| Check | Result | Observation and limit |
|---|---|---|
| Base: boot, uplink, both access points | PASS | 171 packages, no kernel errors. Home ping 3/3 and DNS worked. |
| Base: LTE with a real SIM | PASS | Address received, ping 5/5. |
| Base: clients in repeater mode | NOT SUPPORTED | The base has no relayd. With the router's DHCP off, clients of the router get no address. |
| Upgrade from base to ENHANCED with settings | PASS once | The router accepted the image and answered again in about two minutes. |
| ENHANCED: uplink, both access points, LTE | PASS at 150 and 300 seconds | 186 packages, no kernel errors. Home ping 3/3, LTE ping 5/5, DNS worked. |
| ENHANCED: wired client through relayd | PASS | The PC got an address from the main network and reached the Internet over the cable. |
| Clean install, recovery, buttons, long-term stability | NOT TESTED | Required before a release. |

## 2026-12-26 · ENHANCED with files changed on the running system · repeater, real SIM

These changes are part of the next build, which has not been flashed.

| Check | Result | Observation and limit |
|---|---|---|
| LTE status page, before | FAIL | The web interface was denied access to the sample. rpcd also checks the path behind the /var link. |
| Same with the corrected permissions | PASS | Values and ratings confirmed by the operator. |
| Band command, before | FAIL | The modem leaves the third field of GTACT empty, which the command did not accept. |
| Same after the fix | PASS once | Set to band 3, then back to automatic. The original list was read back. LTE then stayed up without traffic until wwan0 was restarted. |
| Signal by band, same position | One short run each | Band 3: RSRP -117 to -121 dBm. Band 1: -125 to -128. Bands 20 and 7: no cell within about 25 seconds. |
| vnStat on the modem interface | PASS for a short test | Test pings were counted and saved on flash. |

## 2026-12-26 · ENHANCED 25.12.7 with the official relayd program · repeater, real SIM

The official relayd program from OpenWrt 25.12.7 replaced the patched one of the installed image. Nothing was flashed.

| Check | Result | Observation and limit |
|---|---|---|
| Official relayd | PASS for short tests | In use on the router. The two local patches are removed from the kit, and openwrt/relayd#1 and #2 are closed. |
| Failover to LTE | PASS once | Wi-Fi uplink switched off: LTE within 10 seconds, ping 3 of 3. Covers the router and clients in its own subnet. |
| Return to the Wi-Fi uplink | PASS once | Within 10 seconds. relayd removed its own routes. |
| Uplink up without Internet access | NOT COVERED | LTE does not take over in this case. |

## 2026-12-20 · 25.12.6 r33311-981c978eff · one EU V1

Evidence comes from the operator's physical trial with the [verified pair](../releases/25.12.6/SHA256SUMS). Linux 6.12.112, SquashFS and JFFS2. No live device access during the subsequent review.

| Check | Result | Observation and limit |
|---|---|---|
| Initramfs, LuCI sysupgrade and NOR boot | PASS | UART/TFTP then permanent install and cold boot without serial |
| Overlay, SSH, LuCI | PASS | LAN changed and persisted. Laptop management worked |
| Smartphone LuCI | PARTIAL | One handset failed. Reproduce with browser and network traces before attributing to Wi-Fi |
| Memory and flash | PARTIAL | 118344 KiB total, 41060 KiB available. 7.1 of 7.5 MiB overlay free at one sample |
| Ethernet and bridge | PARTIAL | Gigabit link and LAN/WLAN traffic. Verify each jack, MAC, VLAN isolation and WAN DHCP |
| 2.4 GHz | PARTIAL | Radio detected. AP and traffic pending |
| 5 GHz AP | PASS | VHT80 MCS9 NSS2, ICMP, TCP and HTTP 200. No failed TX reported in short trial |
| WPA2, WPA3-Personal | PASS | Association with WPA2 and SAE H2E with PMF |
| Calibration | PARTIAL | Two radios detected and 5 GHz traffic. Validate both EEPROMs and range |
| Throughput and coverage | NOT TESTED | 866.7 Mbps TX/RX was PHY rate only |
| DHCPv4 | PASS | Wi-Fi client obtained a lease |
| IPv6 | PARTIAL | Address assignment only. Routing and delegation pending |
| DNS | NOT TESTED | Check local and upstream resolution separately |
| FG621-EA LTE | PARTIAL | NCM and ttyUSB detected. Test SIM, APN, PIN, WAN isolation, data and reconnection |
| CA, band selection and signal | NOT TESTED | Need serving and secondary cell evidence |
| MT7663 hwmon | FAIL | PCI 0x7663, mt7615_phy1 temp1_input remained zero with AP active |
| Other temperatures | NOT TESTED | No verified native readings |
| Power, LAN, WAN, Wi-Fi, bars, 4G/4G+ | NOT TESTED | Compare triggers to physical state |
| WLAN/WPS, reset, factory reset, failsafe | NOT TESTED | Confirm key events before any destructive action |
| PPE, software offload, EIP93 and SQM | NOT TESTED | Measure traffic paths and counters separately |
| Factory, rollback and recovery | NOT TESTED | Successful RAM boot does not prove recovery |
| Stability 24-72 h, 7 d, 30 d | NOT TESTED | Record reconnects, memory, logs and errors at each interval |

## 2026-12-21 · 25.12.7 r33553-be3d18fc70 · offline

| Check | Result | Evidence and limit |
|---|---|---|
| Source and layout | PASS | Official tag, five feed HEADs, device patches and formatter dry run matched |
| MT7663 | PARTIAL | Verified mt76 archive and patch series. Compare idle and loaded values on hardware |
| UPSTREAM build | PASS | [RC1 metadata](../releases/25.12.7-rc1/) records three image checks, DTB, compatibility 2.0 and rejected invalid fixtures |
| Physical sysupgrade | NOT TESTED | Test image acceptance, retention and cold boot separately |
| relayd | PARTIAL | Patched APK built on 708a76fa. Blobs match historical main.c e0d2b1a9 and dhcp.c c98e522f. Repeat DHCP chaddr and directed ARP expiry tests separately from odhcpd |
| htop | PARTIAL | Host builds with and without libsensors. MIPS/musl APK installed offline and printed 3.5.3 under QEMU. Real display, fault transitions and RSS pending |
| ENHANCED firmware | PASS | [Three validated images](../releases/25.12.7-rc1/enhanced/validation.json), 185 packages, matching DTB, both root filesystems and embedded initramfs checked |
| ENHANCED feed | PASS | 15 APK checksums and signed index verified. Nine-package predecessor also installed offline |
| Radio control | PARTIAL | Synthetic CA, RSRP, band and contention tests passed. No live modem, LED, Watchcat or LuCI exercise |
| Physical memory and CPU | NOT TESTED | Measure peak RSS and available RAM during concurrent LTE, AP and management use |
| Physical matrix above | NOT TESTED | Repeat every row on the new firmware |
| Collaboration | PARTIAL | Issue 5 open without replies. relayd PRs 1 and 2 open without submitted reviews |
| Upstream | PARTIAL | Separate board and driver changes. Mainline rebase and hardware evidence pending |
| Baseline validator | PASS | [QEMU fixtures](../releases/25.12.7-rc1/REVIEW.md) accepted both profiles at compatibility 2.0 without force. Live state unverified |
| AT coordination | PARTIAL | MIPS contention and native missing-device results match expectations. Live attach and recovery pending |
| License inventory | PASS | [185 APK entries](../releases/25.12.7-rc1/packages.json), source mapping and four unchanged firmware blobs checked offline |
| Publication | BLOCKED | Source and notices staged locally. Final distribution review and explicit approval required |

## 2026-12-21 · RC1 test preparation

| Check | Result | Observation and limit |
|---|---|---|
| Historical emulator retention | PASS | Compared 13 full archives against read-only source volumes and rechecked SHA256 before retirement. Private receipts cover 203747 regular files. All 15 other volumes and their attachment counts were preserved. No emulator restore trial. |
| Live 25.12.6 preflight | NOT TESTED | Verify wired access, board name, release, compatibility 2.0, flash map, available RAM and overlay. Save a private configuration backup before staging an image. |
| UPSTREAM 25.12.7 RC1 | NOT TESTED | Verify the copied sysupgrade digest and run the live validation described in the [upgrade review](../releases/25.12.7-rc1/REVIEW.md). Stop on disagreement. Check cold boot, retained settings and MT7663 readings after the separate upgrade step. |
| ENHANCED 25.12.7 RC1 | NOT TESTED | Record UPSTREAM results first. Repeat validation against the running system before installation. Check LTE, LED, AT contention and recovery separately. |

## 2026-12-21 · ENHANCED 25.12.7 MT7663E width test

The existing STA configuration and AP were unchanged. All APKs passed local signature verification on the router. Both r5 boots used the same module. Results below distinguish association from WPA2 authorization.

| Check | Stock r4 | Test r5 | Evidence and limits |
|---|---|---|---|
| Channel and open-system authentication | FAIL on both r4 runs | PASS on both r5 boots | Channel 108. r4 used 160 MHz centered at 5570 MHz. r5 used 80 MHz centered at 5530 MHz. Both peers advertised 106/114. |
| Association | FAIL | PASS | r4 rollback reproduced 4 timeouts in 12 sends. r5 associated with both peers on each boot. |
| WPA2 authorization | Blocked before association | PASS | The operator confirmed an incorrect STA password caused the subsequent reason 15 failures. After manual correction on the same r5 installation, the supplicant completed pairwise and group CCMP negotiation and the port was authorized. |
| DHCP, DNS and Internet | Blocked | PASS | wwan obtained a 7200-second lease. The only IPv4 default route used phy1-sta0. Gateway, external IP, DNS and hostname connectivity passed. |
| Stability | Blocked | PASS for short test | At 733 seconds connected, both five-minute probes passed (122/122). Zero failed TX and beacon loss, with retries recorded. Observed up to 866.7 Mbps TX and 702 Mbps RX at VHT80 NSS 2. Extended load and deliberate reconnects remain untested. |
| AP only | Prior WPA2, WPA3-SAE H2E and VHT80 2x2 operation reported | NOT TESTED | Only STA configured. Repeat AP tests on a permitted channel with an authorized client. |
| AP plus STA | STA failed | NOT TESTED | One channel, matching beacon interval and no advertised radar detection widths on this PHY. No DFS AP started. |
| Regulatory flags | IT / DFS-ETSI | PASS for flags | Radar requirement retained at 5540 MHz. No active radar or CAC test. |
| MT7663 hwmon | 56-61 °C | PASS for native readings | 56-58 °C across r5 boots. No new htop UI test. |
| Package persistence | Signed downgrade restored exact module | PASS | r5 verified after both reboots. Firmware 7663mp1827 unchanged. |

## 2026-12-23 · ENHANCED 25.12.7 RC1 with r5 · no SIM

Read-only SSH session about six minutes after boot. The two LTE scripts below are the RC1 versions, without the later fixes.

| Check | Result | Observation and limit |
|---|---|---|
| 2.4 GHz AP plus STA | PARTIAL | Both interfaces up on channel 8 at 40 MHz. The default route used the STA and 3/3 external pings passed. AP client traffic was not checked. |
| 5 GHz AP on r5 | PARTIAL | AP up on channel 36 at 80 MHz. Client association was not checked. |
| FG621-EA without SIM | PARTIAL | Four ttyUSB ports present. AT+GTRNDIS=1,1 failed and netifd retried about every 13 seconds. |
| LTE status without SIM | FAIL | The cache file was missing because NCM setup held the AT lock. |
| Watchcat device | FAIL | Log reported that @wwan0 could not be resolved for pinging. |
| Memory and overlay | PASS for one sample | 40040 KiB available, 5836 KiB overlay free. |

## 2026-12-25 · ENHANCED with patches 004, 005 and 0303 · repeater, real SIM

One Italian operator, no PIN, weak signal. The LED service was copied to the running system. The home Wi-Fi stayed the preferred connection.

| Check | Result | Observation and limit |
|---|---|---|
| SIM inserted before power-on | PASS | The modem registered and wwan0 came up on its own. |
| Empty APN | FAIL | Address received and gateway answered, but 0 of 8 external pings. The operator's APN is required. |
| APN set | PASS | Up in 8 seconds. External pings 5/5 and 3/3, later 20/20 with an average of 99 ms. |
| LTE download | PASS for one run | 10 MB in 14 seconds, no interface errors. |
| Signal | Weak | RSRP between -120 and -125 dBm, one bar. |
| Watchcat on a real stall | PASS once | After almost two hours LTE stopped passing traffic while still connected. Watchcat restarted it after 15 minutes and it was back in 9 seconds. The cause of the stall is unknown. |
| LAN LED | PASS | Off without a LAN link. On about one second after the link came up, off within two seconds. |
| WAN and Wi-Fi LEDs | PASS | Steady with an active uplink and an active radio. The operator confirmed it by eye. |
| Power, 4G and signal LEDs | PASS | Matched the software state. 4G+ blinking was not seen. |
| Failover to LTE and back, long-term stability, carrier aggregation | NOT TESTED | Required before a release. |

## 2026-12-25 · ENHANCED with patches 004, 005 and 0303 · repeater, no SIM

The driver was first loaded from RAM for the comparison. The image was then installed over SSH with settings kept.

| Check | Result | Observation and limit |
|---|---|---|
| 5 GHz multicast, previous driver | FAIL | Conversion off, 10 packets per second. No frame was confirmed after about three minutes. |
| Same with patch 0303 | PASS for one hour | Longest time without a confirmation 1 second. A client received 31308 of 31597 packets in 53 minutes, with the losses in bursts of two or three seconds about every five minutes. |
| Sysupgrade with settings | PASS | Uplink, both access points, DNS and external ping 3/3. |
| Modem without a SIM | PASS | One log line, then no restarts. |
| Modem with a SIM, long-term stability, throughput | NOT TESTED | Required before a release. |

## 2026-12-25 · patches 004 and 005 mounted temporarily · repeater, no SIM

The changed files were mounted from RAM over the installed ones. Nothing was flashed.

| Check | Result | Observation and limit |
|---|---|---|
| 2.4 GHz AP changed by a reload, stock wpad | FAIL | The access point stayed without a channel. This is the fault that patch 004 fixes. |
| Same with patch 004 | PASS 10/10 | Two rounds: option changed, second AP added, both changed, second AP removed. 5 GHz stayed on air. |
| Modem without a SIM, patch 005 | PASS | One log line, then no restarts. ifdown stopped the wait and the lock was free. |
| Modem with a SIM | NOT TESTED | The insertion was only simulated. |

## 2026-12-24 · ENHANCED 25.12.7 at 7dd20fc · repeater, no SIM

Installed over SSH with settings kept and the operator present. The relayd init change and umdns were added to the running system by hand. They are part of the next build, which has not been flashed.

| Check | Result | Observation and limit |
|---|---|---|
| Sysupgrade with settings | PASS | Image validated on the router first. Back online in about two minutes with r5 and both LTE scripts from ROM. |
| First-boot defaults | PASS | Route metric 20 on wwan0 and use-stale-cache active. Applied to a kept configuration, not a clean one. |
| 2.4 GHz AP plus STA | PASS for short test | External ping 5/5 and DNS worked. No failed TX or beacon loss at 60 seconds. |
| 5 GHz AP on r5 | PARTIAL | A client associated on channel 36 at 80 MHz. Throughput was not measured. |
| relayd after an uplink bounce | PASS | DHCP returned after 13 seconds. relayd took the new address about three seconds later. The address itself did not change. |
| Router name | PASS from one wired PC | mr500v1.local resolved and LuCI answered. LuCI also answered at the upstream address. Phones not tested. |
| LTE status without SIM | PASS | The sample reported offline. |
| Clean install, factory image, failover, offload, LEDs, long-term stability | NOT TESTED | Required before a release. |
