# Stress Test: Lending

Borrows and shares of one resource, pointers worked out from a resource,
and results that depend on what was lent. Rules:
[Borrowing and sharing](../resources.md#borrowing-and-sharing). Verdicts:
[Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F14 | a borrow or share given to a plain parameter: only foreign procedures get the plain number | **Holds** |
| F15 | a borrow and a share of the same owner in one call: arguments first | **Holds** |
| F16 | a lock depends on its mutex: read from the body, or `.from` | **Holds** |
| F17 | a `for` over a resource freezes the owner for the loop | **Holds** |
| F18 | `ptrof` on a borrow or a share is a compile error | **Holds** |
| F19 | `.borrow` and `.share` do not make two signatures different | **Holds** |

### F14: a plain parameter

```hen
proc keep as (sint n) { saved = n; }    # -- a plain parameter
keep(rsrc_borrow(h));                   # -- compile error: keep is a Hen procedure
```

The auto-cast to a plain number is for foreign procedures only; anywhere
else it [loses information](../memory_safety.md#losses-that-are-never-allowed).

### F15: Rust's two-phase borrow

```hen
push(rsrc_share(v), len(rsrc_borrow(v)));
```

Arguments are worked out before the call, so the borrow has ended when the
share begins.

### F16: C++'s lock guard

```hen
proc lock as (@(.share) %Mutex m) @(.rel_proc=unlock) %Lock { ... }

@(.auto_rel) %Lock g = lock(rsrc_share(m));
destroy(m);        # -- compile error: g depends on m
```

A result made from something lent depends on its owner, found by reading
the body of `lock`. A foreign `lock` says it with `@(.from=m)`
([What a result depends on](../resources.md#what-a-result-depends-on)).

### F17: C++'s iterator invalidation

```hen
for list^ -> sint x {
    if x == 0 then grow(rsrc_share(list), 2 * n);    # -- compile error: list is frozen
}
```

### F18: a pointer to a share

```hen
%sint x = sopen();
^%sint p = ptrof(x);       # -- a share of x
^^%sint pp = ptrof(p);     # -- compile error: p is a share
```

Pass the share itself.

### F19: a procedure automation split by borrow and share

```hen
proc look as (@(.borrow) %sint h) {}
proc take as (%sint h) {}
# macro procedure use { look, take };    # -- compile error: the same signature
```

[Matching a call](../automation.md#matching-a-call).

## Also checked

```hen
copy(rsrc_share(a), rsrc_borrow(a));      # -- compile error: shared and borrowed at once (C: memcpy overlap)

%sint v = rsrc_borrow(b);
sclose(b);
read(v);                                  # -- compile error: b was released

proc peek as (@(.borrow) %sint h) %sint {
    return h;                             # -- compile error: a borrow cannot be returned
}

%^[? sint] list = make_list(n);
^sint third = ptr_offset(list, 3);        # -- a share: list frozen
grow(rsrc_share(list), 2 * n);            # -- compile error: third still in use
third^ = 1;

%sint x = sopen();
^%sint p = ptrof(x);                      # -- a share of x
sclose(x);                                # -- compile error: frozen while p is used
p^;
```

**Holds.**
