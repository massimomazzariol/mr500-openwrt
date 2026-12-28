# Installation and recovery

One MR500 EU V1 was installed on 2026-12-20 with an initramfs and sysupgrade pair of this port, then on 25.12.6. Every later update, 25.12.7 included, was installed over the network with `sysupgrade`. The first installation has not been repeated with 25.12.7. Installing from the TP-Link web page was never tested. No recovery from a failed NOR write has been demonstrated. Keep a working serial console, known-good RAM image, independent backups and stable power available. Do not start if any prerequisite is missing.

## Before changing flash

Confirm the board revision and image SHA256 against the matching release. Keep private copies of the original flash and modem settings. Only query the modem when the connection manager has relinquished the port. RAM boot can change the modem's persistent PDP context.

Save the modem state from the stock shell, so it can be restored later. Even an initramfs boot brings up `wwan0`, and `ncm` then writes PDP context 1.

```
AT+GTUSBMODE?
AT+GTAUTOCONNECT?
AT+CGDCONT?
AT+GTRNDIS?
```

Record the stock modem firmware revision (`AT+CGMR`) as well. Do not change the USB mode while qualifying the device.


## RAM boot and upgrade

Use 3.3 V UART at 115200 8N1 with a common ground. Leave the adapter power lead disconnected.

![Pins of the J1 serial header](docs/images/uart-pins.jpg)

The header is J1. Starting from the end marked with a small triangle, near R106, the pins are TX, RX, GND and VCC. Connect only the first three. If the console stays empty, swap TX and RX.

At the U-Boot console load the matching initramfs kernel via TFTP into RAM and boot it. See [thezedt's board notes](https://github.com/thezedt/mr500v1-openwrt) for console and recovery context.

Check the board ID, [partition boundaries](docs/HARDWARE-AND-GEOMETRY.md), calibration and wired management. Back up each partition independently before writing. Retain private hashes and verify the backups off-device. Test the matching sysupgrade file with `sysupgrade -T`. Stop on any warning, mismatched board, incompatible geometry or missing calibration. Do not force compatibility. In LuCI use the sysupgrade image without retaining foreign settings. Keep power connected through reboot. Verify the overlay and wired management again after a cold start.

## Recovery limits

If a configuration change breaks management, attempt OpenWrt failsafe before a reset. Reset can erase the overlay. If U-Boot remains available, boot the known-good initramfs again and inspect partitions before deciding whether a compatible sysupgrade is possible. Stop if the bootloader, identity or calibration is damaged. Never restore another unit's data. Stock rollback and recovery after interrupted writes remain unqualified.
