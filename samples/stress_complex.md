# Stress Test: Complex Programs

The earlier pages test one rule at a time. These cases are whole problems
where many rules meet at once: the structures that are hardest to write
safely in any language. Verdicts: [Stress Test](stress.md).

The Hen code assumes:

```hen
# import module "mem" as mem;    # -- CommonLibrary
# import label "print_int": proc print_int as @(.callconv("C")) (sint n);
```

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F95 | an object's `.quit` that walks its fields through shares | **Holds** |
| F96 | an LRU cache: a hash map and a list over the same nodes, with places reused | **Holds** |
| F97 | a graph with cycles: a removed node's place filled again; a stale edge is the program's logic | **Holds** |
| F98 | a struct that holds a share of its own member, then moved | **Holds** |
| F99 | a coroutine given a share of one logger on each call | **Holds** |
| F100 | a template that does one thing for resources, another for plain values: `T is @(.res) type` | **Holds** |
| F101 | a plugin, built apart, handed an `Anything`: trusted plugins only | **Holds** |
| F102 | a syntax tree built in an arena object | **Holds** |
| F103 | returning an object that holds a share of another | **Holds** |

## F97: a graph with cycles

Nodes live in one array, the common owner. Edges are shares made from it,
so cycles are fine: nothing owns anything else.

```hen
type GNode as struct {
    sint value;
    [4 @(.share_rw) ^GNode] edges;     # -- shares made from nodes
    u008 n_edges;
};

main {
    [64 %^GNode] nodes;                    # -- each place owns one node
    nodes[0] = make_node(1);
    nodes[1] = make_node(2);
    nodes[0]^.edges[0] = ptrof(nodes[1]^);
    nodes[1]^.edges[0] = ptrof(nodes[0]^);     # -- a cycle: fine, both are shares

    mem.release(nodes[1]);                    # -- node 1 removed
    nodes[1] = make_node(9);               # -- and its place filled again
    sint v = nodes[0]^.edges[0]^.value;    # -- 9: the edge reaches the new node
}
```

The edge from node 0 is a share of node 1. While place 1 is empty, using
it aborts: the place's hidden cell says it is empty. Once the place is
filled again, the old edge reaches the new node. That is never a memory
error, only a link the program forgot to update, as when C reuses an
array slot ([Links between things side by side](../resources.md#links-between-things-side-by-side)).

**Holds.** Updating links when a place is reused is the program's job:
set a stale edge to `0`.

## F101: a plugin and `Anything`

```hen
proc plugin_entry as (^Anything host) { ... }    # -- in a library built apart
```

Inside one program the compiler sees every full name, so two types
[cannot share one](../module.md#naming-a-project). A plugin built apart
could declare a type with the same full name as the host's, and its cast
back from `Anything` would pass.

**Holds**, for plugins you trust. A plugin built from the same
declaration, by importing the module that declares the type, gets the
same type id, so the cast back works across the two binaries
([Anything](../high_level_types.md#anything)). Guarding against a
plugin you do not trust is not Hen's job: load only verified plugins.

## F103: returning an object that holds a share

```hen
# macro object Parser
{
    @(.share_rw) ^Lexer lex;          # -- a share of a Lexer owned outside

    # .state {
        .init (@(.share_rw) ^Lexer l) { lex = l; }
        .quit () {}
    }
}

proc make_parser as (@(.share_rw) ^Lexer l) Parser {
    return Parser(l);               # -- !(.from=l), filled in from the .init
}
```

**Holds.** An object is returned as any resource is. It may not go above
what its shares were made from; the same level is fine. Built from a
parameter, it is tied to it with `!(.from)`
([Returning an object](../object.md#returning-an-object)).

## F95: a .quit that walks its fields

```hen
.quit () {
    for slots^ -> @(.share_rw) Slot s {
        if s.used then drop(ptrof(s));
    }
    mem.release(slots);
}
```

From the [Completeness Check](complete.md). Each slot is shared, its text
released, and only then the block freed: freeing a block that still
holds resources would be a compile error.

**Holds.**

## F96: an LRU cache

A hash map finds a node by key; a list keeps the nodes in order of use.
Both point at the same nodes, and evicting one reuses its place.

```hen
type Entry as struct {
    u064 key;
    %sint conn;                            # -- the cached resource
    @(.share_rw) ^Entry newer;
    @(.share_rw) ^Entry older;
    uptr id;                               # -- the resource's address, to tell a reused place apart
};

%^[64 Entry] pool = @(.trust) cast(mem.alloc(64 * sizeof(Entry)));

proc evict as (@(.share_rw) ^Entry e^) {
    sclose(e.conn);                        # -- the resource is released
    e.older^.newer = e.newer;              # -- unlinked: shares of pool
    e.newer^.older = e.older;
}
```

The map and the list hold shares of `pool`, the common owner. A share
kept somewhere else still reaches the place after it is reused. Comparing
the stored `id` (the resource's address cast to `uptr`) with the one in
the place tells whether it is still the same entry; you own the risk.

**Holds**, comparing the address for a reused place.

## F98: a struct that points into itself

Rust needs `Pin` for this. A buffer with a cursor into its own bytes:

```hen
type Reader as struct {
    %^[? u008] bytes;
    @(.share_ro) ^[? u008] at;             # -- a share of bytes, inside the owner
};

main {
    Reader r = {load(), 0};
    r.at = ptr_offset(rsrc_share_ro(r.bytes), 4);
    Reader s = r;                              # -- r moved: every share of it ends, r.at too
    u008 b = s.at^[0];                         # -- compile error: s.at ended with the move
    s.at = ptr_offset(rsrc_share_ro(s.bytes), 4);    # -- fine: set again
}
```

A share stored inside its owner is allowed, and moving the owner ends it
([Where a share can go](../resources.md#where-a-share-can-go)). Nothing
dangles: the stale cursor is a compile error until it is set again.

**Holds.**

## F99: coroutines that share a logger

```hen
proc worker as coroutine (@(.share_rw) %Log log, sint id) sint {
    log_line(rsrc_share_rw(log), id);
    yield 1;                               # -- the next call brings its own share
    log_line(rsrc_share_rw(log), id);
    return 0;
}

main {
    @(.auto_rel) %Log log = log_open();
    worker a;
    worker b;
    a(rsrc_share_rw(log), 1);
    b(rsrc_share_rw(log), 2);                  # -- two shares in one thread: aliases
}
```

Parameters are passed in fresh on every call, so the coroutine keeps no
share across the `yield`: each state starts with the share its call
brings, and a later call resumes with its own (F36). In one thread the shares never write at the same moment.

**Holds.** On real threads, the logger would be handed over with
`rsrc_share_rw_thread` ([Threads](../procedure.md#threads)).

## F102: a syntax tree in an arena

```hen
type Expr as union {
    sint num;
    struct { ^Expr left; ^Expr right; } add;    # -- shares of the arena, not owners
};

proc parse as (@(.share_rw) Arena a, @(.ro) ^[? data] src) ^Expr {
    ^Expr e = @(.trust) cast(a.alloc(sizeof(Expr)));
    ...
    return e;                                   # -- !(.from=a), filled in
}

() {
    Arena tmp = Arena(4096);
    ^Expr tree = parse(rsrc_share_rw(tmp), text);
    print_int(eval(tree));
}    # -- tmp quits: the whole tree freed at once
```

Every node is a share of the arena's block, so the tree cannot outlive
`tmp`, and nothing in it is released one by one. The union holds no
resource, only shares, so it needs no tag rules
([Allocators](../allocator.md)).

**Holds.**
