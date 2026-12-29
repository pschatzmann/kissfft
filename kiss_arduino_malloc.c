/*
 *  SPDX-License-Identifier: BSD-3-Clause
 *  See COPYING file for more information.
 */

// The memory allocation of the Arduino library for all platforms. The memory is
// released with free().

#if defined(ARDUINO) && !defined(KISSFFT_IGNORE_ARDUINO_CONFIG)

#include <stdlib.h>
#include "kiss_arduino_config.h"

#if KISSFFT_USE_PSRAM && defined(ESP32)
#  include "esp_heap_caps.h"
#elif KISSFFT_USE_PSRAM && defined(ARDUINO_ARCH_RP2040) && !defined(ARDUINO_ARCH_MBED)
void *pmalloc(size_t size);   // returns NULL if there is no PSRAM
#endif

void *kissfft_malloc(size_t size) {
#if KISSFFT_USE_PSRAM && defined(ESP32)
    return heap_caps_malloc_prefer(size, 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT,
                                   MALLOC_CAP_DEFAULT);
#elif KISSFFT_USE_PSRAM && defined(ARDUINO_ARCH_RP2040) && !defined(ARDUINO_ARCH_MBED)
    void *result = pmalloc(size);
    return result != NULL ? result : malloc(size);
#else
    return malloc(size);
#endif
}

#endif
