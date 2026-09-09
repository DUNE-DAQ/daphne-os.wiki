We **edited files inside a copy of the already compiled image**. We did not
rebuild Linux, the server, or either FPGA bitstream. The original release was
left unchanged.

This page explains the changes without publishing keys, password hashes,
board identifiers beyond its asset name, or network configuration values.
The [deployment guide](DAPHNE-015-reflash-2026-09-09) covers installation;
the [code appendix](DAPHNE-015-preparation-code) covers implementation.

## What does “patch the bundle” mean?

The bundle is an archive containing a `.wic` disk image and supporting files.
The WIC contains a partition table, a boot filesystem, and a Linux root
filesystem (the installed OS files).

We copied the RC1 WIC, extracted its root filesystem, changed selected files
using `debugfs`, checked it, and put it back at the same position in the copy.
Then we compressed that copy and packaged it with checksums and deployment
helpers. This is file replacement inside an image, not binary editing of
compiled programs.

## 1. Fix how Linux loads the FPGA

The frozen August 31 image predates the September 4 loading hotfix. We applied
that existing correction, identified by commit `0b4f916`, to both modes.

| File changed | What was wrong / what we changed | Why it matters |
|---|---|---|
| Both application `.dtbo` files under `/lib/firmware/xilinx/` | Replaced the generated hardware descriptions with corrected overlays: programming instructions target `fpga_full`; peripheral descriptions target `amba`. They also use the available `gic` interrupt-controller reference instead of `imux`. | Linux must actually program the FPGA, not merely attach descriptions of devices. |
| `/usr/local/bin/daphne-fw.sh` and `daphne-fw-stop.sh` | Installed hotfixed helpers that prefer `xmutil` for loading/unloading. The fallback load command uses `dfx-mgr-client -loadByName`. | Uses the intended application-loading interface. |
| `/lib/firmware/<app>.bin` | Added a symbolic link to the existing `xilinx/<app>/<app>.bin`. The corrected overlay names that application file. | The kernel can find the bitstream requested by the overlay; no second or modified bitstream is introduced. |
| Application `BUILD-METADATA.txt` and `SHA256SUMS` | Recorded the hotfix and recalculated checksums. | The manifest describes the files actually shipped. |

A **bitstream (`.bin`)** is the FPGA circuit. An **overlay (`.dtbo`)** tells
Linux how to load and use it. We replaced the latter, not the circuit.
The corrected overlays came from the earlier DAPHNE-007 campaign; none of
that board's private identity was copied. The base `system.dtb` stayed unchanged.

## 2. Preserve this board's network and login identity

These are board-specific provisioning edits, not general firmware fixes.

| Files changed | What we preserved or set |
|---|---|
| `/etc/systemd/network/` | Preserved the existing MAC-setting files. Set management IPv4, gateway and DNS to the previously approved values; explicitly disabled DHCP and IPv6 router advertisements. Masked the generic `80-wired.network` with a `/dev/null` link so it cannot supply a DHCP configuration. |
| `/etc/hostname` and `/etc/daphne-board.env` | Preserved board identity, approved network settings and endpoint address. Left application selection to the runtime profile rather than hardcoding an FPGA mode here. |
| SSH host-key files and the maintenance account's `authorized_keys` | Copied the existing credentials with appropriate ownership and permissions, retaining server identity and authorized access. |
| `/etc/shadow` | Preserved only the maintenance account's existing password entry, not the entire legacy account database. |
| `/etc/sudoers.d/zz-daphne015-maintenance` | Restored the existing passwordless maintenance access. The filename must sort after the stock password-required rule. |

The sudo filename was corrected after the first flash, both on the board and
in the saved bundle. That is why the initial flash checksum differs from the
final bundle checksum; the code appendix records both.

The resulting image **contains private credentials**. Keep the image and
identity captures private; never reuse this board's image on another board.
No credential contents are needed to explain these patches.

## 3. Separate deployment changes — not image patches

The canonical WIC already had two partitions. Flashing the whole WIC replaced
the board's old four-partition layout with that existing two-partition layout;
the patcher did not design a new partition table.

