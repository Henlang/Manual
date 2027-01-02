# CommonLibrary

CommonLibrary is a set of small, optional Hen modules. It is not a standard
library: Hen has none yet (see [Current Limitations](limitations.md)). Each
module says what it needs, and a program imports only what it uses. All of
them use the C runtime.

| Module | Gives | Needs |
|--------|-------|-------|
| `heap` | `Heap<T>`: an object that owns a typed block of memory | C `malloc`, `calloc`, `realloc`, `free` |
| `mem` | `alloc(size)`, `alloc_zero(count, size)`, `release(block)`: untyped memory, all zero; the size is [checked](cast.md#room-for-a-type-sizeof) against what it is cast to | C `malloc`, `calloc`, `free` |
| `io` | `print`, `eprint`, `read`, `print_sint`, `print_s064`, `print_u064`, `print_real`, `print_fixed` | C `stdio` |
| `process` | `run(command)` | C `system` |
| `test` | `check(ok, what)`, `failed()`, `summary()` | `io` |
| `threads` | `start`, `join`, `detach`, `sleep`, `init`, `quit`, `lock`, `unlock`, and C11's `thrd_*`, `mtx_*` and `cnd_*` | TinyCThread, in the same folder |
| `C` | [the C standard library](#c), a module for each header; `modulus`: C's `%`, for code [heni](heni.md) translates | the C library, for what is used |

Put the CommonLibrary folder on `--module-path` (in CMake,
`HEN_MODULE_PATH`), and import modules by name:

```hen
# import module "io" as io;
# import module "test" as test;

proc main as () s032 {
    test.check(1 + 1 == 2, @(.direct) ptrof("one plus one"));
    return test.summary();
}
```

## C

The C standard library, for when you want C itself. Each header is a module
inside `C`, named as the header is, without `std`:

```hen
# import module "C" as C;

main {
    C.io.printf(@(.direct) ptrof("%d %d\n\0"), 3, 4);
    r064 x = C.math.pow(2.0, 10.0);
    C.io.printf(@(.direct) ptrof("%g\n\0"), x);
}
```

| Module | C header |
|--------|----------|
| `C.io`, `C.lib`, `C.def`, `C.int` | `<stdio.h>`, `<stdlib.h>`, `<stddef.h>`, `<stdint.h>` |
| `C.string`, `C.ctype`, `C.math`, `C.time` | `<string.h>`, `<ctype.h>`, `<math.h>`, `<time.h>` |
| `C.errno`, `C.signal`, `C.locale`, `C.fenv` | `<errno.h>`, `<signal.h>`, `<locale.h>`, `<fenv.h>` |
| `C.float`, `C.limits`, `C.inttypes`, `C.complex` | `<float.h>`, `<limits.h>`, `<inttypes.h>`, `<complex.h>` |
| `C.wchar`, `C.wctype`, `C.uchar` | `<wchar.h>`, `<wctype.h>`, `<uchar.h>` |

Names and arguments are C's, and so are the dangers: nobody checks that
`%d` is given an integer. What differs:

- **Files and blocks are [resources](resources.md).** What `fopen`,
  `malloc`, `calloc` and `realloc` give is tracked: a
  missing `fclose` or `free` is a compile error. When the result is null
  there is nothing to release, and `rsrc_leak` says so:

  ```hen
  Raw<%^C.io.FILE> f = C.io.fopen(ptrof("a.txt\0"), ptrof("r\0"));
  if f == 0 {
      rsrc_leak(f);
      return;
  }
  C.io.fclose(f);
  ```

- `stdin`, `stdout` and `stderr` are procedures: `C.io.stdout()`.
- `errno` is `C.errno.get()`, and `C.errno.put(n)` sets it.
- C's `long` is `C.def.long`: 32 bits on Windows, 64 on 64-bit Linux and macOS.
- `strchr` and the other searches give a read-only pointer.

These modules are what [`heni --std-c`](heni.md#the-c-standard-library) makes
on 64-bit Windows. For another system, run it there, and put its folder on
`--module-path`.

Left out: everything with `long double` or `va_list`, the `_fast` and
`_least` integers, `<assert.h>` (Hen has [`assert`](error_handling.md)),
`<stdarg.h>` ([`Varg`](procedure.md#variable-arguments)), `<threads.h>`
([`threads`](#threads)), and the headers that are macros or need the C
compiler: `<setjmp.h>`, `<stdatomic.h>`, `<stdbool.h>`, `<tgmath.h>`.

## threads

Threads and locks, [checked while compiling](threads.md), for Windows, Linux
and macOS. The C part is TinyCThread (zlib licence), in CommonLibrary's
`tinycthread` folder: compile it once and link it.

```sh
cc -O2 -c tinycthread/tinycthread.c -o tinycthread.o
henc main.hen tinycthread.o -o main
```

| Member | Does |
|--------|------|
| `start<T>(run, job)` | runs `run(job)` on a thread; gives a `Thread`, or an error |
| `join(t)` | waits until it has ended; gives what `run` returned |
| `detach(t)` | lets it run by itself; it must borrow nothing |
| `sleep(ms)` | does nothing for so many milliseconds |
| `init(m)`, `quit(m)` | makes a `Mutex` ready before its first use, and takes it down |
| `lock(m)`, `unlock(m)` | takes the lock, and gives it back |

## heap

`Heap<T>` is a [template object](object.md#template-objects) that owns one
block of `T` values, which knows its length. The block never leaves the
object and is freed when the object is taken down, so a leak, a double
free or a use after free cannot happen, and every index is checked.
Running out of memory aborts, and so does a size that overflows. `T`
cannot be a resource.

```hen
# import module "heap" as heap;

main {
    heap.Heap a = heap.Heap<sint>(4);           # -- 4 sints, all 0
    a.put(0, 7);
    a.resize(8);                                # -- 8 sints: the first 4 kept, the rest 0
    sint x = a.get(0);                          # -- 7
}
```

| Member | Does |
|--------|------|
| `Heap<T>(n)` | `n` values of `T`, all zero |
| `resize(n)` | grown or shrunk to `n` values; what fits is kept, what is new is zero |
| `get(i)` | the value at `i` |
| `put(i, v)` | sets the value at `i` |
| `count` | how many values the block holds (read-only) |
