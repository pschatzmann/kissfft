# KISS FFT [![Build Status](https://travis-ci.com/mborgerding/kissfft.svg?branch=master)](https://travis-ci.com/mborgerding/kissfft)

KISS FFT - A mixed-radix Fast Fourier Transform based up on the principle,
"Keep It Simple, Stupid."

There are many great fft libraries already around.  Kiss FFT is not trying
to be better than any of them.  It only attempts to be a reasonably efficient,
moderately useful FFT that can use fixed or floating data types and can be
incorporated into someone's C program in a few minutes with trivial licensing.

## USAGE:

The basic usage for 1-d complex FFT is:

```c
    #include "kiss_fft.h"
    kiss_fft_cfg cfg = kiss_fft_alloc( nfft ,is_inverse_fft ,0,0 );
    while ...

        ... // put kth sample in cx_in[k].r and cx_in[k].i

        kiss_fft( cfg , cx_in , cx_out );

        ... // transformed. DC is in cx_out[0].r and cx_out[0].i

    kiss_fft_free(cfg);
```
 - **Note**: frequency-domain data is stored from dc up to 2pi.
    so cx_out[0] is the dc bin of the FFT
    and cx_out[nfft/2] is the Nyquist bin (if exists)

Declarations are in "kiss_fft.h", along with a brief description of the
functions you'll need to use.

Code definitions for 1d complex FFTs are in kiss_fft.c.

You can do other cool stuff with the extras you'll find in tools/
> - multi-dimensional FFTs
> - real-optimized FFTs  (returns the positive half-spectrum:
    (nfft/2+1) complex frequency bins)
> - fast convolution FIR filtering (not available for fixed point)
> - spectrum image creation

The core fft and most tools/ code can be compiled to use float, double,
 Q15 short or Q31 samples. The default is float.

### Forward and inverse scaling

For floating-point builds (`float` or `double`), neither direction is
normalized. A forward transform followed by an inverse transform returns
`nfft` times the original input. Divide each inverse output sample by
`nfft` to recover the input:

```c
    /* After kiss_fft(inverse_cfg, spectrum, recovered): */
    for (int k = 0; k < nfft; ++k) {
        recovered[k].r /= nfft;
        recovered[k].i /= nfft;
    }
```

The same convention applies to `kiss_fft_stride()` and the real transform
pair `kiss_fftr()` / `kiss_fftri()`. For the real pair, divide the `nfft`
real output samples by the original real transform length, not by the
number of complex frequency bins (`nfft / 2 + 1`).

Fixed-point builds scale internally in both directions to prevent overflow;
do not apply the floating-point normalization recipe to them.

## BUILDING:

There are two functionally-equivalent build systems supported by kissfft:

 - Make (traditional Makefiles for Unix / Linux systems)
 - CMake (more modern and feature-rich build system developed by Kitware)

To build kissfft, the following build environment can be used:

 - GNU build environment with GCC, Clang and GNU Make or CMake (>= 3.10)
 - Microsoft Visual C++ (MSVC) with CMake (>= 3.10)

Additional libraries required to build and test kissfft include:

 - libpng for psdpng tool,
 - libfftw3 to validate kissfft results against it,
 - Python 3 with Numpy to validate kissfft results against it.
 - OpenMP supported by GCC, Clang or MSVC for multi-core FFT transformations

While no tests have been performed to date, kissfft can likely be built using
environments like Cygwin and MinGW when targeting the Windows platform.

Both Make and CMake builds are easily configurable:

 - `KISSFFT_DATATYPE=<datatype>` (for Make) or `-DKISSFFT_DATATYPE=<datatype>`
   (for CMake) denote the principal datatype used by kissfft. It can be one
   of the following:

   - float (default)
   - double
   - int16_t
   - int32_t
   - simd (requires SSE instruction set support on target CPU)

 - `KISSFFT_OPENMP=1` (for Make) or `-DKISSFFT_OPENMP=ON` (for CMake) builds kissfft
   with OpenMP support. Please note that a supported compiler is required and this
   option is turned off by default.

 - `KISSFFT_STATIC=1` (for Make) or `-DKISSFFT_STATIC=ON` (for CMake) instructs
   the builder to create static library ('.lib' for Windows / '.a' for Unix or Linux).
   By default, this option is turned off and the shared library is created
   ('.dll' for Windows, '.so' for Linux or Unix, '.dylib' for Mac OSX)

 - `-DKISSFFT_TEST=OFF` (for CMake) disables building tests for kissfft. On Make,
   building tests is done separately by 'make testall' or 'make testsingle', so
   no specific setting is required.

 - `KISSFFT_TOOLS=0` (for Make) or `-DKISSFFT_TOOLS=OFF` (for CMake) builds kissfft
    without command-line tools like 'fastconv'. By default the tools are built.

    - `KISSFFT_USE_ALLOCA=1` (for Make) or `-DKISSFFT_USE_ALLOCA=ON` (for CMake)
       build kissfft with 'alloca' usage instead of 'malloc' / 'free'.

    - `PREFIX=/full/path/to/installation/prefix/directory` (for Make) or
      `-DCMAKE_INSTALL_PREFIX=/full/path/to/installation/prefix/directory` (for CMake)
      specifies the prefix directory to install kissfft into.

