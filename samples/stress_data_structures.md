# Stress Test: Data Structures

Vectors, linked lists and trees: resources in containers that grow on the
heap. The hardest cases, and where Rust struggles too. Rules:
[Arrays and structs](../resources.md#arrays-and-structs),
[Where a share can go](../resources.md#where-a-share-can-go).
Verdicts: [Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F30 | a vector: each element's cell keeps its state, so a runtime index is checked while running | **Holds** |
| F31 | parent links: a share of the parent, which owns the child | **Holds** |
| F32 | `%^T` keeps its state apart from the pointer; null is not "released" | **Holds** |

### F30: a vector

```hen
[16 %sint] slots;
u008 used;

slots[used] = sopen();    # -- a runtime index: checked while running
used += 1;
for 0..<used -> sint i { sclose(slots[i]); }
```

The same for a growable `Vec<T>` on the heap. Each element keeps its
state in its [hidden cell](../high_level_types.md#the-hidden-cell):
filling a full element, or emptying an empty one, aborts. At the end of
the scope, every element must be empty, which the cells confirm while
running. On a `Raw` array, the runtime index is a compile error.

### F31: a tree with parent links

```hen
type TreeNode as struct {
    sint value;
    %^TreeNode first_child;
    %^TreeNode next_sibling;
    @(.share_ro) %^TreeNode parent;    # -- the node that owns this one
};

main {
    c^.parent^.value;                      # -- fine: read through the share
    %^TreeNode d = p^.first_child;         # -- compile error: d holds a share of p, and would be above it
}
```

A child is owned by its parent, so it is below it, and can keep a share
of it. Moving the child out of its parent, while it holds that share, is
a compile error
([Where a share can go](../resources.md#where-a-share-can-go)).

### F32: the state and null

```hen
%^Node next;    # -- a pointer, plus its state in the cell
```

A resource's state and a null pointer are different things: `rsrc_release`
marks a release, and a pointer may be null. The cell keeps the state
apart, and the compiler removes it where it is not needed.

### A linked list

A singly linked list, Rust's classic hard case, works with what is
settled:

```hen
type Node as struct {
    sint value;
    %^Node next;              # -- may be empty
};

proc push as (@(.share_rw) %^Node head, sint v) {
    %^Node n = @(.trust) cast(mem.alloc(sizeof(Node)));
    n^.value = v;
    n^.next = head;           # -- moves out of a share...
    head = n;                 # -- ...and fills it again before returning
}

proc free_list as (%^Node head) {
    loop rsrc_active(head) {
        %^Node next = head^.next;    # -- a member moves out
        mem.release(head);              # -- fine: next has moved out
        head = next;
    }
}
```

**Holds:** Rust's `mem::replace` is a member moved out
([F26](stress_containers.md#f26-moving-a-member-out)). Freeing a node whose
`next` is still full is a compile error
([F28](stress_containers.md#f28-freeing-a-container-that-still-holds-a-resource)),
or an abort when known only while running.

### A doubly linked list

```hen
type DNode as struct {
    sint value;
    %^DNode next;                      # -- owns the next node
    @(.share_rw) %^DNode prev;         # -- the node that owns this one
};
```

`prev` points up the ownership chain, so it is allowed. Unlinking node
`b` from between `a` and `c` takes three steps, each O(1): clear `c`'s
`prev`, since `c` may not leave `b` while it holds a share of `b`; move
`c` up into `a^.next`; give `c` a new `prev`, a share of `a`. Then `b` is
freed. See
[F62](showcase_data.md#f62-a-doubly-linked-list).
