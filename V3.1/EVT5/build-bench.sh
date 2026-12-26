#!/bin/sh
set -eu
pkg=${SEEED_PACKAGES:-$HOME/Library/Arduino15/packages/Seeeduino}
core=$pkg/hardware/nrf52/1.1.13/cores/nRF5
mdk=$core/nordic/nrfx/mdk
api=$core/nordic/softdevice/s132_nrf52_6.1.1_API/include
export PATH="$pkg/tools/arm-none-eabi-gcc/9-2019q4/bin:$PATH"
mkdir -p build
arm-none-eabi-gcc -Os -std=gnu11 -Wall -Wextra -Werror -Wno-unused-parameter -mcpu=cortex-m4 -mthumb -mfloat-abi=soft -ffunction-sections -fdata-sections -DNRF52832_XXAA -DS132 -DSOFTDEVICE_PRESENT -DNRF_SD_BLE_API_VERSION=6 -I"$mdk" -I"$api" -I"$api/nrf52" -I"$pkg/tools/CMSIS/5.7.0/CMSIS/Core/Include" -nostartfiles -L"$core/linker" -T"$core/linker/nrf52832_s132_v6.ld" -Wl,--gc-sections bench.c "$mdk/system_nrf52.c" -o build/bench.elf
arm-none-eabi-size build/bench.elf
arm-none-eabi-objcopy -O ihex build/bench.elf build/bench.hex
arm-none-eabi-nm -S build/bench.elf | grep " B trace$"
