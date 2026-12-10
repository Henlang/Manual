# Stress Test: Edge Cases

Where the newer rules meet each other: null marks, uncertain states,
coroutines, the destructure swap, contexts and parameter context
variables. Verdicts: [Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F33 | assigning a marked pointer again drops the mark | **Holds** |
| F34 | a copy of a marked pointer carries the mark | **Holds** |
| F35 | a member can be marked, until it is written | **Holds** |
| F36 | a share across a `yield`: parameters come in fresh each call; a kept local follows the scope rule | **Holds** |
| F37 | sharing an uncertain resource: checked through its cell, or settled by hand | **Holds** |
| F38 | uncertainty is settled before returning an error | **Holds** |
| F39 | a place named twice in a swap: compile error, or abort | **Holds** |
| F40 | a swap that is not a reordering: a warning for values; for resources, compile error or abort | **Holds** |
| F41 | a parameter context variable that is never used is a compile error | **Holds** |
| F42 | a parameter context variable in a call with one parameter is a compile error | **Holds** |
| F43 | parameter context variables in any order; a cycle is a compile error | **Holds** |
| F44 | `!(.from)` through two calls | **Holds** |
| F45 | `.mem_alias` with a share from `ptr_offset` | **Holds** |
| F46 | a result from one of two parameters: `!(.from={a, b})` | **Holds** |
| F47 | an uncertain struct member is kept in its cell; in a `Raw` layout, a compile error | **Holds** |
| F48 | a coroutine's state is a container | **Holds** |
| F49 | a mark that contradicts what the compiler knows is a compile error | **Holds** |
| F50 | `.wrpi` on a length of zero: compile error, or abort | **Holds** |
| F51 | a parameter context variable holding a resource that no argument takes | **Holds** |
| F52 | a parameter context variable named like a visible variable | **Holds** |
| F53 | one parameter context variable moved into two arguments | **Holds** |
| F54 | `defer` on a resource that becomes uncertain | **Holds** |
| F55 | a returned share used alongside the share it came from: aliases | **Holds** |
| F56 | `.from` on procedures that call each other | **Holds** |
| F57 | a destructure swap of pointers that differ in `.ro` | **Holds** |
| F88 | a container passed as a share: the caller sees the change, in any of the three spellings | **Holds** |
| F89 | a `%sint` replaced through an `rw` share: replaced in the caller | **Holds** |

### F33: a mark, then a new value

```hen
^void m = c_alloc(64);
if m == 0 { ptr_isnull(m); return; }
ptr_notnull(m);
m = c_alloc(128);         # -- is m still marked not null?
m^;
```

An assignment drops the mark. The new value is known, as from `ptrof`,
or unknown again, and needs a mark of its own
([Null](../pointer.md#null)).

### F34: a copy of a marked pointer

```hen
ptr_notnull(m);
^void q = m;              # -- does q carry the mark?
q^;
```

Yes. A copy is the same value, so it has the same mark, until either is
assigned again.

### F35: a mark on a member

```hen
^Node n = c_first();
ptr_notnull(n);
if n^.next == 0 { ptr_isnull(n^.next); return; }
ptr_notnull(n^.next);     # -- can a member be marked?
n^.next^.value;
```

Yes. The mark lasts until the member, or anything holding it, is
written.

### F36: a share across a yield

```hen
proc walk as coroutine (@(.share_rw) %^[? sint] list) sint {
    loop ready {
        yield list^[0];   # -- the next call passes list in again
    }
}
```

**Holds.** A parameter is passed in fresh on every call, so after the
`yield`, `list` is the share from the new call: nothing is kept. A share
kept in a local across a `yield` follows the scope rule: the coroutine's
state lives where its name is declared. Declared in the owner's scope or
below, the owner stays shared until that state ends. Declared at module level, the state is global, and
holding a share there is a compile error
([What a result depends on](../resources.md#what-a-result-depends-on)).

### F37: sharing an uncertain resource

```hen
%sint x = sopen();
if ready then sclose(x);       # -- uncertain: the cell keeps the state
show(rsrc_share_ro(x));        # -- x may be released
```

The share is checked through `x`'s cell while running, and aborts if `x`
was released. To avoid the check, settle it by hand first, with
`rsrc_active`
([Moves on only some paths](../resources.md#moves-on-only-some-paths)).

### F38: an error while uncertain

```hen
proc work as () &Error {
    %sint x = sopen();
    if ready then sclose(x);                  # -- uncertain
    step() try(Error e) { return e; };        # -- compile error: x is uncertain here
    if rsrc_active(x) then sclose(x);
}
```

Every way out needs a certain state: the cell can keep it while the
procedure runs, but not past its end. Settle it before returning the
error:

```hen
    step() try(Error e) {
        if rsrc_active(x) then sclose(x);
        return e;
    };
```

### F39: the same place twice

```hen
{a, a} = {b, c};                                # -- a written twice
{ports[i], ports[i]} = {ports[j], ports[k]};    # -- the same, with indexes
```

A compile error when the compiler can see it; with indexes known only
while running, an abort when they match
([Destructure swap](../destructuring.md#destructure-swap)).

### F40: a swap that is not a reordering

```hen
{ports[i], ports[j]} = {ports[k], ports[l]};    # -- not the same places
```

For plain values, a warning. For resources, `ports[i]` and `ports[j]` are
full, and would be overwritten: a compile error, or an abort when the
indexes are known only while running.

### F46: one of two parameters

```hen
proc pick as (^sint a, ^sint b, bool c) ^sint {
    if c then return a;
    return b;
}
```

The result comes from a parameter, but which one depends on `c`. The
compiler fills in `!(.from={a, b})`, tying the result to both: neither
can be released while it is used. Rust asks for the same, written out:
one lifetime on both parameters.

### F47: an uncertain member

```hen
Session s = {{sopen(), 0}, 7};
if ready then sclose(s.conn.fd);    # -- s.conn.fd uncertain
```

As in [F30](stress_data_structures.md#f30-a-vector): the member keeps its
state in its cell. A struct whose layout is fixed is written with `Raw`,
which has no cell, so there it is a compile error
([Raw: the C layout](../high_level_types.md#raw-the-c-layout)).

### F48: a coroutine state ends holding a resource

```hen
proc demo as () {
    proc lines as coroutine () sint {
        %sint f = sopen();
        loop ready { yield read(rsrc_share_ro(f)); }
        sclose(f);
        return 0;
    }

    lines();
    lines();
}    # -- lines' state ends here, still holding f
```

The coroutine never reached `sclose(f)`. Its state is a container, and
follows the container rules where it ends: each resource it may still
hold is `.auto_rel`, or it is a compile error, unless the compiler can
see that the coroutine has finished
([Coroutines](../resources.md#coroutines)).

### F49: a mark against the facts

```hen
^sint p;                  # -- null: the compiler knows
ptr_notnull(p);           # -- your word says otherwise

^sint q = ptrof(x);       # -- not null: the compiler knows
ptr_isnull(q);
```

A mark is for what the compiler cannot know. One that contradicts what
it does know is a compile error.

### F50: wrapping a length of zero

```hen
[0 sint] none;
sint a = @(.wrpi) none[3];           # -- wraps round 0: no element

^[? sint] list = get_items();
sint b = @(.wrpi) list^[i];          # -- the length is 0 while running?
```

A compile error when the length is known to be zero; an abort when it is
zero while running.

### F41 to F43: parameter context variables

```hen
move_bytes(!: s = rsrc_share_rw(buf), rsrc_share_ro(s), n);    # -- fine
move_bytes(!: s = rsrc_share_rw(buf), rsrc_share_ro(buf), n);  # -- compile error: s is never used (F41)
close_one(!: s = rsrc_share_rw(buf));                        # -- compile error: one parameter (F42)
move_bytes(rsrc_share_ro(s), !: s = rsrc_share_rw(buf), n);    # -- fine: s is worked out first (F43)
pair(!: a = make(b), !: b = make(a));                     # -- compile error: a cycle (F43)
```

[Naming a value inside a call](../procedure.md#naming-a-value-inside-a-call).

### F44: `.from` through two calls

```hen
proc first as (^[? sint] items) ^sint !(.from=items) { ... }

proc bad as () ^sint {
    [4 sint] a;
    return first(first(ptrof(a)));    # -- compile error: both results come from a
}
```

The dependency passes through each call.

### F45: `.mem_alias` with an offset

```hen
move_bytes(!: s = rsrc_share_rw(buf), ptr_offset(s, 4), n);    # -- fine: move_bytes allows the overlap
```

### F51 to F53: resources in parameter context variables

```hen
show(!: h = sopen(), rsrc_share_ro(h));     # -- compile error: h is still held when the call ends (F51)

%sint h;
send(!: h = sopen(), rsrc_share_ro(h));     # -- compile error: h is already visible (F52)

both(!: h = sopen(), h, h);               # -- compile error: h moved twice (F53)
```

A parameter context variable is a variable: it follows the rules of
resources and [scope](../control_flow.md#scope). Its scope is the call.

### F54: `defer` and an uncertain resource

```hen
%sint x = sopen();
defer sclose(x);                          # -- compile error: x may be released at the exit
if ready then sclose(x);

defer if rsrc_active(x) then sclose(x);   # -- fine
```

A `defer` is checked as if written at each exit, where `x` is uncertain.

### F55: a returned share

```hen
proc first_mut as (@(.share_rw) %^[? sint] list) @(.share_rw) %^sint { return ptr_offset(list, 0); }
# -- fine: ptr_offset of an rw share is an rw share

proc whole as (@(.share_rw) %^[? sint] list) @(.share_rw) %^[? sint] { return list; }

%^[? sint] s = rsrc_share_rw(l);
%^[? sint] t = whole(s);
s^[0] = 1;                                # -- fine: s and t are aliases
t^[0] = 2;
sint v = s^[0];                           # -- 2: what t wrote
```

In one thread, `s` and `t` are two names for the same memory. What the
compiler checks is a copy that one of them may have made stale
([Shares are aliases](../resources.md#shares-are-aliases)).

### F56: procedures that call each other

```hen
proc even as (^[? sint] a, u064 n) ^sint { if n == 0 then return a; return odd(a, n - 1); }
proc odd as (^[? sint] a, u064 n) ^sint { return even(a, n - 1); }
```

If the compiler can work the dependency out through both, it fills in
`!(.from=a)`. If it cannot, it is a compile error until written.

### F57: a swap and read-only

```hen
@(.ro) ^sint p = ptrof(x);
^sint q = ptrof(y);
{p, q} = {q, p};                          # -- compile error: q would get p, which is read-only
```

Each place must have the type of the value it gets, and nothing removes
`.ro`.

### F88: a container passed as a share

```hen
type Conn as struct { %sint fd; u032 sent; };

proc send_a as (@(.share_rw) Conn c)    { c.sent += 1; }
proc send_b as (@(.share_rw) ^Conn c^)  { c.sent += 1; }    # -- the same as send_a, written out
proc send_c as (@(.share_rw) ^Conn c)   { c^.sent += 1; }

Conn x = {sopen(), 0};
send_a(rsrc_share_rw(x));
send_b(ptrof(x));
send_c(ptrof(x));
u032 n = x.sent;                          # -- 3: every call changed x itself
proc keep as (Conn c) {}
keep(x);                                  # -- x moved: a resource is never copied
```

A share is passed as a pointer to a wrapper that leads to the owner, so
nothing is copied, and every write lands in `x`
([How a share is passed](../resources.md#how-a-share-is-passed)).

### F89: replacing a base resource through a share

```hen
proc reopen as (@(.share_rw) %sint port) {
    sclose(port);
    port = sopen();                       # -- the caller's variable gets the new one
}

%sint p = sopen();
reopen(rsrc_share_rw(p));
sclose(p);                                # -- fine: closes the new one
```

A `%sint` follows the same rule as a container. Passed by value, the new
handle would be lost and `p` would still hold the closed one. An `ro`
share of a `%sint` may be passed by value, since nothing can change
through it.
