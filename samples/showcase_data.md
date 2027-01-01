# Showcase: Data Structures

Containers that C, C++, Rust, Zig, Odin and C3 programmers write every
week, and how Hen does them. Not complete programs: the parts that matter.
Verdicts: [Showcase](showcase.md).

The Hen code assumes:

```hen
# import module "mem" as mem;    # -- CommonLibrary
# import module "C" as C;        # -- CommonLibrary
# import label "print_int": proc print_int as @(.callconv("C")) (sint n);
# import label "copy_bytes": proc copy_bytes as @(.callconv("C")) (@(.share_rw) Raw<^void> dst, @(.ro) Raw<^void> src, u064 n);
```

## Open

None.

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F58 | a growable vector, and changing it while looking into it | **Holds** |
| F59 | a ring buffer | **Holds** |
| F60 | a hash map whose values are resources | **Holds** |
| F61 | a cursor that walks a list to change a node deep inside | **Holds** |
| F62 | a doubly linked list: unlinking from the middle | **Holds** |
| F63 | an intrusive list: the link points at the item, no `container_of` | **Holds** |
| F64 | an arena that hands out writable pieces | **Holds** |
| F83 | a scoped temporary allocator: an allocator object, quit at the end of its scope | **Holds** |
| F84 | a `for` over resources: moved by default, or shared | **Holds** |

## F58: a growable vector

The classic bug: changing a vector while looking into it.

::::{tab-set}

:::{tab-item} C++
```cpp
std::vector<int> v = {0, 1, 2};
for (int& x : v)
    if (x == 0) v.push_back(1);    // may move the block: x dangles
```
:::

:::{tab-item} Rust
```rust
let mut v = vec![0, 1, 2];
for x in &v {
    if *x == 0 { v.push(1); }      // error: v is borrowed
}
```
:::

:::{tab-item} Hen
```hen
type IntVec as struct {
    %^[? sint] items;    # -- the block: a resource
    u064 len;
    u064 cap;
};

proc vec_push as (@(.share_rw) IntVec v, sint x) {
    if v.len == v.cap {
        v.cap *= 2;
        %^[? sint] bigger = @(.trust) cast(mem.alloc(v.cap * sizeof(sint)));
        copy_bytes(rsrc_share_rw(bigger), rsrc_share_ro(v.items), v.len * sizeof(sint));
        mem.release(v.items);           # -- a share may replace the block...
        v.items = bigger;            # -- ...if it puts one back
    }
    v.items^[v.len] = x;
    v.len++;
}

main {
    %^[? sint] view = rsrc_share_ro(v.items);    # -- an ro share of the block
    vec_push(rsrc_share_rw(v), 1);               # -- fine: view follows the new block
    print_int(view^[0]);

    for v.items^ -> sint x {
        if x == 0 then vec_push(rsrc_share_rw(v), 1);    # -- compile error: v.items changes shape under the loop
    }
}
```
:::

::::

