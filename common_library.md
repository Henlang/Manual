# CommonLibrary

CommonLibrary is a set of small, optional Hen modules. It is not a standard
library: Hen has none yet (see [Current Limitations](limitations.md)). Each
module says what it needs, and a program imports only what it uses. All of
them use the C runtime.

| Module | Gives | Needs |
|--------|-------|-------|
| `heap` | `Heap<T>`: an object that owns a typed block of memory | C `malloc`, `calloc`, `realloc`, `free` |
| `mem` | `alloc(size)`, `alloc_zero(count, size)`, `release(block)`: untyped memory; the size is [checked](cast.md#room-for-a-type-sizeof) against what it is cast to | C `malloc`, `calloc`, `free` |
| `io` | `print`, `eprint`, `read`, `print_sint`, `print_s064`, `print_u064`, `print_real`, `print_fixed` | C `stdio` |
| `process` | `run(command)` | C `system` |
| `test` | `check(ok, what)`, `failed()`, `summary()` | `io` |
| `threads` | `start`, `join`, `detach`, `sleep`, `init`, `quit`, `lock`, `unlock`, and C11's `thrd_*`, `mtx_*` and `cnd_*` | TinyCThread, in the same folder |
| `C` | `modulus`: C's `%`, for code [heni](heni.md) translates | nothing |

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

heap.Heap a = heap.Heap<sint>(4);           # -- 4 sints, not cleared
a.put(0, 7);
a.resize(8);                                # -- 8 sints, the first 4 kept
sint x = a.get(0);                          # -- 7

heap.Heap z = heap.Heap<u008>(16, true);    # -- 16 bytes, all zero
```

| Member | Does |
|--------|------|
| `Heap<T>(n)` | `n` values of `T`, not cleared |
| `Heap<T>(n, zero)` | `n` values of `T`; all bytes zero when `zero` is true |
| `resize(n)` | grown or shrunk to `n` values; what fits is kept |
| `get(i)` | the value at `i` |
| `put(i, v)` | sets the value at `i` |
| `count` | how many values the block holds (read-only) |