Separately, over serial, we saved U-Boot settings to boot from partitions 1/2,
allow a three-second interrupt window, and bypass the old A/B selection.
Approved network values were retained. **QSPI boot firmware was not reflashed**;
only its environment settings changed. Flashing the WIC alone does not perform
that U-Boot configuration.

Serial tools, the verified power-controller helper and a read-only client
probe were packaged alongside the image. They are deployment/test tools,
not changes to the installed server or FPGA logic.

## Commands, with private values omitted

These commands explain/reproduce the image preparation. **Do not run them on
the board's live root filesystem.** Use Bash on the preparation workstation;
the capture step runs on ONL and the U-Boot step runs at the serial prompt.
Replace placeholder paths privately. Do not use shell tracing (`set -x`),
paste identity files into tickets, or commit the resulting image.

### A. Obtain the private inputs

To reproduce this deployment, reuse the original private identity capture and
`prepare_image.py` from the saved ONL campaign/bundle. That script contains
board-specific configuration; its SSH keys and password entry come from
`identity/`, not from the public wiki. It is not a generic board installer.

For reference, this is the capture command, with the SSH destination omitted.
Run it on ONL **before replacing a legacy installation**, in a new directory:

```bash
set -euo pipefail
set +x
umask 077
BOARD_SSH='<BOARD_ACCOUNT>@<BOARD_HOST>'
CAPTURE_WORK=$(mktemp -d /tmp/daphne-identity.XXXXXX)
cd "$CAPTURE_WORK"
ssh "$BOARD_SSH" 'sudo -n tar -C / -czf - \
  etc/daphne-board.env etc/hostname etc/systemd/network \
  etc/ssh/ssh_host_ecdsa_key etc/ssh/ssh_host_ecdsa_key.pub \
  etc/ssh/ssh_host_ed25519_key etc/ssh/ssh_host_ed25519_key.pub \
  etc/ssh/ssh_host_rsa_key etc/ssh/ssh_host_rsa_key.pub \
  home/petalinux/.ssh/authorized_keys etc/shadow' > identity.tgz
mkdir identity
tar -xzf identity.tgz -C identity
```

The archive is redirected to a private file, not printed. Transfer `identity/`
over SSH to the preparation workstation. Capturing the board **now** would
capture its new installation, not reproduce the original legacy inputs.

### B. Copy and patch the pinned image

Set these paths to existing local inputs. `PRIVATE_PATCHER` means the final
campaign script with the corrected `zz-daphne015-maintenance` sudo filename.

```bash
set -euo pipefail
set +x
umask 077
BASE_BUNDLE='/absolute/path/to/RC1/petalinux-output'
DAPHNE_OS='/absolute/path/to/daphne-os'
HOTFIX_DIR='/absolute/path/to/September-4/hotfix'
PRIVATE_IDENTITY='/absolute/private/path/to/identity'
PRIVATE_PATCHER='/absolute/private/path/to/prepare_image.py'
PATCH_WORK=$(mktemp -d /tmp/daphne-image.XXXXXX)
cd "$PATCH_WORK"

# Verify the original release before copying anything from it.
(cd "$BASE_BUNDLE" && sha256sum -c SHA256SUMS)
cp "$BASE_BUNDLE/rootfs/rootfs.wic" daphne015.wic
printf '%s  %s\n' \
  f88ea218cfe68a98e1c9372d4ee83a52114b416fef2557cdf89de994f9c3b925 \
  daphne015.wic | sha256sum -c -

cp -a "$PRIVATE_IDENTITY" identity
cp "$PRIVATE_PATCHER" prepare_image.py
dd if=daphne015.wic of=root-partition.ext4 bs=512 skip=262152 count=474852
```

Those offsets are **only for this exact RC1 WIC**. In the copied script,
review `REPO` and `HOTFIX` and adjust their local paths if needed. `HOTFIX_DIR`
above is for the shell checks; it does not override the script's `HOTFIX`.
Privately verify that its board/network values match the original approved
capture. Do not replace them with invented values or DHCP.

Then run the patcher once, against the fresh extracted partition:

```bash
python3 prepare_image.py
```

