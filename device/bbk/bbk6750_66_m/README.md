# Build steps — Vivo Y67 (bbk6750_66_m / MT6750)

## Prasyarat
- Linux (Ubuntu 20.04/22.04), disk ≥250 GB, RAM ≥16 GB, CPU multi-core.
- Paket build: `build-essential`, `git`, `repo`, `python3`, `openjdk-8/11`, `bc`, `bison`, `flex`, `libssl-dev`.
- Source: AOSP/LineageOS sesuai target (Android 6.0/7.x lebih realistis untuk MT6750).

## Siapkan source
```bash
mkdir -p ~/android/lineage && cd ~/android/lineage
repo init -u https://github.com/LineageOS/android.git -b <branch>
repo sync -c -j$(nproc)
```

## Masukkan device tree
Copy folder `device/bbk/bbk6750_66_m` ke source tree:
```bash
cp -r /path/to/device/bbk/bbk6750_66_m ~/android/lineage/device/bbk/
```

## Kernel
- Dapatkan kernel source MT6750 (MediaTek ALPS) + config dari stock.
- Letakkan di `kernel/bbk/bbk6750_66_m` atau sesuaikan `TARGET_KERNEL_SOURCE`.
- Build kernel: `make bbk6750_66_m_defconfig && make -j$(nproc)`.

## Vendor blobs
- Ekstrak dari stock ROM/recovery (butuh root/recovery): `extract-files.sh` atau manual ke `vendor/bbk/bbk6750_66_m`.

## Build TWRP (cloud/PC, disk >=100 GB)
```bash
mkdir -p ~/twrp && cd ~/twrp
repo init -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_omni.git -b twrp-9.0  # sesuaikan versi
repo sync -c -j$(nproc)
cp -r /path/to/device/bbk/bbk6750_66_m ~/twrp/device/bbk/
source build/envsetup.sh
lunch omni_bbk6750_66_m-eng
make -j$(nproc) recoveryimage
```
Hasil: `out/target/product/bbk6750_66_m/recovery.img`.

## Flash TWRP
- Via SP Flash Tool (MTK) ke partisi recovery (p1) dengan scatter stock.
- Atau fastboot: `fastboot flash recovery recovery.img` (jika bootloader benar-benar unlocked).

## Flash (MTK)
- Gunakan SP Flash Tool dengan scatter file dari stock.
- Atau fastboot jika bootloader unlocked: `fastboot flash recovery out/.../recovery.img`.
- Selalu backup NVRAM/protect1/protect2 sebelum flash.

## Catatan partisi (terkoreksi)
Lihat `recovery.fstab` di folder ini. Fstab lama stock tidak sinkron dengan partisi aktual.
```
/boot      p25
/recovery  p1
/system    p31
/cache     p32
/data      p33
```