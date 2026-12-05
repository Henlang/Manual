# Stress Test: Pointers

Plain pointers into stack, binary and heap memory, and pointers from C. No
resources, no containers. Rules: [Pointers](../pointer.md),
[Memory Safety](../memory_safety.md). Verdicts: [Stress Test](stress.md).

## Open

| # | Finding | Verdict |
|---|---------|---------|
| F1 | `ptr_offset` past the end, or to a misaligned address | **Gap** |
| F2 | no null: no way to test a pointer that comes from C | **Gap** |

### F1: ptr_offset past the end

```hen
[5 sint] a;
^sint q = ptr_offset(a, 7);           # -- past the end: an error now, or only when used?
^[sint] r = ptr_offset<d008>(a, 3);   # -- three bytes in: misaligned
r^[0];
```

Proposed: on a known length, `ptr_offset` past the end is a compile error,
and the result keeps the remaining length, `^[2 sint]` for an offset of 3.
A misaligned offset is a compile error, unless the result is a `^[d008]`.

### F2: null from C

```c
p = realloc(p, n);    /* on failure: null, and the old block leaks */
```

```hen
%^void p = mem.alloc(64);
^void q = c_realloc(rsrc_share_releasable(p), 128);

if q == 0 {               # -- no null to compare with
    rsrc_acquire(p);      # -- failed: the old block is still ours
    mem.free(p);
} else {
    rsrc_release(p);
    p = rsrc_acquire(q);
    mem.free(p);
}
```

Inside Hen, F3 settles null. A pointer from C may still be zero: how is
it tested? `p = c_realloc(...)` straight away is already a compile error.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F3 | a pointer the compiler cannot prove was set cannot be used | **Holds** |
| F4 | a returned pointer lives no longer than what it came from | **Holds** |
| F5 | a pointer to an integer needs `.reduce`; never for read-only memory | **Holds** |
| F6 | `yield` of a pointer to a coroutine's local is a compile error | **Holds** |

### F3: zero is null

```hen
^sint p;                  # -- zero: an address of 0
p^ = 5;                   # -- compile error: p was never set
```

A pointer that may be empty is a `Resource` or a `Pointer`
([A pointer must be set](../pointer.md#a-pointer-must-be-set)).

### F4: a returned pointer

```hen
proc first as (^[? sint] items) ^sint {
    return ptr_offset(items, 0);           # -- points into the caller's array
}

proc oops as () ^sint {
    [4 sint] a;
    return first(ptrof(a));                # -- compile error: a is gone
}
```

The compiler reads `first`. A foreign procedure says it with
`@(.from=items)`
([Pointers to local variables](../pointer.md#pointers-to-local-variables)).

### F5: pointer to integer and back

```hen
^[data] py = @(.direct) ptrof("Hello");
u064 n = @(.reduce) cast(py);             # -- compile error: read-only, never

^sint pi = ptrof(x);
u064 m = cast(pi);                        # -- compile error: needs .reduce
u064 k = @(.reduce) cast(pi);             # -- fine
```

[Pointers and integers](../pointer.md#pointers-and-integers).

### F6: yield a local

```hen
proc items as coroutine () ^sint {
    sint x = 1;
    yield ptrof(x);    # -- compile error: as return
}
```

## Also checked

```hen
^sint saved;                              # -- module variable

proc bad as () ^sint {
    sint x;
    saved = ptrof(x);                     # -- compile error: saved outlives x
    return ptrof(x);                      # -- compile error: x is gone after the return
}

^[data] py = @(.direct) ptrof("Hello");
py^[0] = 0c"h";                           # -- compile error: binary, read-only
write_all(@(.reduce) cast(py));           # -- compile error: read-only to writable, never

[5 sint] a;
a[7] = 1;                                 # -- compile error: past the end

^real pr = ptrof(r);
^sint pi = pr;                            # -- compile error: the wrong type
```

**Holds.** Module storage (binary, read-write) lives as long as the
program, so a pointer to it can go anywhere.
