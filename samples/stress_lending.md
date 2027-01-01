# Stress Test: Sharing

Shares of one resource, pointers worked out from a resource, and results
that depend on what was shared. Rules:
[Sharing](../resources.md#sharing). Verdicts: [Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F14 | a share given to a plain parameter: only foreign procedures get the plain number | **Holds** |
| F15 | an `rw` and an `ro` share of the same owner in one call: arguments first | **Holds** |
| F16 | a lock depends on its mutex: `!(.from=m)`, filled in from the body | **Holds** |
| F17 | changing the shape of what a `for` walks over is a compile error | **Holds** |
| F18 | `ptrof` and `ptr_offset` give a share of the same kind; write access goes as deep as `rw` shares are passed | **Holds** |
| F19 | `.share_rw` and `.share_ro` do not make two signatures different | **Holds** |

### F14: a plain parameter

```hen
proc keep as (sint n) { saved = n; }    # -- a plain parameter

main {
    keep(rsrc_share_ro(h));                 # -- compile error: keep is a Hen procedure
}
```

The plain number is for foreign procedures only; anywhere else it
[loses information](../memory_safety.md#losses-that-are-never-allowed).

### F15: Rust's two-phase borrow

```hen
push(rsrc_share_rw(v), len(rsrc_share_ro(v)));
```

Arguments are worked out before the call, so the `ro` share has ended
when `push` begins. Two shares of the same memory alive in one call, one
of them `rw`, need `!(.mem_alias)` on the procedure
([Shares are aliases](../resources.md#shares-are-aliases)).

### F16: C++'s lock guard

```hen
proc lock as (@(.share_rw) %Mutex m) @(.rel_proc=unlock) %Lock !(.from=m) { ... }

main {
    @(.auto_rel) %Lock g = lock(rsrc_share_rw(m));
    destroy(m);        # -- m released: g ends
                       # -- compile error at the end of the scope: .auto_rel would unlock g
}
```

A result made from a share depends on its owner. The compiler fills in
`!(.from=m)` from the body; a foreign `lock` writes it
([What a result depends on](../resources.md#what-a-result-depends-on)).

### F17: C++'s iterator invalidation

```hen
for list^ -> sint x {
    if x == 0 then grow(rsrc_share_rw(list), 2 * n);    # -- compile error: list changes shape under the loop
}
```

Changing an element's value in the body is fine; growing, replacing or
removing is not
([Changing what a loop walks over](../resources.md#changing-what-a-loop-walks-over)).

### F18: pointers from a share

```hen
%sint x = sopen();
^%sint p = ptrof(x);                     # -- an rw share of x
^^%sint pp = ptrof(rsrc_share_ro(p));    # -- an ro share
pp^ = ptrof(y);                          # -- compile error: an ro share cannot write

%^[? sint] s = rsrc_share_rw(list);
^sint t = ptr_offset(s, 3);              # -- an rw share: s is rw
t^ = 1;                                  # -- fine
```

A share is as writable as what it was made from, at any depth. This is
what lets a procedure walk deep into a structure and change it
([Sharing from a share](../resources.md#sharing-from-a-share)).

### F19: a procedure automation split by share kind

```hen
proc look as (@(.share_ro) %sint h) {}
proc fill as (@(.share_rw) %sint h) {}
# macro procedure use { look, fill };    # -- compile error: the same signature
```

[Matching a call](../automation.md#matching-a-call).

## Also checked

```hen
proc peek as (@(.share_ro) %sint h) %sint {
    return h;                                 # -- compile error: returns a share as an owner
}

proc look as (@(.share_ro) %sint h) @(.share_ro) %sint {
    return h;                                 # -- fine: !(.from=h), filled in
}

main {
    copy(rsrc_share_rw(a), rsrc_share_ro(a));     # -- compile error: overlap, and copy has no .mem_alias (C: memcpy)

    %sint v = rsrc_share_ro(b);
    sclose(b);
    read(v);                                      # -- compile error: b was released

    %^[? sint] list = make_list(n);
    ^sint third = ptr_offset(list, 3);            # -- an rw share of list
    grow(rsrc_share_rw(list), 2 * n);             # -- fine: third follows the new block
    third^ = 1;

    u064 n2 = countof(list^);
    grow(rsrc_share_rw(list), 2 * n);
    use(n2);                                      # -- compile error: n2 may be stale; @(.snap) if meant

    %sint x = sopen();
    ^%sint p = ptrof(x);                          # -- an rw share of x
    sclose(x);                                    # -- released: p ends
    p^;                                           # -- compile error: p is used after the release
}
```

**Holds.**
