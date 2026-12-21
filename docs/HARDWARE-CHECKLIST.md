# Hardware and release checklist

Each section fixes the date, firmware and evidence for all its rows. PASS applies only to the named observation. Append new dated results without overwriting earlier trials.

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
