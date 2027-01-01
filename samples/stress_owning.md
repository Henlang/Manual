# Stress Test: Owning Resources

One resource in one variable: moves, releases, loops, errors, casts and
templates. Sharing is on the [next page](stress_lending.md). Rules:
[Resources and Ownership](../resources.md). Verdicts:
[Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F7 | a resource moved and refilled in a loop: fine if filled before its next use | **Holds** |
| F8 | choosing one of two resources: tracked while running, by itself | **Holds** |
| F9 | `>>`: Hen has no shift operators, so nothing to misread | **Holds** |
| F10 | `cast` on a resource moves it; never a plain number | **Holds** |
| F11 | a deferred release of a moved resource is a compile error | **Holds** |
| F12 | `.auto_rel` takes only a release that cannot fail | **Holds** |
| F13 | a template given a resource: a clear compile error inside it | **Holds** |

### F7: refilling in a loop

```hen
%sint current = sopen();
loop more() {
    sclose(current);
    current = sopen();     # -- fine: filled again before the next pass uses it
}
sclose(current);
```

The variable is tracked for use: moved and filled again before it is used
is fine ([Moves on only some paths](../resources.md#moves-on-only-some-paths)).

### F8: choosing one of two

```hen
%sint h = if fast then set a else set b;    # -- a and b tracked while running
if rsrc_active(a) then sclose(a);
if rsrc_active(b) then sclose(b);
```

Each keeps its state in its hidden cell until it is certain again
([Moves on only some paths](../resources.md#moves-on-only-some-paths)).

### F9: two closing brackets

`Raw<Box<sint>>` ends in `>>`, but Hen has no shift operator:
shifts are `asm.shl` and `asm.shr`. So `>>` is always two brackets.

Checked, fine: `%` is not an operator (remainder is in `math`), so `%sint`
cannot be misread; `rsrc_share_rw` and `rsrc_share_rw_releasable` are separate
words.

### F10: cast out of tracking

```hen
%sint h = sopen();
sint n = cast(h);     # -- compile error: a resource never casts to a plain number
```

The ways to a plain number are a share passed to a foreign procedure,
`rsrc_release` and `rsrc_leak`.

### F11: Odin's defer

```hen
%sint f = sopen();
defer sclose(f);
consume(f);        # -- compile error: the deferred sclose(f) would use a dead f
```

A `defer` is checked as if written at each exit
([defer](../procedure.md#defer)).

### F12: Zig's errdefer

```hen
proc open_pair as () Pair &Error {
    @(.auto_rel) %sint log = open("log") try(Error e) { return e; };
    @(.auto_rel) %sint db = open("db") try(Error e) { return e; };
    return {log, db};    # -- both move out: nothing released
}
```

Holds, since `sclose` cannot fail. A release that can fail cannot be
`.auto_rel`: it is called by hand, and its error handled there
([Every resource must be released](../resources.md#every-resource-must-be-released)).

### F13: a template given a resource

```hen
proc twice as <type T> (T x) Pair<T> { return {x, x}; }

main {
    twice<%sint>(h);    # -- compile error, inside the template: x moved twice
}
```

Holds as it is: the error inside the template is clear. A template can
also say up front what it accepts, `<@(.base) type T>`, and the error is
then at the call ([Limiting a placeholder](../template.md#limiting-a-placeholder)).

## Also checked

```hen
proc early as () {
    %sint x = sopen();
    if bad() then return;            # -- compile error: x not released on this path
    sclose(x);
}

main {
    %sint a = sopen();
    %sint b = a;                         # -- moved
    sclose(a);                           # -- compile error: a is dead (C++: use after std::move)
    a = sopen();                         # -- fine: a was dead
    a = sopen();                         # -- compile error: the first is lost
    both(a, a);                          # -- compile error: moved twice

    %sint t = a;                         # -- swap two variables: fine
    a = b;
    b = t;
}
```

**Holds.**
