/*
 *  Copyright (c) 2003-2010, Mark Borgerding. All rights reserved.
 *  This file is part of KISS FFT - https://github.com/mborgerding/kissfft
 *
 *  SPDX-License-Identifier: BSD-3-Clause
 *  See COPYING file for more information.
 */

#ifndef KISS_ARDUINO_CONFIG_H
#define KISS_ARDUINO_CONFIG_H

// Configuration File for Arduino. Change the settings here or define them as
// compiler flags. Do not define them in your sketch: the library itself would
// not see them.

// Data type: by default float on processors with a floating point unit (FPU),
// otherwise 16 bit integers. Uncomment to use 16 or 32 bit integers. For float
// on a processor without an FPU, define KISSFFT_IGNORE_ARDUINO_CONFIG as a
// compiler flag.
//#define FIXED_POINT 16

// PSRAM: 1 allocates the FFT configurations in PSRAM, falling back to internal
// RAM if there is none. 0 uses the plain malloc() of the platform.
// Supported on ESP32 and on the Raspberry Pi Pico (arduino-pico core).
#ifndef KISSFFT_USE_PSRAM
#  define KISSFFT_USE_PSRAM 1
#endif

#include "kiss_arduino_platform.h"

#endif
