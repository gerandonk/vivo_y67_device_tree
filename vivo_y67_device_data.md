# Vivo Y67 (PD1612) — Data Ekstraksi ADB

## Identitas
- Serial: RGFY5SS899999999
- Model: vivo Y67 (PD1612)
- Brand/Manufacturer: vivo
- Android: 6.0 (API 23)
- Build: MRA58K / PD1612_D_1.11.58
- Fingerprint: vivo/PD1612/PD1612:6.0/MRA58K/1745763339:user/release-keys
- Security patch: 2018-08-05
- Kernel: 3.18.22+ (aarch64), build Apr 27 2025
- Board/Platform: bbk6750_66_m / MT6750 (MediaTek MT6750)
- CPU: ARM Cortex-A53 (0xd03), 8-core, arm64-v8a
- RAM: 3946560 kB (~3.9 GB)
- Screen: 720x1280, density 320

## Storage/Partitions (mmcblk0, 29.1 GB total)
p1 recovery
p2 para
p3 expdb
p4 frp
p5 ppl
p6 nvdata
p7 backup
p8 survival
p9 reserved
p10 cust
p11 apps
p12 metadata
p13 protect1
p14 protect2
p15 seccfg
p16 oemkeystore
p17 proinfo
p18 md1img
p19 md1dsp
p20 md1arm7
p21 md3img
p22 nvram
p23 lk
p24 lk2
p25 boot
p26 logo
p27 tee1
p28 tee2
p29 secro
p30 keystore
p31 system
p32 cache
p33 userdata
p34 flashinfo

## recovery.fstab
/boot emmc boot
/cache ext4 /dev/block/mmcblk0p4  (note: p4=frp; fstab lama tidak sinkron)
/data ext4 /dev/block/mmcblk0p5   (note: p5=ppl)
/misc emmc misc
/recovery emmc recovery
/sdcard vfat /dev/block/mmcblk0p6 (note: p6=nvdata)
/system ext4 /dev/block/mmcblk0p3 (note: p3=expdb)

## Build props (MediaTek)
- ro.board.platform=mt6750
- ro.mediatek.platform=MT6755
- ro.mediatek.project.path=device/bbk/bbk6750_66_m
- ro.mediatek.version.release=alps-mp-m0.mp7-V2.10_bbk6750.66.m_P312
- ro.mtk_volte_support=1, ims, soter, trustonic tee, widevine L3

## Catatan Porting
- Recovery fstab lama tidak cocok dengan partisi aktual; perlu fstab yang benar untuk recovery/TWRP.
- Kernel source kemungkinan perlu dari MediaTek ALPS (mt6750) + BBK device tree.
- Bootloader status: verified boot orange (kemungkinan unlocked/modified).
- Tidak ada akses root via adb root/su; ekstraksi vendor blob butuh root/recovery.