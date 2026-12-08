# Port Nura → Vivo Y67 (PD1612 / MT6750)

Scaffold pmaports untuk porting [Nura](https://wiki.nura.eco/wiki/Porting_to_a_new_device) (Alpine-based)
ke Vivo Y67. Semua build harus di Linux (WSL2/VM) — pmbootstrap tidak jalan di Windows.

## Isi

```
device-vivo-pd1612/     # device package (deviceinfo)
linux-vivo-pd1612/      # downstream kernel package
wiki-device-page.wikitext
```

## Fakta device (dari device, bukan tebakan)

| Item | Nilai | Sumber |
|---|---|---|
| SoC | MediaTek MT6750 (8×A53) | `/proc/cpuinfo`, `getprop` |
| Arch | aarch64 | `uname -m` |
| Kernel stock | 3.18.22+ | `uname -r` |
| Boot image | header v0, pagesize 2048 | `bootinfo.py` di `boot.img` |
| kernel addr | 0x40080000 | header boot.img |
| ramdisk addr | 0x45000000 | header boot.img |
| tags addr | 0x44000000 | header boot.img |
| second addr | 0x40f00000 | header boot.img |
| Cmdline | `bootopt=64S3,32N2,64N2` | header boot.img |
| system | `/dev/block/mmcblk0p31` (3 GB) | `vivo_y67_device_data.md` |
| boot | `/dev/block/mmcblk0p25` (16 MB) | idem |

## Kernel source

`https://github.com/Wenhi/kernel_vivo_y67` branch `3.18`, commit
`37606f1c28de62207a0f54b024dda836dbdbf477`, versi 3.18.22.
Defconfig `y67_flexy_defconfig` (sudah disalin ke `config-vivo-pd1612.aarch64`).

Catatan: defconfig memakai `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE_NAMES="even6755_65u_m"`.
DTB hanya tersedia untuk varian itu (`drivers/misc/mediatek/mach/mt6755/even6755_65u_m/`).
Kalau panel/touchscreen tidak jalan, tulis DTS baru untuk `bbk6750_66_m` — ini titik kerja utama porting.

Downstream kernel → kategori `downstream`, fitur terbatas (fbdev, tanpa DRM, tanpa HAL Android).

## Build (Linux)

```bash
# 1. pmbootstrap
pip install --user pmbootstrap
pmbootstrap init          # vendor: vivo, codename: pd1612, kernel: downstream

# 2. salin paket ke pmaports
cp -r device-vivo-pd1612 linux-vivo-pd1612 \
  ~/.local/var/pmbootstrap/cache_git/pmaports/device/downstream/

# 3. build
pmbootstrap checksum linux-vivo-pd1612
pmbootstrap checksum device-vivo-pd1612
pmbootstrap build linux-vivo-pd1612
pmbootstrap build device-vivo-pd1612

# 4. image
pmbootstrap install
```

## Kernel board `bbk6750_66_m`

CI memakai `nura-port/kernel-patches/apply_board.sh <kernel>`.
- DTS baru: `nura-port/kernel-patches/dts/bbk6750_66_m.dts` (modulasi dari `even6755_65u_m.dts`: model Vivo Y67, RAM 4 GB, panel H546DAN08).
- Board drvgen: `nura-port/kernel-patches/board/dct/dct/`.
- Config: `CONFIG_ARCH_MTK_PROJECT="bbk6750_66_m"`, DTB names `bbk6750_66_m`, LCM `H546DAN08` (720x1280), alternatif panel: `TDO_BD0546U71070`, `TDO_BD0546U71067`, `HX8399_C_CSHMDS11487QR`, `R63315_GWMD13752A`.

## Flash

Bootloader stock tidak punya fastboot yang bisa dipakai; deviceinfo memakai **mtkclient** (BROM),
partisi rootfs = `system`.

```bash
# WAJIB backup dulu (sekali, sebelum apa pun):
mtkclient r boot boot_stock.img
mtkclient r system system_stock.img      # opsional, 3 GB
mtkclient r userdata userdata_stock.img  # opsional

# flash
pmbootstrap flasher flash_rootfs
pmbootstrap flasher flash_kernel
```

Rollback: `mtkclient w boot boot_stock.img` (atau SP Flash Tool mode Download dengan scatter,
atau restore nandroid TWRP). Jangan pernah restore NV dari backup SP Flash Tool.

## Ekspektasi realistis

- Boot + display (fbdev) + touchscreen: mungkin, asal DTB cocok.
- Wi-Fi/BT: perlu `firmware-vivo-pd1612` (blob MTK) — paket terpisah, fase 2.
- Audio, kamera, modem/RIL, GPU: tidak jalan tanpa HAL Android. Ini batas downstream kernel, bukan bug.
- Bootloader ter-unlock (TWRP sudah terpasang). Jangan kunci ulang.

## Langkah berikut

1. Jalankan `pmbootstrap init` + build di Linux, lihat error compile pertama
   (kernel 3.18 sering butuh patch GCC modern: `-fno-pic`, `-Wno-*`, `asmlinkage`).
2. Flash kernel saja ke `boot`, uji apakah kernel Nura bisa boot initramfs.
3. Kalau panel mati: bikin DTS `bbk6750_66_m` dari downstream tree BBK/MT6750.
4. Baru pikirkan firmware Wi-Fi dan wiki device page (draf sudah ada).
