#!/usr/bin/env python3
"""Provision this campaign's copied WIC root partition from captured identity."""
import hashlib
from pathlib import Path
import subprocess
import tempfile

BASE = Path(__file__).resolve().parent
ROOT = BASE / "root-partition.ext4"
IDENTITY = BASE / "identity"
REPO = Path("/home/neutrino/work/daphne/software/daphne-os")
HOTFIX = Path("/home/neutrino/work/daphne/deliverables/releases/dual-gateware-2026.08.31-rc1/hotfix/DAPHNE-007-20260904")
HOTFIX_COMMIT = "0b4f916e3e59ba72f66eaa07f5ce1f2cfc420de8"

def debug(command, write=False):
    args = ["debugfs"] + (["-w"] if write else [])
    result = subprocess.run(args + ["-R", command, str(ROOT)],
                            check=True, capture_output=True)
    return result.stdout

def install(source, destination, mode=0o644, uid=0, gid=0, replace=False):
    if replace:
        debug(f"rm {destination}", True)
    debug(f"write {source} {destination}", True)
    for field, value in (("mode", f"0{0o100000 | mode:o}"), ("uid", uid), ("gid", gid)):
        debug(f"set_inode_field {destination} {field} {value}", True)
    assert debug(f"cat {destination}") == source.read_bytes(), destination

with tempfile.TemporaryDirectory(prefix="daphne015-provision-") as temporary:
    tmp = Path(temporary)
    for path in sorted((IDENTITY / "etc/systemd/network").iterdir()):
        install(path, f"/etc/systemd/network/{path.name}")
    # Explicitly disable DHCP on the management interface, preserving live IPv4.
    mgmt = tmp / "20-ff0b.network"
    mgmt.write_text("[Match]\nName=eth0\n\n[Network]\nDHCP=no\n"
                    "IPv6AcceptRA=no\nAddress=10.73.137.16/24\n"
                    "Gateway=10.73.137.1\nDNS=137.138.16.5\nDNS=137.138.17.5\n")
    install(mgmt, "/etc/systemd/network/20-ff0b.network", replace=True)
    debug("symlink /etc/systemd/network/80-wired.network /dev/null", True)
    install(IDENTITY / "etc/hostname", "/etc/hostname", replace=True)
    board = tmp / "daphne-board.env"
    # Runtime profile chooses APP; retain the observed endpoint and network identity.
    board.write_text("BOARD_ID=daphne-15\nHOSTNAME_FQDN=NP04-DAPHNE-015.CERN.CH\n"
                     "SOM_UUID=70c5439d-de29-4263-8066-99627ad4ae5e\n"
                     "IPV4_CIDR=10.73.137.16/24\nGW4=10.73.137.1\n"
                     "DNS1=137.138.16.5\nDNS2=137.138.17.5\n"
                     "MAC_FF0B=ba:be:ba:d1:cc:ff\nMAC_FF0C=ba:be:ba:d1:cc:fe\n"
                     "ENDPOINT_ADDR_HEX=0x15\n")
    install(board, "/etc/daphne-board.env")
    for path in sorted((IDENTITY / "etc/ssh").glob("ssh_host_*")):
        install(path, f"/etc/ssh/{path.name}", 0o644 if path.suffix == ".pub" else 0o600)
    debug("mkdir /home/petalinux/.ssh", True)
    for field, value in (("mode", "040700"), ("uid", 1000), ("gid", 1000)):
        debug(f"set_inode_field /home/petalinux/.ssh {field} {value}", True)
    install(IDENTITY / "home/petalinux/.ssh/authorized_keys",
            "/home/petalinux/.ssh/authorized_keys", 0o600, 1000, 1000)
    old_shadow = (IDENTITY / "etc/shadow").read_text().splitlines()
    user = next(line for line in old_shadow if line.startswith("petalinux:"))
    shadow = tmp / "shadow"
    lines = debug("cat /etc/shadow").decode().splitlines()
    assert sum(line.startswith("petalinux:") for line in lines) == 1
    shadow.write_text("\n".join(user if line.startswith("petalinux:") else line
                                for line in lines) + "\n")
    install(shadow, "/etc/shadow", 0o600, replace=True)
    sudo = tmp / "zz-daphne015-maintenance"
    sudo.write_text("# Preserve existing DAPHNE-015 remote maintenance access.\n"
                    "petalinux ALL=(ALL) NOPASSWD: ALL\n")
    install(sudo, "/etc/sudoers.d/zz-daphne015-maintenance", 0o440)
    for name in ("daphne-fw.sh", "daphne-fw-stop.sh"):
        source = tmp / name
        source.write_bytes(subprocess.check_output([
            "git", "-C", str(REPO), "show",
            f"{HOTFIX_COMMIT}:petalinux/meta-daphne/recipes-core/daphne-services/files/{name}"]))
        install(source, f"/usr/local/bin/{name}", 0o755, replace=True)
    for app in ("daphne_selftrigger_ol_3f17f1b", "daphne_fullstream_ol_b24e416"):
        appdir = f"/lib/firmware/xilinx/{app}"
        install(HOTFIX / f"{app}.dtbo", f"{appdir}/{app}.dtbo", replace=True)
        debug(f"symlink /lib/firmware/{app}.bin xilinx/{app}/{app}.bin", True)
        metadata = tmp / f"{app}-metadata"
        metadata.write_bytes(debug(f"cat {appdir}/BUILD-METADATA.txt") +
                             f"overlay_runtime_hotfix={HOTFIX_COMMIT}\n".encode())
        install(metadata, f"{appdir}/BUILD-METADATA.txt", replace=True)
        sums = tmp / f"{app}-SHA256SUMS"
        sums.write_text("".join(
            f"{hashlib.sha256(debug(f'cat {appdir}/{name}')).hexdigest()}  {name}\n"
            for name in (f"{app}.bin", f"{app}.dtbo", "shell.json", "BUILD-METADATA.txt")))
        install(sums, f"{appdir}/SHA256SUMS", replace=True)

subprocess.run(["e2fsck", "-fn", str(ROOT)], check=True)
with (BASE / "daphne015.wic").open("r+b") as image, ROOT.open("rb") as source:
    image.seek(262152 * 512)
    while chunk := source.read(1024 * 1024):
        image.write(chunk)
digest = hashlib.sha256((BASE / "daphne015.wic").read_bytes()).hexdigest()
(BASE / "daphne015.wic.sha256").write_text(f"{digest}  daphne015.wic\n")
print(f"Provisioned image SHA256: {digest}")
