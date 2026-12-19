# CommonLibrary

CommonLibrary is a set of small, optional Hen modules. It is not a standard
library: Hen has none yet (see [Current Limitations](limitations.md)). Each
module says what it needs, and a program imports only what it uses. All of
them use the C runtime.

| Module | Gives | Needs |
|--------|-------|-------|
| `heap` | `alloc<T>(count)`, `zeroed<T>(count)`, `resize<T>(block, count)`, `free(block)`: typed blocks of memory | C `malloc`, `calloc`, `realloc`, `free` |
| `mem` | `alloc(size)`, `alloc_zero(count, size)`, `release(block)`: untyped memory | C `malloc`, `calloc`, `free` |
| `io` | `print`, `eprint`, `read`, `print_sint`, `print_s064`, `print_u064`, `print_real`, `print_fixed` | C `stdio` |
| `process` | `run(command)` | C `system` |
| `test` | `check(ok, what)`, `failed()`, `summary()` | `io` |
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

## heap

Each block is a [resource](resources.md) that knows its length: a leak, a
double free or a use after free is a compile error, and every index is
checked. Running out of memory aborts, and so does a size that overflows.

```hen
# import module "heap" as heap;

%^[? sint] a = heap.alloc<sint>(4);       # -- 4 sints, not cleared
a = heap.resize<sint>(a, 8);              # -- 8 sints, the first 4 kept
heap.free(a);

@(.auto_rel) %^[? u008] z = heap.zeroed<u008>(16);    # -- freed at the end of the scope
```

`free` takes any block, so it needs no type.
