# Stress Test: Data Structures

Vectors, linked lists and trees: resources in containers that grow on the
heap. The hardest cases, and where Rust struggles too. Rules:
[Arrays and structs](../resources.md#arrays-and-structs),
[Runtime state: Resource](../resources.md#runtime-state-resource).
Verdicts: [Stress Test](stress.md).

## Open

| # | Finding | Verdict |
|---|---------|---------|
| F30 | an array filled up to a count known while running (a vector) needs `Resource` per element | **Gap** |
| F31 | a pointer into heap memory that owns nothing: no parent links | **Gap** |
| F32 | `Resource<^T>` could keep its state in the pointer, null for released | idea |

### F30: a vector

```hen
[16 %sint] slots;
u008 used;

slots[used] = sopen();    # -- compile error: a runtime index
used += 1;
```

The same for a growable `Vec<T>` on the heap. Today: `[16 Resource<sint>]`,
a state per element, though `used` already says which are full. Could the
compiler follow "the first `used` are full", tied to `used`? A built-in
vector type? Or is `Resource` the price?

### F31: a tree with parent links

```hen
type TreeNode as struct {
    sint value;
    Resource<^TreeNode> left;
    Resource<^TreeNode> right;
    ^TreeNode parent;          # -- cannot be filled
};
```

A pointer into heap memory comes only from a borrow or share, and neither
can be stored. Today: nodes in one array, linked by index. Add an
unchecked pointer, a checked handle (generational index), or keep
indexes?

### F32: Resource at no cost

```hen
Resource<^Node> next;    # -- a pointer, plus its state
```

For a pointer, null can be the released state, as Rust does for
`Option<Box<T>>`: no cost over C.

## Settled

A singly linked list, Rust's classic hard case, works with what is
settled:

```hen
type Node as struct {
    sint value;
    Resource<^Node> next;     # -- may be empty
};

proc push as (@(.share) Resource<^Node> head, sint v) {
    Resource<^Node> n = @(.trust) cast(mem.alloc(sizeof(Node)));
    n^.value = v;
    n^.next = head;           # -- moves out of a share...
    head = n;                 # -- ...and fills it again before returning
}

proc free_list as (Resource<^Node> head) {
    loop rsrc_active(head) {
        Resource<^Node> next = head^.next;    # -- a member moves out
        mem.free(head);                       # -- fine: next has moved out
        head = next;
    }
}
```

**Holds:** Rust's `mem::replace` is a member moved out
([F26](stress_containers.md#f26-moving-a-member-out)). Freeing a node whose
`next` is still full is a compile error
([F28](stress_containers.md#f28-freeing-a-container-that-still-holds-a-resource));
for a `Resource`, known only while running, an abort.
