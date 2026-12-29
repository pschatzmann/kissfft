/*
 *  SPDX-License-Identifier: BSD-3-Clause
 *  See COPYING file for more information.
 */

// Applies the settings of kiss_arduino_config.h to the current platform.
// There is nothing to configure here.

#ifndef KISS_ARDUINO_PLATFORM_H
#define KISS_ARDUINO_PLATFORM_H

#include <stddef.h>

#if defined(ESP32) && defined(__has_include)
#  if __has_include("soc/soc_caps.h")
#    include "soc/soc_caps.h"   // provides SOC_CPU_HAS_FPU
#  endif
#endif

// Data type: int16_t if there is no FPU and nothing else has been selected
// SOC_CPU_HAS_FPU: ESP32, ESP32-S3, ESP32-P4
// __ARM_FP bit 2:  ARM with single precision FPU (e.g. Cortex-M4F, M7, M33)
// __riscv_flen:    RISC-V with FPU
#if (defined(SOC_CPU_HAS_FPU) && SOC_CPU_HAS_FPU) \
    || (defined(__ARM_FP) && (__ARM_FP & 0x4))     \
    || defined(__riscv_flen)
#  define KISSFFT_HAS_FPU
#endif

#if !defined(FIXED_POINT) && !defined(KISSFFT_HAS_FPU)
#  define FIXED_POINT 16
#endif

// Memory allocation: see kiss_arduino_malloc.c
#if !defined(KISS_FFT_MALLOC) && !defined(USE_SIMD)
#  ifdef __cplusplus
extern "C"
#  endif
void *kissfft_malloc(size_t size);
#  define KISS_FFT_MALLOC kissfft_malloc
#endif

#endif
