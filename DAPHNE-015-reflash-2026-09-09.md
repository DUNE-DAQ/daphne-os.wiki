We patched an existing OS image, loaded it into RAM, and wrote it to eMMC.
No OS compilation, FPGA rebuild, JTAG, or Vivado Lab was needed.

For the plain-language before/after explanation, see
[Bundle patches explained, without secrets](DAPHNE-015-bundle-patches-explained).

## The saved bundle

On `np04-onl-004.cern.ch`:

```text
/nfs/home/marroyav/daphne015-dual-abi-20260909.tgz
```

It is **for DAPHNE-015 only**: it contains that board's network identity and
SSH keys. Keep it private. The original release remains unchanged.

## What we changed

| Part | Change |
|---|---|
| Starting image | `dual-gateware-2026.08.31-rc1`, PetaLinux 2026.1 |
| FPGA loading | Applied September 4 DTBO hotfixes and runtime scripts from `0b4f916`; programming now targets the FPGA region |
| Network | Kept MAC `ba:be:ba:d1:cc:ff`, IP `10.73.137.16/24`, gateway `10.73.137.1`, existing DNS; disabled DHCP |
| Access | Preserved SSH keys and account state; restored passwordless sudo |
| eMMC | Replaced four A/B partitions with FAT boot + ext4 root |
| U-Boot | Saved direct boot from partitions 1/2; retained MAC/IP and QSPI boot firmware |

The kernel, base DTB, server binary, and FPGA bitstreams were reused.
The [preparation code](DAPHNE-015-preparation-code) shows the actual image edits.

## Procedure used

**1. Reach the control host.**

```sh
ssh -J marroyav@lxtunnel.cern.ch marroyav@np04-onl-004.cern.ch
```

**2. Unpack and check the bundle on ONL.**

```sh
umask 077
mkdir daphne015-deploy
cd daphne015-deploy
tar -xzf /nfs/home/marroyav/daphne015-dual-abi-20260909.tgz
sha256sum -c SHA256SUMS
gzip -cd daphne015.wic.gz | sha256sum
```

Compare the last hash with `daphne015.wic.sha256`.
Before proceeding, inspect the live board's MAC/IP, mounts and `fw_printenv`.

**3. Stage the image on the old board's boot partition.**

```sh
scp daphne015.wic.gz petalinux@NP04-DAPHNE-015.CERN.CH:/tmp/
ssh petalinux@NP04-DAPHNE-015.CERN.CH
sudo mkdir -p /run/media/boot-mmcblk0p1/deploy-dual-abi-20260909
sudo cp /tmp/daphne015.wic.gz /run/media/boot-mmcblk0p1/deploy-dual-abi-20260909/
sync
```

This staging path and available space belong to the **old 2 GiB boot partition**.
The new boot partition is only 128 MiB: do not assume this staging method fits
a later reinstall. The final root partition is about 232 MiB; remaining eMMC
space is unallocated.

**4. Catch U-Boot over serial.** On ONL, start the catcher before rebooting
the board from another terminal:

```sh
SERIAL=/dev/serial/by-id/usb-Xilinx_DAPHNEMezz_FNALDMezz03-if01-port0
python3 serial_catch_uboot.py --device "$SERIAL" --timeout 180
# After the catcher exits, use one console owner:
python3 serial_bridge.py --device "$SERIAL" --log flash-serial.log
```

At `ZynqMP>`, load the old maintenance kernel and ramdisk:

```text
mmc dev 0
load mmc 0:1 0x18000000 Image
load mmc 0:1 0x40000000 system.dtb
load mmc 0:1 0x02100000 ramdisk.cpio.gz.u-boot
setenv bootargs 'console=ttyPS1,115200 earlycon rdinit=/bin/sh'
booti 0x18000000 0x02100000 0x40000000
```

**5. Copy into RAM, verify, then flash.** These commands run at the board's
RAM-shell prompt. The `dd` write destroys the previous eMMC partition layout.

```sh
mkdir -p /proc /sys /dev /mnt/oldboot /tmp
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t vfat -o ro /dev/mmcblk0p1 /mnt/oldboot
gzip -cd /mnt/oldboot/deploy-dual-abi-20260909/daphne015.wic.gz > /tmp/daphne015.wic
sha256sum /tmp/daphne015.wic
umount /mnt/oldboot
cat /proc/mounts
```

Proceed only when the hash matches and **no eMMC filesystem is mounted**:

```sh
dd if=/tmp/daphne015.wic of=/dev/mmcblk0 bs=4M && sync
dd if=/dev/mmcblk0 bs=2048 count=184251 | sha256sum
```

The readback covers exactly 377,346,048 bytes and must match the RAM file.
The old BusyBox `dd` does not support `conv=fsync`; use `sync` separately.

**6. Save normal boot settings in U-Boot.** We saved these before entering
maintenance; they can also be set by interrupting the reboot after flashing.

```text
setenv bootcmd 'mmc dev 0 && fatload mmc 0:1 0x18000000 Image && fatload mmc 0:1 0x40000000 system.dtb && setenv bootargs "earlycon console=ttyPS1,115200 root=/dev/mmcblk0p2 rootwait rw" && booti 0x18000000 - 0x40000000'
setenv bootdelay 3
setenv active_slot
setenv last_good_slot
setenv upgrade_available
setenv bootcount
setenv bootlimit
printenv ethaddr eth1addr ipaddr netmask gatewayip bootcmd
saveenv
```

Check the approved identity before `saveenv`, then require its `OK` response.
Boot normally. No external ramdisk is needed for the installed OS.

**7. Verify through SSH.** Run on the board:

```sh
uname -r
ip -br address
ip link show eth0
cat /proc/partitions
sudo -n daphne-gateware status
systemctl --failed --no-pager
sudo daphne-gateware switch full-stream
sudo daphne-gateware status
sudo daphne-gateware switch self-trigger
```

## Results and traps

- Full image write/readback: passed. SSH retained the existing host identity.
- Automatic cold boot after a verified USB power cycle: passed; the board
  returned at the same MAC/IP with self-trigger selected.
- Linux `6.18.10-xilinx-g4f7afe14f724`; both modes started with no failed units.
- Self-trigger: ABI 2.0, variant 1, build `0x03F17F1B`.
- Full-stream: ABI 2.0, variant 2, build `0x0B24E416`.
- Envelope V2 transport passed. Trigger counters returned channels 0/39 in
  self-trigger and were correctly rejected in full-stream.
- `ttyPS0` caused a maintenance-shell panic; `ttyPS1` worked.
- The sudo rule must sort **after** `99-petalinux`: we used
  `zz-daphne015-maintenance` and checked it with `visudo -c`.
- The old power helper misread stale USB replies. The included verified helper
  clears the queue and checks the Keithley identity (`2460`, serial `04448337`).
- Sensor monitoring is **not qualified**: drivers report unavailable I2C/SPI
  devices and return suspect values; temperature remains an unset/default zero.
  Timing initialization was skipped because `TIMING_PROFILE` was unset.
- U-Boot Ethernet failed its ARP/ping test. Underground Ethernet recovery and
  corruption-triggered slot switching remain open in `daphne-os/docs/TODO.md`.
- Linux exposes no MTD devices in this image, so `fw_printenv` cannot initialize
  its environment. The saved boot settings were verified over serial instead.

This is a working deployment/test baseline, not a claim that the workbook v0.5
issues or the full DAQ data path are fixed. Vivado Lab 2022 was not used.
