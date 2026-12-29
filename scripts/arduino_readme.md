## ARDUINO

This fork provides upstream KISS FFT as an Arduino library. It is based on
upstream release 131.2.0 plus the later commits on the upstream master branch,
which among other things make the alloc functions return NULL for invalid sizes.

### Installation

Download the library as zip and use Sketch -> Include Library -> Add .ZIP Library,
or clone it into the Arduino libraries folder:

```
cd ~/Documents/Arduino/libraries
git clone https://github.com/pschatzmann/kissfft.git
```

### Configuration

`kiss_arduino_config.h` selects the data type (`kiss_fft_scalar`) automatically:

| Processor                                                    | Data type                |
|--------------------------------------------------------------|--------------------------|
| with FPU, e.g. ESP32, ESP32-S3, ESP32-P4, RP2350, Cortex-M4F | float                    |
| without FPU, e.g. ESP8266, RP2040, AVR, ESP32-S2, ESP32-C3   | 16 bit fixed point (Q15) |

Earlier versions of this library used 16 bit fixed point on all processors, so
check code which assumes `int16_t` values.

You can override the selection with a compiler flag. It must apply to the whole
build: a `#define` in your sketch is not seen by the library.

| Flag                             | Data type |
|----------------------------------|-----------|
| `-DFIXED_POINT=16`               | Q15       |
| `-DFIXED_POINT=32`               | Q31       |
| `-DKISSFFT_IGNORE_ARDUINO_CONFIG` | float    |

Fixed point transforms scale the result by 1/nfft, float transforms do not.

### PSRAM

On ESP32 and on the Raspberry Pi Pico (arduino-pico core) the FFT
configurations are allocated in PSRAM by default. If there is no PSRAM, or it is
not enabled in the board menu, internal RAM is used. The setting is
`KISSFFT_USE_PSRAM` in `kiss_arduino_config.h`.

**PSRAM saves internal RAM but can make transforms much slower.** Measured with
float `kiss_fftr` on an ESP32 (240 MHz):

| FFT size | Configuration | Internal RAM | Configuration in PSRAM | Configuration and data in PSRAM |
|----------|---------------|--------------|------------------------|---------------------------------|
| 256      | 2.8 KB        | 0.09 ms      | 0.09 - 0.18 ms         | 0.09 - 0.25 ms                  |
| 1024     | 10 KB         | 0.41 ms      | 0.41 - 0.74 ms         | 0.42 - 1.04 ms                  |
| 4096     | 40 KB         | 1.8 ms       | 2.9 - 3.2 ms           | 7.2 - 7.8 ms                    |
| 8192     | 80 KB         | 3.1 ms       | 17 ms                  | 28 ms                           |

Where a range is given, the first value applies if the memory is still in the
cache (repeated transforms) and the second if other code has replaced the cache
content in between. The time to allocate a configuration is about the same in
both memories. Other processors and PSRAM types (e.g. octal PSRAM on the
ESP32-S3) will give different values; the Pico has not been measured.

If speed matters more than internal RAM:

- `-DKISSFFT_USE_PSRAM=0` uses the plain `malloc()` of the platform. On an ESP32
  with PSRAM enabled this is not enough for large FFTs: `malloc()` places blocks
  of more than 4 KB in PSRAM.
- To be sure that a configuration is in internal RAM, provide the memory
  yourself:

```cpp
size_t len = 0;
kiss_fftr_alloc(4096, 0, NULL, &len);  // determines the size
void *mem = heap_caps_malloc(len, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
kiss_fftr_cfg cfg = kiss_fftr_alloc(4096, 0, mem, &len);
// ... release it with free(mem)
```

### Performance

Real FFT (`kiss_fftr`) with 1024 points on an ESP32 at 240 MHz:

| Data type | Transform | Signal to noise ratio |
|-----------|-----------|-----------------------|
| float     | 406 us    | 139 dB                |
| Q15       | 937 us    | 49 dB                 |
| Q31       | 1313 us   | 145 dB                |

Allocating the configuration takes about 20 ms on this processor, because the
tables are calculated in double precision: allocate once and reuse it.

### ESP32 Workaround

`kiss_fix.h` provides `cpp_kiss_fft_alloc()` and `cpp_kiss_fft()`, which C++ code
can use if the C functions can not be linked.

### Upgrading from Upstream

The following commands copy the latest upstream version into this repository
and re-apply the Arduino changes:

```
scripts/migrate_upstream.py --dry-run
scripts/migrate_upstream.py
```


