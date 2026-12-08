"""Self-check scaffold: deviceinfo offsets vs stock boot.img + config checksum.

Run: python nura-port/check.py
"""
import hashlib
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

boot = ROOT.parent / "boot.img"

dv = {}
for line in (ROOT / "device-vivo-pd1612" / "deviceinfo").read_text().splitlines():
    m = re.match(r'^(deviceinfo_[a-z0-9_]+)="?([^"]*)"?$', line.strip())
    if m:
        dv[m.group(1)] = m.group(2)

hdr = boot.read_bytes()[:4096]
magic, ksz, kaddr, rsz, raddr, ssz, saddr, tags, pagesize, *_ = struct.unpack("<8s11I", hdr[:52])
assert magic == b"ANDROID!", magic
assert kaddr == 0x40080000, hex(kaddr)

base = int(dv["deviceinfo_flash_offset_base"], 16)
assert base + int(dv["deviceinfo_flash_offset_kernel"], 16) == kaddr
assert base + int(dv["deviceinfo_flash_offset_ramdisk"], 16) == raddr
assert base + int(dv["deviceinfo_flash_offset_tags"], 16) == tags
assert int(dv["deviceinfo_flash_pagesize"]) == pagesize
assert dv["deviceinfo_arch"] == "aarch64"
assert dv["deviceinfo_flash_method"] == "mtkclient"

cfg = ROOT / "linux-vivo-pd1612" / "config-vivo-pd1612.aarch64"
digest = hashlib.sha512(cfg.read_bytes()).hexdigest()
apkbuild = (ROOT / "linux-vivo-pd1612" / "APKBUILD").read_text()
assert digest in apkbuild, "config sha512 mismatch in APKBUILD"
assert (ROOT / "kernel-patches" / "dts" / "bbk6750_66_m.dts").exists()
assert (ROOT / "kernel-patches" / "board" / "dct" / "dct" / "cust.dtsi").exists()
assert (ROOT / "kernel-patches" / "board" / "dct" / "dct" / "codegen.dws").exists()
print("OK: offsets match boot.img, checksums consistent")
