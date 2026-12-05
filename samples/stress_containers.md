# Stress Test: Containers

Structs, structs in structs, and arrays: holding plain pointers first,
then resources. Heap lists and trees are in
[Data Structures](stress_data_structures.md). Rules:
[Arrays and structs](../resources.md#arrays-and-structs),
[Pointers](../pointer.md). Verdicts: [Stress Test](stress.md).

```hen
type View as struct { ^[? sint] items; u064 n; };
type Conn as struct { %sint fd; u032 sent; };
type Session as struct { Conn conn; u064 id; };
```

## Open

| # | Finding | Verdict |
|---|---------|---------|
| F20 | a pointer to a member of a `.pack` struct may be misaligned | **Gap** |
| F21 | `.auto_rel` on a struct needs `.rel_proc` on every variable | **Gap** |
| F22 | lending one member: is only that member frozen, or the whole container? | **Gap** |
| F23 | whether the `for` rule covers a member of each element | **Gap** |
| F24 | a pointer to a plain member of a resource container, after the container moves | **Gap** |

Also open: automatic dereference on a member, `^sint count^;`
([Design Notes](../design_notes.md#types), item 31).

### F20: packed members

```hen
@(.pack) struct { u008 tag; s064 value; } m;
^s064 v = ptrof(m.value);    # -- one byte in: misaligned
v^ = 1;                      # -- slow, or a fault on some CPUs
```

A compile error, as for a bit field? Or the pointer keeps the struct's
alignment, `@(.align=1) ^s064`, and the compiler reads it safely?

### F21: auto_rel on a struct

```hen
@(.auto_rel) Conn c = {sopen(), 0};    # -- compile error: no .rel_proc

proc conn_close as (Conn c) { sclose(c.fd); }
@(.auto_rel, .rel_proc=conn_close) Conn c = {sopen(), 0};    # -- works
```

It works, but the `.rel_proc` goes on every variable. With no objects,
this is how a struct cleans up, so it should be short:
`type Conn as @(.rel_proc=conn_close) struct { ... };`, and then
`@(.auto_rel) Conn c = ...;`?

### F22: lending one member

```hen
type Pair as struct { %sint log; %sint data; };

copy(rsrc_share(p.log), rsrc_borrow(p.data));    # -- two members, no overlap
```

Rust allows this inside one procedure. Proposed: lending a member freezes
that member only, while compiling.

### F23: a member of each element

```hen
[4 Conn] conns;
for 0..<4 -> sint i { conns[i] = {sopen(), 0}; }    # -- covered
for 0..<4 -> sint i { sclose(conns[i].fd); }        # -- covered too?
```

Proposed: yes, it counts.

### F24: a pointer into a moved container

```hen
Conn a = {sopen(), 0};
^u032 s = ptrof(a.sent);    # -- sent is plain, but a is a resource
Conn b = a;                 # -- a moves to b's slot
s^ = 5;                     # -- writes a's old slot, not b
```

Not unsafe, since `a`'s slot lives to the end of the scope, but wrong.
Proposed: a pointer to any part of a resource is a share of the whole, so
the move is a compile error while `s` is used.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F25 | a struct cannot hold a pointer into itself | **Holds** |
| F26 | a member moved out leaves the container partly moved | **Holds** |
| F27 | `rsrc_swap` swaps two elements by runtime index | **Holds** |
| F28 | freeing a container whose member still holds a resource is a compile error | **Holds** |
| F29 | the union ban follows implicit resources through every level | **Holds** |

### F25: pointing into itself

```hen
type Parser as struct {
    [64 data] text;
    ^data cursor;               # -- points into text
};

Parser a;
a.cursor = ptrof(a.text[0]);    # -- compile error: points into a
```

A copy would point at the original. Keep an index instead
([Pointers to local variables](../pointer.md#pointers-to-local-variables)).

### F26: moving a member out

```hen
Conn b = {sopen(), 0};
%sint fd = b.fd;    # -- b is now partly moved
send(b);            # -- compile error: b.fd is empty
u032 n = b.sent;    # -- fine: a plain member
b.fd = sopen();     # -- whole again

Session t = {{sopen(), 0}, 7};
sclose(t.conn.fd);  # -- t and t.conn partly moved
```

A partly moved container cannot be used, moved, lent or released until it
is filled again; through a share, before the procedure returns.

### F27: swap

```hen
rsrc_swap(ports[i], ports[j]);    # -- fine: always leaves both full
```

### F28: freeing a container that still holds a resource

```hen
%^[n %sint] ports = @(.trust) cast(mem.alloc(n * sizeof(sint)));
mem.free(ports);    # -- compile error: n handles still open
```

### F29: unions

```hen
union { Conn c; sint code; } u;    # -- compile error: Conn holds a resource
```

## Also checked

```hen
proc make as () View {
    [4 sint] a;
    return {ptrof(a), 4};                 # -- compile error: in a struct, still outlives a
}

ptrof(flags.mode);                        # -- compile error: a bit field has no address

Conn a = {sopen(), 0};
Conn b = a;                  # -- moved: a is dead (C: the struct-copy double free)
b = {sopen(), 0};            # -- compile error: b still holds fd
Conn c = {x, x};             # -- compile error: x moved twice
proc bye as (Conn c) { }     # -- compile error: c.fd not released

Session s = {{sopen(), 0}, 7};
typeof(s);                   # -- %Session: implicit through every level

type TlsConn as Conn { u008 mode; };
TlsConn t = {sopen(), 0, 1};
Conn d = cast(t);            # -- moves t: mode dropped, fd goes to d (F10)

[4 %sint] ports;
for 0..<4 -> sint i { ports[i] = sopen(); }    # -- each filled once
sclose(ports[i]);                               # -- compile error: i known only while running
sclose(ports[2]);                               # -- a literal index: followed
ports[2] = sopen();                             # -- full again
^%sint p = ptrof(ports[1]);                     # -- a share of ports[1]
sclose(ports[1]);                               # -- compile error: frozen while p is used
p^;
for 0..<4 -> sint i { sclose(ports[i]); }      # -- each released once
```

**Holds.**
