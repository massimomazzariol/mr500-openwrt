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

## Serial connection

Use 3.3 V UART at 115200 8N1 with a common ground. Leave the adapter power lead disconnected.

![Pins of the J1 serial header](docs/images/uart-pins.jpg)

The header is J1. Starting from the end marked with a small triangle, near R106, the pins are TX, RX, GND and VCC. Connect only the first three. If the console stays empty, swap TX and RX.

## Start OpenWrt from RAM

The keys and addresses below come from [thezedt's notes](https://github.com/thezedt/mr500v1-openwrt#installation) for the same board and bootloader, U-Boot 1.1.3. If your console shows something else, stop and compare.

1. Set the network card of the computer to `192.168.0.5`, mask `255.255.255.0`, and start a TFTP server on it. Allow it in the firewall
2. Put the `initramfs-kernel.bin` file of the release in the folder of the server and name it `test.bin`
3. Connect the computer to a LAN port, LAN1 if possible, and open the serial console
4. Power the router and at once press `4` a few times, or type `tpl`, until the prompt of U-Boot appears. The time is very short: try again if it starts the TP-Link firmware
5. Type `tftpboot` and wait for the transfer, then `bootm`. OpenWrt starts from RAM. Nothing has been written to the flash

Do not choose the menu entry that loads a kernel and then writes it to flash.

## Back up, then install

1. Set the network card back to automatic and open `192.168.1.1` in a browser. With `https` it warns about the certificate, because the router made it itself. There is no password yet
2. Check the model in *Status > Overview*. It must be the Archer MR500 V1 EU
3. In *System > Backup / Flash Firmware*, *Save mtdblock contents*, save every partition, one file each. Compare the list with the [partition boundaries](docs/HARDWARE-AND-GEOMETRY.md). `romfile` and `radio` belong to your unit only and cannot be downloaded again. Keep two copies away from the router
4. Copy the matching `sysupgrade.bin` to `/tmp` and test it with `sysupgrade -T /tmp/FILE`. It must end without a warning
5. In *Flash new firmware image* choose the same file and do not keep the settings. Stop if LuCI asks to force it. Do not cut the power until the router is back
6. Remove the serial cable and start the router once from cold. Check the Ethernet ports, both radios and that a changed setting is still there

Stop on a wrong board name, an incompatible layout or missing calibration. Never force the installation.

## Recovery limits

If a configuration change breaks management, attempt OpenWrt failsafe before a reset. Reset can erase the overlay. If U-Boot remains available, boot the known-good initramfs again and inspect partitions before deciding whether a compatible sysupgrade is possible. Stop if the bootloader, identity or calibration is damaged. Never restore another unit's data. Recovery after an interrupted write has not been tested.

The return to the TP-Link firmware has not been tested here either. [thezedt describes a way](https://github.com/thezedt/mr500v1-openwrt#reverting-to-oem-firmware), which also restores the modem mode first.
