# Allocators

Allocators belong to the separate standard library project, apart from the
compiler and this manual. This manual does not define them.

## Raw memory

Hen programs get raw memory from the `memory` module:

```hen
# import module "memory" as mem;

%^void p = mem.alloc(64);    # -- raw memory: a resource
mem.free(p);
```

Raw memory is still a tracked resource. The compiler still checks that it
is freed. If `mem.alloc` cannot give the memory, the program aborts.

## When memory runs out

`mem.alloc` aborts. A standard library allocator decides for itself: its
procedure can abort, or return an [error](error_handling.md) for the caller
to handle.

:::{seealso}
- [Object Automations](object.md)
- [Resources](resources.md)
- [Pointers](pointer.md)
:::
