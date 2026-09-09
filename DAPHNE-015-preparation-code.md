Companion to the [short deployment guide](DAPHNE-015-reflash-2026-09-09).
These are campaign-specific scripts, not a generic fleet installer.
For what each edit means and why it was needed, see
[Bundle patches explained, without secrets](DAPHNE-015-bundle-patches-explained).

## Code

- [Image patcher](https://raw.githubusercontent.com/wiki/DUNE-DAQ/daphne-os/daphne015_prepare_image.py): edits an extracted ext4 partition with `debugfs`, checks every installed file, runs `e2fsck`, and writes it back into a copy of the WIC.
- [Read-only client probe](https://raw.githubusercontent.com/wiki/DUNE-DAQ/daphne-os/daphne015_probe_runtime.py): checks Envelope V2 replies and trigger-counter mode isolation. It deliberately does not certify sensor readings.

Get both through `git clone git@github.com:DUNE-DAQ/daphne-os.wiki.git`.
The patcher requires Python 3.11, `debugfs`, `e2fsck`, Git, and these inputs:

| Input | Location used on the workstation |
|---|---|
| OS repository | `/home/neutrino/work/daphne/software/daphne-os` |
| Base bundle | `/home/neutrino/work/daphne/deliverables/releases/dual-gateware-2026.08.31-rc1/release-image/petalinux-output` |
| Corrected DTBOs | Same release directory, `hotfix/DAPHNE-007-20260904` |
| Private campaign | `/home/neutrino/work/daphne/deliverables/daphne015-reflash-20260909.omruQO` |

Change the patcher's `REPO` and `HOTFIX` paths when using another workstation.
Do not copy DAPHNE-007's identity; only its two corrected DTBOs are reused.

## Capture identity before changing the legacy board

On ONL, in a new private working directory:

```sh
umask 077
mkdir identity
ssh petalinux@NP04-DAPHNE-015.CERN.CH 'sudo -n tar -czf - \
  /etc/daphne-board.env /etc/hostname /etc/systemd/network \
  /etc/ssh/ssh_host_ecdsa_key /etc/ssh/ssh_host_ecdsa_key.pub \
  /etc/ssh/ssh_host_ed25519_key /etc/ssh/ssh_host_ed25519_key.pub \
  /etc/ssh/ssh_host_rsa_key /etc/ssh/ssh_host_rsa_key.pub \
  /home/petalinux/.ssh/authorized_keys /etc/shadow' > identity.tgz
tar -xzf identity.tgz -C identity
ssh petalinux@NP04-DAPHNE-015.CERN.CH 'sudo -n fw_printenv' > uboot-before.env
```

Transfer that private `identity/` directory to the workstation working directory.
Never put these captures or the resulting board image in the public wiki.

## Patch the image on the workstation

Put the patcher in the same working directory as `identity/`. Set `BASE_BUNDLE`
to the base-bundle path above, then run there:

```sh
(cd "$BASE_BUNDLE" && sha256sum -c SHA256SUMS)
cp "$BASE_BUNDLE/rootfs/rootfs.wic" daphne015.wic
dd if=daphne015.wic of=root-partition.ext4 bs=512 skip=262152 count=474852
python3 daphne015_prepare_image.py
gzip -k daphne015.wic
```

These offsets apply only to the pinned RC1 WIC. The script is intended for a
fresh extracted partition; do not rerun it against a previously patched one.

Base WIC SHA-256:
`f88ea218cfe68a98e1c9372d4ee83a52114b416fef2557cdf89de994f9c3b925`.

Final saved WIC SHA-256:
`10bc1aef163921e183af2712026ac9fd4134949d1ab1970a6de6d33a3defc42f`.

`debugfs` timestamps make a later regeneration byte-different; record its new
hash. The initial hardware write/readback matched
`6a41d903f86991677ac9f92384e54bdb4369fde3ab6e77d1062ac66c46d4a5f3`.
We then corrected sudo-rule ordering on the board and in the final bundle.

Before packaging, both corrected overlays passed:

```sh
fdtoverlay -i "$BASE_BUNDLE/boot/system.dtb" -o self-check.dtb \
  "$HOTFIX_DIR/daphne_selftrigger_ol_3f17f1b.dtbo"
fdtoverlay -i "$BASE_BUNDLE/boot/system.dtb" -o full-check.dtb \
  "$HOTFIX_DIR/daphne_fullstream_ol_b24e416.dtbo"
```

Set `HOTFIX_DIR` to the corrected-DTBO directory above.

## Client check

The probe uses Python `pyzmq==25.1.2`, `protobuf==6.33.5` and bindings generated
from the pinned server schemas with `protoc` 30.1:

```sh
mkdir client-proto
protoc -I "$DAPHNE_OS/daphne-server/srcs/protobuf" --python_out=client-proto \
  "$DAPHNE_OS/daphne-server/srcs/protobuf/daphneV3_high_level_confs.proto" \
  "$DAPHNE_OS/daphne-server/srcs/protobuf/daphneV3_low_level_confs.proto"
ssh -N -L 127.0.0.1:49915:10.73.137.16:40001 \
  -J marroyav@lxtunnel.cern.ch marroyav@np04-onl-004.cern.ch
# In another workstation terminal, with the corresponding board mode active:
python3 daphne015_probe_runtime.py self-trigger
python3 daphne015_probe_runtime.py full-stream
```

Set `DAPHNE_OS` to the OS checkout. Run only the command matching the current
mode, switch the board with `daphne-gateware`, then run the other check.
The `0xDEADBEEF` reply is a server constant: it verifies transport, not FPGA access.