This one command installs all the changes in the tables above: private
identity/access files, static-network policy, sudo rule, two loader scripts,
two corrected overlays, firmware links, and updated application manifests.
It checks installed file contents, runs `e2fsck`, writes the root partition
back into the **image file**, and records the new image checksum. No block
device is flashed by this command.

For clarity, this is the sort of command the patcher uses internally, shown
for **explanation only**, not as an additional sequence to run:

```bash
# Obtain the replacement script from the pinned hotfix, not by hand editing.
git -C "$DAPHNE_OS" show \
  0b4f916e3e59ba72f66eaa07f5ce1f2cfc420de8:petalinux/meta-daphne/recipes-core/daphne-services/files/daphne-fw.sh \
  > daphne-fw.sh

# Replace one file inside the extracted ext4 image; do not touch /dev/mmcblk0.
debugfs -w -R 'rm /usr/local/bin/daphne-fw.sh' root-partition.ext4
debugfs -w -R 'write daphne-fw.sh /usr/local/bin/daphne-fw.sh' root-partition.ext4
debugfs -w -R 'set_inode_field /usr/local/bin/daphne-fw.sh mode 0100755' root-partition.ext4
```

### C. Check and compress the result

```bash
fdtoverlay -i "$BASE_BUNDLE/boot/system.dtb" -o self-check.dtb \
  "$HOTFIX_DIR/daphne_selftrigger_ol_3f17f1b.dtbo"
fdtoverlay -i "$BASE_BUNDLE/boot/system.dtb" -o full-check.dtb \
  "$HOTFIX_DIR/daphne_fullstream_ol_b24e416.dtbo"
e2fsck -fn root-partition.ext4
sha256sum -c daphne015.wic.sha256
gzip -k daphne015.wic
gzip -t daphne015.wic.gz
gzip -cd daphne015.wic.gz | sha256sum
```

Compare the last digest with `daphne015.wic.sha256`. Stop on any failed check.
Filesystem timestamps mean a regenerated image need not have the historical
image's hash; use the newly recorded hash for transfer and flash readback.
Keep the WIC, compressed image, script and identity capture private.

### D. Separate U-Boot settings and post-boot checks

At the serial `ZynqMP>` prompt, **as part of the controlled two-partition
reflash procedure**, the non-secret environment changes were:

```text
setenv bootcmd 'mmc dev 0 && fatload mmc 0:1 0x18000000 Image && fatload mmc 0:1 0x40000000 system.dtb && setenv bootargs "earlycon console=ttyPS1,115200 root=/dev/mmcblk0p2 rootwait rw" && booti 0x18000000 - 0x40000000'
setenv bootdelay 3
setenv active_slot
setenv last_good_slot
setenv upgrade_available
setenv bootcount
setenv bootlimit
printenv bootcmd bootdelay
saveenv
```

These commands do not set MAC/IP variables or request DHCP. Verify the approved
network identity privately before saving, and require a successful `saveenv`.
They are **not** an instruction to reconfigure a different A/B installation.
Do not substitute Linux `fw_setenv`: this installed image lacks usable MTD
access. The [deployment guide](DAPHNE-015-reflash-2026-09-09) covers the separate
RAM boot, destructive eMMC write and full readback check.

After normal boot, the following checks do not change FPGA mode or registers:

```bash
sudo systemctl status daphne --no-pager --full
sudo daphne-gateware status
systemctl --failed --no-pager
```

The friendly `Status:` summary was added later as a separate display-only
patch; it is not part of the original saved WIC. Review raw service logs
privately before sharing them: they may contain hostnames or network values.

## What this proves — and what it does not

Filesystem checks, offline overlay application, image write/readback,
both FPGA identities, mode switching and basic client checks passed.
Automatic cold boot retained network and SSH identity.

The kernel, base DTB, server executable and FPGA bitstreams were reused, so
no OS/FPGA rebuild or Vivado Lab upgrade was needed for this deployment.
These patches **do not fix the workbook v0.5 register issues**, qualify sensor
readings or timing, or provide proven Ethernet-only recovery/redundancy.
This remains a board-specific engineering bundle, not a fleet release.
