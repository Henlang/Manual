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
| F16 | a lock depends on its mutex: `!(.from=m)`, filled in from the body | **Holds** |
| F17 | a `for` over a resource freezes the owner for the loop | **Holds** |
| F18 | `ptrof` and `ptr_offset` on a share give a borrow; write access goes one level down | **Holds** |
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
share begins. A share and a borrow alive in the same call need
`!(.mem_alias)` on the procedure
([Lending from a share](../resources.md#lending-from-a-share)).

### F16: C++'s lock guard

```hen
proc lock as (@(.share) %Mutex m) @(.rel_proc=unlock) %Lock !(.from=m) { ... }

@(.auto_rel) %Lock g = lock(rsrc_share(m));
destroy(m);        # -- m released: g ends
                   # -- compile error at the end of the scope: .auto_rel would unlock g
```

A result made from something lent depends on its owner. The compiler
fills in `!(.from=m)` from the body; a foreign `lock` writes it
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
^^%sint pp = ptrof(p);     # -- a borrow
pp^ = ptrof(y);            # -- compile error: pp is a borrow, it cannot write

%^[? sint] s = rsrc_share(list);
^sint t = ptr_offset(s, 3);    # -- a borrow: s is a share
t^ = 1;                        # -- compile error: a borrow cannot write
s^[3] = 1;                     # -- fine: through the share itself
```

A pointer from `ptrof` on a resource always points at the same owner
([A pointer to a resource](../resources.md#a-pointer-to-a-resource-ptrof)).

### F19: a procedure automation split by borrow and share

```hen
proc look as (@(.borrow) %sint h) {}
proc fill as (@(.share) %sint h) {}
# macro procedure use { look, fill };    # -- compile error: the same signature
```

[Matching a call](../automation.md#matching-a-call).

## Also checked

```hen
copy(rsrc_share(a), rsrc_borrow(a));      # -- compile error: a is borrowed while shared (C: memcpy overlap)
                                          # -- even with .mem_alias: borrow from the share instead

%sint v = rsrc_borrow(b);
sclose(b);
read(v);                                  # -- compile error: b was released

proc peek as (@(.borrow) %sint h) %sint {
    return h;                             # -- compile error: returns a borrow as an owner
}

proc look as (@(.borrow) %sint h) @(.borrow) %sint {
    return h;                             # -- fine: !(.from=h), filled in
}

%^[? sint] list = make_list(n);
^sint third = ptr_offset(list, 3);        # -- a share: list frozen
grow(rsrc_share(list), 2 * n);            # -- compile error: third still in use
third^ = 1;

%sint x = sopen();
^%sint p = ptrof(x);                      # -- a share of x
sclose(x);                                # -- released: p ends
p^;                                       # -- compile error: p is used after the release
```

**Holds.**
