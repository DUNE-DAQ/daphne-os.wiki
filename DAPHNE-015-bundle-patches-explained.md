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

## What this proves — and what it does not

Filesystem checks, offline overlay application, image write/readback,
both FPGA identities, mode switching and basic client checks passed.
Automatic cold boot retained network and SSH identity.

The kernel, base DTB, server executable and FPGA bitstreams were reused, so
no OS/FPGA rebuild or Vivado Lab upgrade was needed for this deployment.
These patches **do not fix the workbook v0.5 register issues**, qualify sensor
readings or timing, or provide proven Ethernet-only recovery/redundancy.
This remains a board-specific engineering bundle, not a fleet release.
