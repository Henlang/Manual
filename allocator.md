# Allocators

Hen has no built-in allocator. A program gets memory from an allocator it
imports, and the memory comes back as a [resource](resources.md): the
compiler checks that it is freed, once, and not used after.

[CommonLibrary](common_library.md) has two, both over the C runtime. `heap`
is an [object](object.md): the memory stays inside it and is freed when the
object is taken down.

```hen
# import module "heap" as heap;
# import module "mem" as mem;

main {
    heap.Heap list = heap.Heap<sint>(10);     # -- ten sints; every index checked
    list.put(0, 5);                           # -- freed at the end of the scope

    %^void p = mem.alloc(64);                  # -- 64 bytes, untyped
    mem.release(p);
}
```

To write your own, return a resource with `.rel_proc` naming the procedure
that frees it, so that [`.auto_rel`](resources.md) works on it:

```hen
proc alloc as (u064 size) @(.rel_proc=release) %^void !(.from=_) { ... }
proc release as (%^void block) { ... }
```

## When memory runs out

The CommonLibrary allocators [abort](error_handling.md#aborts). Your own
decides for itself: it can abort, or return an
[error](error_handling.md#returning-an-error) for the caller to handle.

:::{seealso}
- [CommonLibrary](common_library.md)
- [Resources](resources.md)
- [Pointers](pointer.md#arrays-of-unknown-length)
:::
