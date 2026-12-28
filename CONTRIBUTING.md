# Contributing

Everything here was tested on one router, so a result from another Archer MR500 is the most useful contribution. [Open an issue](https://github.com/massimomazzariol/mr500-openwrt/issues/new/choose) with your hardware version and what worked or failed. Remove serial numbers, IMEI, SIM and phone numbers, MAC addresses, Wi-Fi names and passwords first

## Changes

- Keep a pull request to one change, and say on which hardware you tried it. "Not tested on hardware" is a valid answer
- UPSTREAM stays as close as possible to official OpenWrt. Additions for daily use go to ENHANCED
- Something that belongs in OpenWrt, Linux or mt76 is better sent there. A copy here is dropped when a release contains it
- Name the author and the source of code taken from elsewhere, and keep its license
- Run the offline checks. They need Linux, Python 3.12 and Node.js, and GitHub runs them on every pull request:

```sh
python3 scripts/test_board_files.py
python3 scripts/test_prepare_source.py
python3 scripts/test_lte.py
python3 scripts/test_uplink.py
node scripts/test_setup.js
```

The code is GPL-2.0-only unless a file says otherwise. [Build instructions](docs/BUILD.md)