For example, to build kissfft as a static library with 'int16_t' datatype and
OpenMP support using Make, run the command from kissfft source tree:

```bash
make KISSFFT_DATATYPE=int16_t KISSFFT_STATIC=1 KISSFFT_OPENMP=1 all
```

The same configuration for CMake is:

```bash
mkdir build && cd build
cmake -DKISSFFT_DATATYPE=int16_t -DKISSFFT_STATIC=ON -DKISSFFT_OPENMP=ON ..
make all
```

To specify '/tmp/1234' as installation prefix directory, run:


```bash
make PREFIX=/tmp/1234 KISSFFT_DATATYPE=int16_t KISSFFT_STATIC=1 KISSFFT_OPENMP=1 install
```

or

```bash
mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/tmp/1234 -DKISSFFT_DATATYPE=int16_t -DKISSFFT_STATIC=ON -DKISSFFT_OPENMP=ON ..
make all
make install
```

## TESTING:

To validate the build configured as an example above, run the following command from
kissfft source tree:

```bash
make KISSFFT_DATATYPE=int16_t KISSFFT_STATIC=1 KISSFFT_OPENMP=1 testsingle
```

if using Make, or:

```bash
make test
```

if using CMake.

To test all possible build configurations, please run an extended testsuite from
kissfft source tree:

```bash
sh test/kissfft-testsuite.sh
```

Please note that the extended testsuite takes around 20-40 minutes depending on device
it runs on. This testsuite is useful for reporting bugs or testing the pull requests.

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


## BACKGROUND

I started coding this because I couldn't find a fixed point FFT that didn't
use assembly code.  I started with floating point numbers so I could get the
theory straight before working on fixed point issues.  In the end, I had a
little bit of code that could be recompiled easily to do ffts with short, float
or double (other types should be easy too).

Once I got my FFT working, I was curious about the speed compared to
a well respected and highly optimized fft library.  I don't want to criticize
this great library, so let's call it FFT_BRANDX.
During this process, I learned:

> 1. FFT_BRANDX has more than 100K lines of code. The core of kiss_fft is about 500 lines (cpx 1-d).
> 2. It took me an embarrassingly long time to get FFT_BRANDX working.
> 3. A simple program using FFT_BRANDX is 522KB. A similar program using kiss_fft is 18KB (without optimizing for size).
> 4. FFT_BRANDX is roughly twice as fast as KISS FFT in default mode.

It is wonderful that free, highly optimized libraries like FFT_BRANDX exist.
But such libraries carry a huge burden of complexity necessary to extract every
last bit of performance.

**Sometimes simpler is better, even if it's not better.**

## FREQUENTLY ASKED QUESTIONS:
> Q: Can I use kissfft in a project with a ___ license?</br>
> A: Yes.  See LICENSE below.

> Q: Why don't I get the output I expect?</br>
> A: The two most common causes of this are
> 	1) scaling : is there a constant multiplier between what you got and what you want?
> 	2) mixed build environment -- all code must be compiled with same preprocessor
> 	definitions for FIXED_POINT and kiss_fft_scalar

> Q: Will you write/debug my code for me?</br>
> A: Probably not unless you pay me.  I am happy to answer pointed and topical questions, but
> I may refer you to a book, a forum, or some other resource.


## PERFORMANCE
    (on Athlon XP 2100+, with gcc 2.96, float data type)

Kiss performed 10000 1024-pt cpx ffts in .63 s of cpu time.
For comparison, it took md5sum twice as long to process the same amount of data.
Transforming 5 minutes of CD quality audio takes less than a second (nfft=1024).

**DO NOT:**
- use Kiss if you need the Fastest Fourier Transform in the World
- ask me to add features that will bloat the code

## UNDER THE HOOD

Kiss FFT uses a time decimation, mixed-radix, out-of-place FFT. If you give it an input buffer<br>
and output buffer that are the same, a temporary buffer will be created to hold the data.

No static data is used.  The core routines of kiss_fft are thread-safe (but not all of the tools directory).

No scaling is done for the floating point version (for speed).<br>
Scaling is done both ways for the fixed-point version (for overflow prevention).

Optimized butterflies are used for factors 2,3,4, and 5.

The real (i.e. not complex) optimization code only works for even length ffts.  It does two half-length
FFTs in parallel (packed into real&imag), and then combines them via twiddling.  The result is
nfft/2+1 complex frequency bins from DC to Nyquist.  If you don't know what this means, search the web.

The fast convolution filtering uses the overlap-scrap method, slightly
modified to put the scrap at the tail.

## LICENSE
    Revised BSD License, see COPYING for verbiage.
    Basically, "free to use&change, give credit where due, no guarantees"
    Note this license is compatible with GPL at one end of the spectrum and closed, commercial software at
    the other end.  See http://www.fsf.org/licensing/licenses

## TODO
 - Add real optimization for odd length FFTs
 - Document/revisit the input/output fft scaling
 - Make doc describing the overlap (tail) scrap fast convolution filtering in kiss_fastfir.c
 - Test all the ./tools/ code with fixed point (kiss_fastfir.c doesn't work, maybe others)

## AUTHOR
    Mark Borgerding
    Mark@Borgerding.net
