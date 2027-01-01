# Hardware and release checklist

Each section fixes the date, firmware and evidence for all its rows. PASS applies only to the named observation. Append new dated results without overwriting earlier trials.

## 2027-01-01 · mwan3, VPN, IPv6 and the data plan in a virtual machine · not on the router

OpenWrt 25.12.7 x86/64 with simulated radios, mwan3 2.12.0-r3 with the settings of ENHANCED or the same ones from the example of mwan3-wifi-guard, mwan3-wifi-guard 0.2.0, patch 006 and the small `ip` program of the image. A cable, a joined Wi-Fi and a SIM are simulated, each with its own Internet. One device on the access point asks for a page all the time. The scripts are in [mwan3-wifi-guard](https://github.com/massimomazzariol/mwan3-wifi-guard/tree/main/tests).

| Check | Result | Observation and limit |
|---|---|---|
| Change between cable, Wi-Fi and SIM, joined Wi-Fi at 2.4 GHz | PASS 13 of 13 | Without Internet for about 30 seconds after a loss. |
| The same with the joined Wi-Fi at 5 GHz, 80 MHz | PASS 13 of 13 | Back on another channel after 131 seconds. Channels with radar detection were not tried. |
| WireGuard for all traffic, mwan3 alone | FAIL | 129 of 173 requests left past the VPN at a restart of mwan3, 307 of 322 at a change. |
| The same with mwan3-wifi-guard 0.2.0 | PASS 8 of 8 | Several runs, one with the small `ip` program for the VPN script too. No request past the VPN, for example 0 of 208 and 0 of 103. The VPN worked again 29 to 31 seconds after the cable lost its Internet. |
| IPv6 while the cable has no Internet | PASS | Refused after one to two seconds. Before, devices waited ten seconds or more. |
| DNS after a change, old DNS server silent | PASS | Answers in 0 to 1 second. Nothing had to be changed. |
| Encrypted DNS after a change | PASS 4 of 4 | Names worked before the Internet was back. A simulated server, not Quad9. |
| Data plan page | PASS | Saved in LuCI, a wrong renewal day is not accepted. Made up traffic. |
| SIM off at the limit, on again at the renewal | PASS with stand-ins | The script was tested with simulated vnStat, modem and clock. |
| ENHANCED image with all of this | PASS for the build | `sysupgrade` SHA256 starts with f549be67. Image check passed, 5.2 MB free for settings and packages. Not installed. |
| Everything above on the MR500, with real radios and a real SIM | NOT TESTED | Needed before the next release. |
| SQM together with mwan3 | NOT TESTED | |

## 2027-01-01 · ENHANCED with patch 006, not released · repeater, real SIM

| Check | Result | Observation and limit |
|---|---|---|
| Sysupgrade from v25.12.7 with settings | PASS | Checksum and image test on the router first. Network, address and SSH key kept. The installed `wpad` has the checksum of the build. |
| Start | PASS | Joined Wi-Fi, both access points, Ethernet link and SIM up. External ping 3/3 over the Wi-Fi and 3/3 over the SIM. One 2.4 GHz client joined with WPA3, none on 5 GHz. |
| Joined Wi-Fi lost for about two seconds | NOT TESTED | Needed before the next release. |

## 2027-01-01 · v25.12.7 ENHANCED, the release image · repeater, real SIM, first three days

Read from the router without changing anything. Extra logs, not in the images, were running.

| Check | Result | Observation and limit |
|---|---|---|
| Uptime | PASS for 3 days and 6 hours | No restart, no error in the kernel log, at least 21 MB of memory available. |
| Joined Wi-Fi and Internet | PASS | 9435 recorded checks in the last 29 hours, one failed for the Internet. |
| Joined Wi-Fi lost for about two seconds | FAIL 6 of 6 | The home router ended the link (reason 2). Each time devices of the 2.4 GHz access point stayed listed, were dropped as silent after 30 seconds to 5 minutes, and came back 1 to 12 minutes after the loss. Patch 006 is for this and is not in this image. |
| SIM connection closed by the operator | PASS 23 of 23 | Mostly every four hours. Back in 9 to 11 seconds 22 times, once in 184 seconds. Watchcat never had to restart it. |
| Modem commands for an eSIM card | PASS for the syntax | The modem answers OK to the test form of `AT+CCHO`, `AT+CCHC`, `AT+CGLA` and `AT+CSIM`. No eSIM card was tried. |

## 2026-12-31 · patch 006 in a virtual machine · not on the router

OpenWrt 25.12.7 x86/64 with simulated radios. One radio joins a main router and also has two access points, with one device on them. The main router drops the link for about two seconds. PASS means that the device answers again within 25 seconds, without a restart.

| Check | Result | Observation and limit |
|---|---|---|
| Wi-Fi service with the patches of v25.12.7 | FAIL 2 of 2 | hostapd still listed the device, the radio did not. The device was never told and stayed out. |
| The same with patch 006 | PASS 7 of 7 | The device was told every time and worked again 5 to 7 seconds after the link. |
| Access points added, changed and removed, main router away and back | PASS 18 of 18 | The cases of patch 004, repeated with patch 006. No crash in the log. |
| Real MT7603 radio, real devices, 5 GHz | NOT TESTED | Needed before the next release. |

## 2026-12-28 · v25.12.7, the two release images · clean and with settings, real SIM

Installed from a wired PC, UPSTREAM first (`sysupgrade` SHA256 starts with 23eec15e), then ENHANCED (71b2affc). Each one was checked two to three minutes after its start.

| Check | Result | Observation and limit |
|---|---|---|
| UPSTREAM, clean | PASS | 171 packages, no crash or flash error in the kernel log. SIM ping 5/5, DNS, HTTPS, LuCI, an address for the wired PC, both access points on air. No Wi-Fi client was tried. |
| ENHANCED, clean | PASS | The same with 228 packages. The kernel log has no entry at error level, read after the settings came back. Metric 20 on the SIM, encrypted DNS off, summary at login. |
| ENHANCED with the saved settings | PASS | Repeater, SIM, both access points, two Wi-Fi clients and traffic totals back. Encrypted DNS had to be turned on again by hand. |
| UPSTREAM with the settings of ENHANCED | FAIL | Wi-Fi and DNS did not start, because UPSTREAM has no WPS and no encrypted DNS. A reset fixed it. Do not keep the settings in this direction. |
| Clean state | NOTE | UPSTREAM was cleaned with `firstboot`, ENHANCED was installed with `sysupgrade -n`. |
| SSH from the network of the home router | NOTE | It timed out through one TIM router: its Wi-Fi lost TCP packets marked AF21, as SSH marks them, on the way to other Wi-Fi devices. The same packets reached that router and the Internet. A cable, or the Wi-Fi of the MR500, works. |
| The two initramfs images, long use | NOT TESTED | |
| ENHANCED as a repeater, first 2.5 hours | PASS, with the fault below | No restart, no kernel errors, at least 23 MB of memory free with extra logs that are not in the images. |
| Joined Wi-Fi lost for 6 seconds | FAIL once | The home router ended the link (reason 2). OpenWrt restarted the 2.4 GHz access point. hostapd still listed its devices and dropped them as inactive after about five minutes. They were without network for 4 to 11 minutes. OpenWrt main fixes this code in `282560ecfa`. Not reproduced on purpose on the router. The fix is tested only in a virtual machine, see the section of 31 December. |

## 2026-12-28 · ENHANCED candidate of 28 December · repeater, real SIM

Installed over the network with settings kept (`sysupgrade` SHA256 starts with c176db6e). Extra logs were running on the router for these checks. They are not part of the images.

| Check | Result | Observation and limit |
|---|---|---|
| Sysupgrade with settings | PASS once | All settings kept, no kernel errors. |
| First hours | PASS for 5.5 hours | No restart, at least 25 MB of memory free with the extra logs. 408 checks about every 45 seconds: 21 single missed answers, never two in a row for the Internet. |
| Kernel fingerprint | PASS | Same as the official release. `apk add --simulate` accepted `kmod-tun` and `openvpn-mbedtls` from the official server. Nothing was installed. |
| SIM connection closed by the operator | PASS | Two tests on the router, back in 16 seconds. Later two real cases, the second one back in 18 seconds. |
| Beacons of the joined Wi-Fi | NOTE | 346 losses reported in one hour, then none. The link stayed up. Cause unknown. |
| SMS page | PASS for reading | The SIM had no messages. Sending, USSD, accents and long messages not tried. |
| WPS, WIFI ON/OFF and reset buttons, WireGuard, SQM, Wi-Fi hours | NOT TESTED | |

## 2026-12-26 · encrypted DNS and LTE only · real SIM

https-dns-proxy was added by hand to the running ENHANCED system. For the LTE-only test the router was restarted with the Wi-Fi client and relayd off. An OpenWrt router on a temporary 2.4 GHz network was the client.

| Check | Result | Observation and limit |
|---|---|---|
| Encrypted DNS | PASS | Quad9 answered `doh`. The proxy uses about 3 MB of RAM and restarts by itself after a kill. |
| Encrypted DNS after a restart | PASS | Active about one minute after boot as a repeater, within 51 seconds on LTE only. |
| Clock two years behind | PASS | Names resolved and NTP corrected the clock within 2 seconds. |
| LTE as the only uplink from boot | PASS for 5 minutes | Connected within 51 seconds. Ping 5/5 from the router. |
| Client on LTE only | PASS | Address by DHCP, ping 10/10, two HTTPS sites and LuCI opened. |
| DNS redirect for clients | PASS | A request sent to 8.8.8.8 was answered by Quad9 through the proxy. |
| Service stopped | PASS | Three names resolved with the operator DNS, also with the leftover entry described in the guide. |
| First-boot defaults from the image, LTE only for hours, no signal at boot | NOT TESTED | |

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

## 2026-12-26 · Quick setup, the four choices · real SIM

The function of the page produced the settings from the real configuration of the router. A script saved them and restarted the router after each one, then restored the original configuration. A second router was the 2.4 GHz client. The page itself was filled in and submitted in a browser against a simulated router, with the LuCI files of the image.

| Check | Result | Observation and limit |
|---|---|---|
| Wi-Fi with the SIM as backup | PASS once | Internet 33 seconds after boot, through the Wi-Fi. Client connected, DHCP server on. |
| Same, Wi-Fi link lost | PASS for the router, FAIL for the 2.4 GHz client | The router was on LTE at the next check, within 6 seconds. The client lost the access point of that radio and came back with the uplink, about 15 seconds after it returned. |
| Own access point on the other band meanwhile | NOT CONFIRMED | The driver kept reporting 5 GHz as active. No 5 GHz client was available. The mirrored case worked in an earlier test: uplink missing on 5 GHz, 2.4 GHz client connected throughout. |
| Wi-Fi only | PASS once | SIM connection absent, Internet through the Wi-Fi. Watchcat logs that wwan0 is missing and does nothing. |
| Extend the home network | PASS once | relayd running, DHCP server off, client connected. |
| SIM only | PASS once | Internet through LTE 34 seconds after boot, both access points on, no Wi-Fi client. |
| Kernel errors in the four runs | None | |
| Wi-Fi scan from the page | PASS | About 5 seconds on 5 GHz and 10 on 2.4 GHz, while the router was in use. |
| Failed backup, refused settings, other changes waiting | PASS, simulated | Nothing is changed and there is no restart. |
| Page used on a clean installation of the router | NOT TESTED | Simulated only. |

## 2026-12-26 · Loss of the joined Wi-Fi with the mr500-uplink service · real SIM

"Wi-Fi with the SIM as backup" on 2.4 GHz, with a second router as the 2.4 GHz client. It checked its address, the router, the Internet and the encrypted DNS about every two seconds, and reconnected as a new device about every 80 seconds. The first run found two faults, fixed before the second: the gateway of the SIM was read from the wrong place, and a reconnected Wi-Fi was still treated as paused.

| Check | Result | Observation and limit |
|---|---|---|
| Joined Wi-Fi without Internet | FAIL, then PASS once | A firewall rule cut the Internet behind the Wi-Fi. Client back after 14 seconds, same address. |
| Internet back | PASS once | Return to the Wi-Fi after 26 seconds of good answers. |
| Wi-Fi link lost | PASS twice | Client back after 5 and 9 seconds with the same address, on the access point of the same radio. |
| Joined Wi-Fi present but refusing the password | FAIL, then PASS once | Own access point on, with breaks of about 15 seconds for each attempt. Each pause is longer. |
| Address and encrypted DNS for a device that connects during an outage | PASS | In all outages of the second run. |
| `mr500v1.local` for the client | PASS | Resolved before, during and after the outages. |
| Network that is really off the air for a long time | NOT TESTED | The search was checked apart: a missing name is not taken for a present one. The complete case ran in a simulation. |
| 5 GHz clients, joined Wi-Fi on 5 GHz, open calls and downloads, weeks of use | NOT TESTED | |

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
| Failover to LTE | PASS once | Wi-Fi uplink switched off: LTE within 10 seconds, ping 3 of 3. Measured on the router only. A later test showed that clients on the radio of the uplink lose the access point, see below. |
| Return to the Wi-Fi uplink | PASS once | Within 10 seconds. relayd removed its own routes. |
| Uplink up without Internet access | NOT COVERED | LTE does not take over in this case. |

## 2026-12-20 · 25.12.6 r33311-981c978eff · one EU V1

Evidence comes from the operator's physical trial with the [verified pair](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.6/SHA256SUMS). Linux 6.12.112, SquashFS and JFFS2. No live device access during the subsequent review.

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
| UPSTREAM build | PASS | [RC1 metadata](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/) records three image checks, DTB, compatibility 2.0 and rejected invalid fixtures |
| Physical sysupgrade | NOT TESTED | Test image acceptance, retention and cold boot separately |
| relayd | PARTIAL | Patched APK built on 708a76fa. Blobs match historical main.c e0d2b1a9 and dhcp.c c98e522f. Repeat DHCP chaddr and directed ARP expiry tests separately from odhcpd |
| htop | PARTIAL | Host builds with and without libsensors. MIPS/musl APK installed offline and printed 3.5.3 under QEMU. Real display, fault transitions and RSS pending |
| ENHANCED firmware | PASS | [Three validated images](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/enhanced/validation.json), 185 packages, matching DTB, both root filesystems and embedded initramfs checked |
| ENHANCED feed | PASS | 15 APK checksums and signed index verified. Nine-package predecessor also installed offline |
| Radio control | PARTIAL | Synthetic CA, RSRP, band and contention tests passed. No live modem, LED, Watchcat or LuCI exercise |
| Physical memory and CPU | NOT TESTED | Measure peak RSS and available RAM during concurrent LTE, AP and management use |
| Physical matrix above | NOT TESTED | Repeat every row on the new firmware |
| Collaboration | PARTIAL | Issue 5 open without replies. relayd PRs 1 and 2 open without submitted reviews |
| Upstream | PARTIAL | Separate board and driver changes. Mainline rebase and hardware evidence pending |
| Baseline validator | PASS | [QEMU fixtures](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/REVIEW.md) accepted both profiles at compatibility 2.0 without force. Live state unverified |
| AT coordination | PARTIAL | MIPS contention and native missing-device results match expectations. Live attach and recovery pending |
| License inventory | PASS | [185 APK entries](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/packages.json), source mapping and four unchanged firmware blobs checked offline |
| Publication | BLOCKED | Source and notices staged locally. Final distribution review and explicit approval required |

## 2026-12-21 · RC1 test preparation

| Check | Result | Observation and limit |
|---|---|---|
| Historical emulator retention | PASS | Compared 13 full archives against read-only source volumes and rechecked SHA256 before retirement. Private receipts cover 203747 regular files. All 15 other volumes and their attachment counts were preserved. No emulator restore trial. |
| Live 25.12.6 preflight | NOT TESTED | Verify wired access, board name, release, compatibility 2.0, flash map, available RAM and overlay. Save a private configuration backup before staging an image. |
| UPSTREAM 25.12.7 RC1 | NOT TESTED | Verify the copied sysupgrade digest and run the live validation described in the [upgrade review](https://github.com/massimomazzariol/mr500-openwrt/blob/3ba8b2c/releases/25.12.7-rc1/REVIEW.md). Stop on disagreement. Check cold boot, retained settings and MT7663 readings after the separate upgrade step. |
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
| WAN and Wi-Fi LEDs | PASS | Steady with an active uplink and an active radio. The operator confirmed it by eye. The blink for traffic, added on 27 December 2026, was read from the LED driver at both speeds. |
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