**Holds.** Growing while others look is allowed: every share reaches the
block through its owner, so it sees the new one
([Growing a resource](../resources.md#growing-a-resource)). The C++ bug,
growing inside a `for` over the vector, is a compile error
([Changing what a loop walks over](../resources.md#changing-what-a-loop-walks-over)).

## F59: a ring buffer

::::{tab-set}

:::{tab-item} C
```c
typedef struct { uint8_t data[64]; size_t head, count; } Ring;

bool ring_put(Ring *r, uint8_t b) {
    if (r->count == 64) return false;
    r->data[(r->head + r->count) & 63] = b;    // only for a power of two
    r->count++;
    return true;
}
```
:::

:::{tab-item} Hen
```hen
type Ring as struct { [64 u008] data; u064 head; u064 count; };

proc ring_put as (^Ring r, u008 b) bool {
    if r^.count == 64 then return false;
    @(.wrpi) r^.data[r^.head + r^.count] = b;    # -- wraps past the end
    r^.count++;
    return true;
}

proc ring_get as (^Ring r) u008 {
    if r^.count == 0 then return 0;
    u008 b = @(.wrpi) r^.data[r^.head];
    r^.head++;                                   # -- never wrapped by hand
    r^.count--;
    return b;
}
```
:::

::::

**Holds.** `.wrpi` wraps the index for any length, not only a power of two,
and with a known length the compiler can still turn it into a mask.

## F60: a hash map of resources

Open addressing, with a socket per key.

::::{tab-set}

:::{tab-item} C
```c
typedef struct { uint64_t keys[64]; int fds[64]; } ConnMap;

void map_put(ConnMap *m, uint64_t key, int fd) {
    for (size_t n = 0; n < 64; n++) {
        size_t i = (key + n) % 64;
        if (m->keys[i] == 0) { m->keys[i] = key; m->fds[i] = fd; return; }
    }
    close(fd);    // forget this, and the socket leaks
}
```
:::

:::{tab-item} Hen
```hen
type ConnMap as struct {
    [64 u064] keys;                 # -- 0: an empty slot
    [64 %sint] conns;               # -- each slot keeps its state in its cell
};

proc map_put as (@(.share_rw) ConnMap m, u064 key, %sint conn) {
    for 0..<64 -> u064 n {
        u064 i = C.modulus(key + n, 64);
        if m.keys[i] == 0 {
            m.keys[i] = key;
            m.conns[i] = conn;      # -- a runtime index: checked while running
            return;
        }
    }
    sclose(conn);                   # -- full: forgetting it is a compile error
}
```
:::

::::

**Holds.** Which slots are full is known only while running, so each
slot's cell keeps it, as for a vector
([F30](stress_data_structures.md#f30-a-vector)).

## F61: a cursor deep in a list

Appending to a singly linked list: walk a cursor to the last link, and
fill it.

::::{tab-set}

:::{tab-item} C
```c
void push_back(Node **head, Node *n) {
    Node **cur = head;
    while (*cur) cur = &(*cur)->next;
    *cur = n;
}
```
:::

:::{tab-item} Rust
```rust
fn push_back(mut cur: &mut Option<Box<Node>>, n: Box<Node>) {
    while let Some(node) = cur {
        cur = &mut node.next;      // a reborrow: the parent is frozen meanwhile
    }
    *cur = Some(n);
}
```
:::

:::{tab-item} Hen
```hen
proc push_back as (@(.share_rw) %^Node link, %^Node n) {
    if not rsrc_active(link) { link = n; return; }
    push_back(rsrc_share_rw(link^.next), n);    # -- an rw share of a member, passed down
}
```
:::

::::

**Holds.** An `rw` share can make an `rw` share of a member and pass it
down, at any depth: Rust's reborrow, with no lifetime written
([Sharing from a share](../resources.md#sharing-from-a-share)).

## F62: a doubly linked list

Rust's best-known hard case.

::::{tab-set}

:::{tab-item} C
```c
void unlink(Node *n) {
    n->prev->next = n->next;    // one step
    n->next->prev = n->prev;
    free(n);
}
```
:::

:::{tab-item} Rust
```rust
struct Node {
    value: i32,
    next: Option<Rc<RefCell<Node>>>,
    prev: Option<Weak<RefCell<Node>>>,    // counted, and checked while running
}
```
:::

:::{tab-item} Hen
```hen
type DNode as struct {
    sint value;
    %^DNode next;                      # -- owns the next node
    @(.share_rw) %^DNode prev;         # -- the node that owns this one
};

proc unlink_after as (@(.share_rw) %^DNode a) {    # -- removes the node after a
    a^.next^.prev = 0;                            # -- b lets go of a
    %^DNode b = a^.next;                          # -- b moves out of a
    if rsrc_active(b^.next) {
        b^.next^.prev = 0;                        # -- c lets go of b
    }
    %^DNode c = b^.next;                          # -- c moves out of b
    if rsrc_active(c) {
        c^.prev = rsrc_share_rw(a);               # -- c now hangs from a
    }
    a^.next = c;                                  # -- c moves into a
    mem.release(b);
}
```
:::

::::

**Holds.** `prev` points up the ownership chain, which a share may do
([Where a share can go](../resources.md#where-a-share-can-go)). A node
may not leave its owner while it holds a share of it, so each lets go
first. Unlinking is O(1), as in C, and every step is checked: a node
never ends up held by two owners, and a `prev` never outlives the node it
names. Letting go is plain: set the stored share to `0`.

## F63: an intrusive list

From the Linux kernel: the link lives inside the item, and `container_of`
gets back to the item.

::::{tab-set}

:::{tab-item} C
```c
struct list_head { struct list_head *next, *prev; };
struct task { int pid; struct list_head link; };

#define container_of(p, T, m) ((T *)((char *)(p) - offsetof(T, m)))

struct task *t = container_of(l, struct task, link);
```
:::

:::{tab-item} Hen
```hen
type Link as <type T> struct {
    @(.share_rw) ^T next;    # -- the next item itself, not its link
    @(.share_rw) ^T prev;
};
type Task as struct { sint pid; Link<Task> link; };

main {
    %^[? Task] tasks = @(.trust) cast(mem.alloc(3 * sizeof(Task)));    # -- the common owner

    tasks^[0].link.next = ptrof(tasks^[1]);    # -- an rw share made from tasks
    tasks^[1].link.prev = ptrof(tasks^[0]);

    ^Task t = tasks^[0].link.next;             # -- already the task: no container_of
    print_int(t^.pid);
}
```
:::

::::

**Holds.** In C the link points at the next *link*, so the code must step
back to the item around it. In Hen the link is a template, and points at
the next *item*: `container_of` is not needed. The link still lives
inside the item, and one `Link<T>` serves every item type. The links are
shares made from the common owner, here the block of tasks
([Links between things side by side](../resources.md#links-between-things-side-by-side)),
so each one is checked.

## F64: an arena

The everyday allocator of Zig and Odin: one block, handed out in pieces,
freed together.

::::{tab-set}

:::{tab-item} Zig
```zig
var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
defer arena.deinit();
const a = arena.allocator();

const x = try a.alloc(u8, 16);
const y = try a.alloc(u8, 16);
x[0] = 1;
```
:::

:::{tab-item} Hen
```hen
type Arena as struct { %^[? u008] block; u064 used; };

proc arena_alloc as (@(.share_rw) Arena a, u064 n) ^[? u008] {
    ^[? u008] p = ptr_offset(a.block, a.used);    # -- an rw share: a is rw
    a.used += n;
    return p;                                     # -- !(.from=a), filled in
}

main {
    ^[? u008] x = arena_alloc(rsrc_share_rw(arena), 16);
    ^[? u008] y = arena_alloc(rsrc_share_rw(arena), 16);    # -- fine: shares are aliases
    x^[0] = 1;                                              # -- fine: x is an rw share
}
```
:::

::::

**Holds.** Each piece is an `rw` section of the block, and lives no
longer than the arena. The pieces do not overlap, but nothing depends on
it: in one thread, two shares of the same memory are allowed. Rust needs
`split_at_mut` for this.

## F83: a scoped temporary allocator

Everything allocated for a short job, freed together at the end of a
scope.

::::{tab-set}

:::{tab-item} C3
```text
@pool()
{
    String s = string::tformat("%s-%d", name, id);
    // ...
};    // everything from the temporary allocator is freed here
```
:::

:::{tab-item} Odin
```text
s := fmt.tprintf("%s-%d", name, id)    // from context.temp_allocator
// ...
free_all(context.temp_allocator)
```
:::

:::{tab-item} Hen
```hen
() {
    var tmp = make_arena(4096);                        # -- an allocator of your own
    %^[? data] s = format(rsrc_share_rw(tmp), name, id);
    # -- ...
}    # -- tmp quits: everything from it, freed here
```
:::

::::

**Holds.** An allocator is an [object](../object.md), and every object
quits at the end of its scope. `format` takes the allocator to use as a
share; the string it gives back cannot outlive `tmp`
([Allocators](../allocator.md)). The pieces can be written to (F64).

## F84: a loop over resources

::::{tab-set}

:::{tab-item} C3
```text
foreach (&conn : conns) conn.close();
```
:::

:::{tab-item} Rust
```rust
for c in &conns { show(c); }              // borrowed
for c in conns.drain(..) { c.close(); }   // moved out
```
:::

:::{tab-item} Hen
```hen
[8 %sint] conns;
for conns -> @(.share_ro) %sint c { show(c); }         # -- shared to read
for conns -> @(.share_rw) %sint c { fill(c); }         # -- shared to change
for conns -> %sint c { sclose(c); }                    # -- moved: each released once
```
:::

::::

For plain values, `for a -> sint x` gives each element. For resources,
the variable says whether each is moved or shared.

**Holds.** Moved by default, which empties the array; `@(.share_ro)` or
`@(.share_rw)` on the variable shares each instead
([Over an array of resources](../loop.md#over-an-array-of-resources)).
