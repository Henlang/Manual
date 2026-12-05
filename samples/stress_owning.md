# Stress Test: Owning Resources

One resource in one variable: moves, releases, loops, errors, casts and
templates. Lending is on the [next page](stress_lending.md). Rules:
[Resources and Ownership](../resources.md). Verdicts:
[Stress Test](stress.md).

## Open

| # | Finding | Verdict |
|---|---------|---------|
| F7 | the loop rule rejects a resource moved and refilled in the same pass | **Gap** |
| F8 | choosing between two resources with an `if` that gives a value | **Fluency** |
| F9 | `>>` closing two template brackets | **Grammar** |

### F7: refilling in a loop

```hen
%sint current = sopen();
loop more() {
    sclose(current);       # -- compile error: moved out of a loop...
    current = sopen();     # -- ...though filled again every pass
}
sclose(current);
```

Today: `Resource: current;` at the top of the body, checked while running.
Proposed: a resource declared outside a loop must be in the same state at
the end of each pass as at the start. Proven while compiling, at no cost.

### F8: choosing one of two

```hen
%sint h = if fast then a else b;    # -- compile error: a and b each moved on one path

%sint h;                            # -- what works
if fast { h = a; sclose(b); }
else    { h = b; sclose(a); }
```

Holds, but long. Fine as is, or worth a shorter form?

### F9: two closing brackets

`Resource<Pointer<sint>>` ends in `>>`, the shift operator. Proposed, as
C++ since 2011: inside template brackets, `>>` is two closing brackets.

Checked, fine: `%` is not an operator (remainder is in `math`), so `%sint`
cannot be misread; `rsrc_share` and `rsrc_share_releasable` are separate
words.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F10 | `cast` on a resource moves it; never a plain number | **Holds** |
| F11 | a deferred release of a moved resource is a compile error | **Holds** |
| F12 | `.auto_rel` takes only a release that cannot fail | **Holds** |
| F13 | `as not Resource` keeps resources out of a template | **Holds** |

### F10: cast out of tracking

```hen
%sint h = sopen();
sint n = cast(h);     # -- compile error: a resource never casts to a plain number
```

The ways to a plain number are `rsrc_borrow`, `rsrc_share`,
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
    @(.auto_rel) %sint data = open("data") try(Error e) { return e; };
    return {log, data};    # -- both move out: nothing released
}
```

Holds, since `sclose` cannot fail. A release that can fail cannot be
`.auto_rel`: it is called by hand, and its error handled there
([Every resource must be released](../resources.md#every-resource-must-be-released)).

### F13: a template given a resource

```hen
proc twice as <type T> (T x) Pair<T> { return {x, x}; }
twice<%sint>(h);    # -- compile error, inside the template

proc twice2 as <type T as not Resource> (T x) Pair<T> { return {x, x}; }
twice2(h);          # -- compile error, at the call
```

[Keeping resources out](../template.md#keeping-resources-out).

## Also checked

```hen
%sint a = sopen();
%sint b = a;                         # -- moved
sclose(a);                           # -- compile error: a is dead (C++: use after std::move)
a = sopen();                         # -- fine: a was dead
a = sopen();                         # -- compile error: the first is lost
both(a, a);                          # -- compile error: moved twice

proc early as () {
    %sint x = sopen();
    if bad() then return;            # -- compile error: x not released on this path
    sclose(x);
}

%sint t = a;                         # -- swap two variables: fine
a = b;
b = t;
```

**Holds.**
