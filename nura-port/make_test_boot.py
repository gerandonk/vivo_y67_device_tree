"""Build a minimal test boot.img: Nura kernel (Image.gz-dtb) + Alpine busybox initramfs.

Usage: python make_test_boot.py [--download]
Output: boot_nura_test.img next to this script.
"""
import gzip
import hashlib
import io
import os
import shutil
import struct
import sys
import tarfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), "nura-kernel-vivo-pd1612")
KERNEL = os.path.join(ART, "Image.gz-dtb")
OUT = os.path.join(HERE, "boot_nura_test.img")
MINIROOT = os.path.join(HERE, "alpine-minirootfs.tar.gz")
URL = "https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/aarch64/alpine-minirootfs-3.25.0-aarch64.tar.gz"

INIT = b"""#!/bin/busybox sh
/bin/busybox --install -s /bin
mount -t proc none /proc
mount -t sysfs none /sys
mount -t devtmpfs none /dev 2>/dev/null
echo
echo "==== NURA KERNEL TEST ===="
uname -a
cat /proc/version
cat /proc/cmdline
echo "=========================="
exec /bin/sh
"""


def cpio_newc(entries):
    """entries: list of (name, mode, data)"""
    out = io.BytesIO()
    ino = 1
    for name, mode, data in entries:
        if isinstance(name, str):
            name = name.encode()
        hdr = b"070701"
        fields = [ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name) + 1, 0]
        hdr += b"".join(b"%08X" % f for f in fields)
        out.write(hdr + name + b"\0")
        out.write(b"\0" * ((4 - (len(hdr) + len(name) + 1) % 4) % 4))
        out.write(data)
        out.write(b"\0" * ((4 - len(data) % 4) % 4))
        ino += 1
    # trailer
    hdr = b"070701" + b"".join(b"%08X" % f for f in [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 11, 0])
    out.write(hdr + b"TRAILER!!!\0")
    out.write(b"\0" * ((4 - (len(hdr) + 11) % 4) % 4))
    return out.getvalue()


def build_initramfs():
    if not os.path.exists(MINIROOT):
        print("downloading", URL)
        urllib.request.urlretrieve(URL, MINIROOT)
    tf = tarfile.open(MINIROOT, "r:gz")
    want = {"bin/busybox", "lib/ld-musl-aarch64.so.1"}
    found = {}
    for m in tf.getmembers():
        n = m.name.lstrip("./")
        if n in want:
            found[n] = tf.extractfile(m).read()
    busybox = found["bin/busybox"]
    libc = found["lib/ld-musl-aarch64.so.1"]
    entries = [
        ("bin", 0o040755, b""),
        ("lib", 0o040755, b""),
        ("bin/busybox", 0o100755, busybox),
        ("lib/ld-musl-aarch64.so.1", 0o100755, libc),
        ("init", 0o100755, INIT),
    ]
    return gzip.compress(cpio_newc(entries), 9)


def mkbootimg(kernel, ramdisk, cmdline):
    page = 2048
    kernel_addr, ramdisk_addr, tags_addr, second_addr = 0x40080000, 0x45000000, 0x44000000, 0x40F00000

    def pad(b):
        return b + b"\0" * ((page - len(b) % page) % page)

    hdr = bytearray(1632)
    hdr[0:8] = b"ANDROID!"
    struct.pack_into("<10I", hdr, 8, len(kernel), kernel_addr, len(ramdisk), ramdisk_addr, 0, second_addr, tags_addr, page, 0, 0)
    hdr[48:48 + 16] = b"nura-test".ljust(16, b"\0")
    hdr[64:64 + 512] = cmdline.encode().ljust(512, b"\0")
    sha = hashlib.sha1()
    sha.update(struct.pack("<8I", len(kernel), len(ramdisk), 0, 0, page, 0, 0, 0))
    sha.update(kernel)
    sha.update(ramdisk)
    hdr[608:640] = sha.digest()
    hdr[640 + 512:640 + 512 + 32] = b"".ljust(32, b"\0")  # extra_cmdline
    return pad(bytes(hdr)) + pad(kernel) + pad(ramdisk)


def main():
    kernel = open(KERNEL, "rb").read()
    ramdisk = build_initramfs()
    img = mkbootimg(kernel, ramdisk, "bootopt=64S3,32N2,64N2 console=tty0 console=ttyMT3,921600n1")
    with open(OUT, "wb") as f:
        f.write(img)
    print("kernel  %d bytes" % len(kernel))
    print("ramdisk %d bytes" % len(ramdisk))
    print("boot.img %d bytes -> %s" % (len(img), OUT))
    assert len(img) <= 16 * 1024 * 1024, "boot partition is 16 MB"
    assert img[:8] == b"ANDROID!"


if __name__ == "__main__":
    main()
