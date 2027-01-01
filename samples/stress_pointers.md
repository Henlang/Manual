# Stress Test: Pointers

Plain pointers into stack, binary and heap memory, and pointers from C. No
resources, no containers. Rules: [Pointers](../pointer.md),
[Memory Safety](../memory_safety.md). Verdicts: [Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F1 | `ptr_offset` past the end or misaligned: a compile error or an abort; `.wrpi` wraps | **Holds** |
| F2 | `0` is null: a pointer from C is compared with `0` | **Holds** |
| F3 | dereferencing a pointer that is or may be null is a compile error, unless `!(.nullcheck)` or a mark | **Holds** |
| F4 | a returned pointer lives no longer than what it came from | **Holds** |
| F5 | a pointer to an integer needs `.reduce`; nothing removes read-only | **Holds** |
| F6 | `yield` of a pointer to a coroutine's local is a compile error | **Holds** |

### F1: ptr_offset past the end

```hen
[5 sint] a;
^sint q = ptr_offset(ptrof(a), 7);                 # -- compile error: past the end
^sint w = @(.wrpi) ptr_offset(ptrof(a), -1);       # -- the last element, as in Python
^[sint] r = ptr_offset<d008>(ptrof(a), 3);         # -- compile error: misaligned
^[d008] b = ptr_offset<d008>(ptrof(a), 3);         # -- fine: bytes
```

An offset known only while running aborts instead
([Past the end, and misaligned](../pointer.md#past-the-end-and-misaligned)).

### F2: null from C

```hen
%^void p = mem.alloc(64);
^void q = c_realloc(rsrc_share_rw_releasable(p), 128);

if q == 0 {               # -- 0 is null
    rsrc_acquire(p);      # -- failed: the old block is still ours
    mem.release(p);
} else {
    rsrc_release(p);
    p = rsrc_acquire(q);
    mem.release(p);
}
```

`p = c_realloc(...)` straight away is a compile error.

### F3: following null

```hen
proc c_alloc as (u064 n) ^void !(.nullcheck);    # -- checked as it comes back

main {
    ^sint p;
    p^ = 5;                         # -- compile error: p is null

    @(.ro) ^[data] home = getenv(@(.direct) ptrof("HOME" 0));
    home^[0];                       # -- compile error: unknown

    if home == 0 { ptr_isnull(home); return; }
    ptr_notnull(home);              # -- your word
    home^[0];                       # -- fine
}
```

[Null](../pointer.md#null).

### F4: a returned pointer

```hen
proc first as (^[? sint] items) ^sint !(.from=items) {
    return ptr_offset(items, 0);           # -- points into the caller's array
}

proc oops as () ^sint {
    [4 sint] a;
    return first(ptrof(a));                # -- compile error: a is gone
}
```

The compiler fills in `!(.from=items)` from the body
([Pointers to local variables](../pointer.md#pointers-to-local-variables)).

### F5: pointer to integer and back

```hen
^[data] py = @(.direct) ptrof("Hello");
u064 n = @(.reduce) cast(py);             # -- compile error: read-only, never

^sint pi = ptrof(x);
u064 m = cast(pi);                        # -- compile error: needs .reduce
u064 k = @(.reduce) cast(pi);             # -- fine
```

[Pointers and integers](../pointer.md#pointers-and-integers). Nothing
removes read-only, not even `.reduce`:

```hen
^void q = @(.direct) ptrof("Hello");           # -- read-only, filled in by the compiler
^sint w = @(.reduce) cast(q);
w^ = 1;                                        # -- compile error: still read-only
```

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

main {
    ^[data] py = @(.direct) ptrof("Hello");
    py^[0] = 0c"h";                           # -- compile error: binary, read-only
    write_all(@(.reduce) cast(py));           # -- compile error: read-only to writable, never

    [5 sint] a;
    a[7] = 1;                                 # -- compile error: past the end

    ^real pr = ptrof(r);
    ^sint pi = pr;                            # -- compile error: the wrong type
}
```

**Holds.** Module storage (binary, read-write) lives as long as the
program, so a pointer to it can go anywhere.
