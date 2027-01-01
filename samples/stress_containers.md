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

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F20 | a pointer to a packed member: `.align` filled in, never removed | **Holds** |
| F21 | `.auto_rel` on a container releases what it holds, each with its `.rel_proc` | **Holds** |
| F22 | each member is shared on its own; the container is partly shared | **Holds** |
| F23 | the `for` rule covers a member of each element | **Holds** |
| F24 | a pointer to a member is a share of that member; the container is partly shared | **Holds** |
| F25 | a plain struct cannot hold a pointer into itself; a resource can, until it moves | **Holds** |
| F26 | a member moved out leaves the container partly moved | **Holds** |
| F27 | the destructure swap swaps two elements by runtime index | **Holds** |
| F28 | freeing a container whose member still holds a resource is a compile error | **Holds** |
| F29 | the union ban follows implicit resources through every level | **Holds** |

### F20: packed members

```hen
@(.pack) struct { u008 tag; s064 value; } m;
^s064 v = ptrof(m.value);    # -- typeof(v): @(.align=1) ^s064
v^ = 1;                      # -- fine: written safely
take(v);                     # -- compile error: take expects an aligned ^s064
```

The compiler fills in `.align`, as it does `.ro`, and nothing removes it
([Past the end, and misaligned](../pointer.md#past-the-end-and-misaligned)).

### F21: auto_rel on a container

```hen
type Pair as @(.rel_proc=pair_close) struct { %sint log; %sint data; };

main {
    @(.auto_rel) Conn c = {sopen(), 0};    # -- sclose(c.fd)
    @(.auto_rel) Pair p = make_pair();     # -- pair_close(p)
}
```

The container's own `.rel_proc` if its type has one; otherwise each
member's, the last first. A member with none is released by hand, or it
is a compile error. With no resource at any level, nothing runs
([`.auto_rel` on a container](../resources.md#auto_rel-on-a-container)).

### F22: sharing one member

```hen
type Pair as struct { %sint log; %sint data; };

main {
    copy(rsrc_share_rw(p.log), rsrc_share_ro(p.data));    # -- fine: two members, no overlap
    send(p);                                               # -- fine: the shares ended with the call
}
```

The compiler follows each member's shares. While any is shared, the
container is **partly shared**: as a whole, it cannot be moved or
released ([Arrays and structs](../resources.md#arrays-and-structs)).

### F23: a member of each element

```hen
[4 Conn] conns;
for 0..<4 -> sint i { conns[i] = {sopen(), 0}; }
for 0..<4 -> sint i { sclose(conns[i].fd); }        # -- covered
```

The F26 rules apply: each element is partly moved, its other members can
still be used, and it cannot be moved or shared until filled.

### F24: a pointer into a moved container

```hen
Conn a = {sopen(), 0};
^u032 s = ptrof(a.sent);    # -- typeof(s): (%)^u032; a is partly shared
Conn b = a;                 # -- a moved: s ends
s^ = 5;                     # -- compile error: s is used after a moved
```

`ptrof` of a member of an owner is a share of that member, and leaves the
container partly shared, so it cannot move while `s` is used. The move is a
compile error at the next use of `s`
([Pointers worked out from a resource](../resources.md#pointers-worked-out-from-a-resource)).

### F25: pointing into itself

```hen
type Parser as struct {
    [64 data] text;
    ^data cursor;               # -- points into text
};

main {
    Parser a;
    a.cursor = ptrof(a.text[0]);    # -- compile error: points into a
}
```

`Parser` is plain, so it is copied, and a copy would point at the
original. Keep an index instead
([Pointers to local variables](../pointer.md#pointers-to-local-variables)).
A resource is moved, never copied, so it can hold a share of its own
member; moving it ends that share, as any move does
([Where a share can go](../resources.md#where-a-share-can-go)).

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

A partly moved container cannot be used, moved, shared or released until it
is filled again; through a share, before the procedure returns.

### F27: swap

```hen
{ports[i], ports[j]} = {ports[j], ports[i]};    # -- fine: always leaves both full
```

### F28: freeing a container that still holds a resource

```hen
%^[n %sint] ports = @(.trust) cast(mem.alloc(n * sizeof(sint)));
mem.release(ports);    # -- compile error: n handles still open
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
proc bye as (Conn c) { }     # -- compile error: c.fd not released

type TlsConn as Conn { u008 mode; };

main {
    ptrof(flags.mode);                        # -- compile error: a bit field has no address

    Conn a = {sopen(), 0};
    Conn b = a;                  # -- moved: a is dead (C: the struct-copy double free)
    b = {sopen(), 0};            # -- compile error: b still holds fd
    Conn c = {x, x};             # -- compile error: x moved twice

    Session s = {{sopen(), 0}, 7};
    typeof(s);                   # -- (%)Session: implicit through every level
    TlsConn t = {sopen(), 0, 1};
    Conn d = cast(t);            # -- moves t: mode dropped, fd goes to d (F10)

    [4 %sint] ports;
    for 0..<4 -> sint i { ports[i] = sopen(); }    # -- each filled once
    sclose(ports[i]);                               # -- i known only while running: checked through the cell
    sclose(ports[2]);                               # -- a literal index: followed
    ports[2] = sopen();                             # -- full again
    ^%sint p = ptrof(ports[1]);                     # -- a share of ports[1]
    sclose(ports[1]);                               # -- released: p ends
    p^;                                             # -- compile error: p is used after the release
    for 0..<4 -> sint i { sclose(ports[i]); }      # -- each released once
}
```

**Holds.**
