#!/bin/sh
# Adds the Vivo Y67 (bbk6750_66_m) board to a kernel_vivo_y67 checkout.
# Usage: apply_board.sh /path/to/kernel
set -eu

K="${1:?usage: apply_board.sh <kernel-dir>}"
HERE=$(cd "$(dirname "$0")" && pwd)

cp "$HERE/dts/bbk6750_66_m.dts" "$K/arch/arm64/boot/dts/"

mkdir -p "$K/drivers/misc/mediatek/mach/mt6755/bbk6750_66_m/dct/dct"
cp "$HERE/board/dct/dct/cust.dtsi" \
   "$HERE/board/dct/dct/codegen.dws" \
   "$K/drivers/misc/mediatek/mach/mt6755/bbk6750_66_m/dct/dct/"

echo "board bbk6750_66_m installed:"
ls -l "$K/arch/arm64/boot/dts/bbk6750_66_m.dts"
