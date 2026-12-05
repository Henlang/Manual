# Stress Test: Data Structures

Vectors, linked lists and trees: resources in containers that grow on the
heap. The hardest cases, and where Rust struggles too. Rules:
[Arrays and structs](../resources.md#arrays-and-structs),
[Runtime state: Resource](../resources.md#runtime-state-resource).
Verdicts: [Stress Test](stress.md).

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F30 | a vector: cast up as long as needed; uncertain at the end of the procedure, write `Resource` | **Holds** |
| F31 | parent links: a `ResourceHandle<^T>`; children are returned, and the owner adds them | **Holds** |
| F32 | `Resource<^T>` keeps its state apart from the pointer; null is not "released" | **Holds** |

### F30: a vector

```hen
[16 %sint] slots;
u008 used;

slots[used] = sopen();    # -- compile error: a runtime index
used += 1;
```

The same for a growable `Vec<T>` on the heap. The automatic cast covers
most of it: `slots` is cast up, element by element, for as long as the
procedure needs; as a struct member, in the struct's body.

At the end of the procedure, releasing in `for 0..<used` used an index
known only while running, so the state is not certain: a compile error,
and the compiler recommends `[16 Resource<sint>] slots;`
([Moves on only some paths](../resources.md#moves-on-only-some-paths)).

### F31: a tree with parent links

```hen
type TreeNode as struct {
    sint value;
    Resource<^TreeNode> first_child;
    Resource<^TreeNode> next_sibling;
    ResourceHandle<^TreeNode> parent;      # -- names the parent's owner
};

c^.parent == rsrc_handle(p);               # -- fine: compared
rsrc_borrow(c^.parent);                    # -- compile error: nothing is read through a handle
rsrc_share(c^.parent);                     # -- compile error: nothing is changed through a handle
```

A plain pointer copied into each child goes stale when the parent
changes. A handle only names the parent's owner: a child is made and
returned, and the owner, finding the parent by its handle, adds it
([Building with handles](../resources.md#building-with-handles)).

### F32: Resource at no cost

```hen
Resource<^Node> next;    # -- a pointer, plus its state
```

A resource's state and a null pointer are different things: `rsrc_release`
marks a release, and a pointer may be null. By default `Resource` keeps
its state apart, under the hood. The compiler may store it more cheaply
where that makes sense, without changing what it does.

### A linked list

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
