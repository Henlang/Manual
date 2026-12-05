# Showcase: Data Structures

Containers that C, C++, Rust, Zig, Odin and C3 programmers write every
week, and how Hen does them. Not complete programs: the parts that matter.
Verdicts: [Showcase](showcase.md).

The Hen code assumes:

```hen
# import module "memory" as mem;
# import module "math" as math;
# import label "print_int": proc print_int as (sint n);
# import label "copy_bytes": proc copy_bytes as (@(.share) ^void dst, @(.ro) ^void src, u064 n);
```

## Open

| # | Finding | Verdict |
|---|---------|---------|
| F61 | a cursor that walks a list to change a node deep inside | **Gap** |
| F62 | a doubly linked list: unlinking from the middle | **Fluency** |
| F63 | an intrusive list, with `container_of` | **Missing** |
| F64 | an arena that hands out writable pieces | **Gap** |
| F83 | a scoped temporary allocator | **Gap** |
| F84 | a `for` over resources, by borrow or by share | **Gap** |

## Settled

| # | Finding | Verdict |
|---|---------|---------|
| F58 | a growable vector, and changing it while looking into it | **Holds** |
| F59 | a ring buffer | **Holds** |
| F60 | a hash map whose values are resources | **Holds** |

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

proc vec_push as (@(.share) IntVec v, sint x) {
    if v.len == v.cap {
        v.cap *= 2;
        %^[? sint] bigger = @(.trust) cast(mem.alloc(v.cap * sizeof(sint)));
        copy_bytes(rsrc_share(bigger), rsrc_borrow(v.items), v.len * sizeof(sint));
        mem.free(v.items);           # -- a share may replace the block...
        v.items = bigger;            # -- ...if it puts one back
    }
    v.items^[v.len] = x;
    v.len++;
}

%^[? sint] view = rsrc_borrow(v.items);    # -- v is partly lent
vec_push(rsrc_share(v), 1);                # -- compile error: v is partly lent
print_int(view^[0]);
```
:::

::::

**Holds.** Only a share can replace the block, and no borrow exists
meanwhile.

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
    [64 Resource<sint>] conns;      # -- each slot keeps its state while running
};

proc map_put as (@(.share) ConnMap m, u064 key, %sint conn) {
    for 0..<64 -> u064 n {
        u064 i = math.modulus(key + n, 64);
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

**Holds.** Which slots are full is known only while running, so the state
is part of the type, as for a vector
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
proc push_back as (@(.share) Resource<^Node> head, Resource<^Node> n) {
    ^Resource<^Node> cur = ptrof(head);    # -- ptrof of a share: a borrow, read-only
    loop rsrc_active(cur^) {
        cur = ptrof(cur^^.next);           # -- compile error: a ptrof cannot be re-assigned
    }
    cur^ = n;                              # -- compile error: a borrow cannot write
}

proc push_back2 as (@(.share) Resource<^Node> link, Resource<^Node> n) {
    if not rsrc_active(link) { link = n; return; }
    push_back2(rsrc_share(link^.next), n); # -- compile error: a share cannot share
}

# -- what works: move the rest out, so it is an owner again, and put it back
proc append as (Resource<^Node> list, Resource<^Node> n) Resource<^Node> {
    if not rsrc_active(list) then return n;
    list^.next = append(list^.next, n);
    return list;
}
```
:::

::::

**Gap.** Should a share be able to pass a share of its own member down a
call, dead until the call returns, exactly as
[passing a share](../resources.md#lending-from-a-share) works? That is
Rust's reborrow, and it would make the second form work.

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
    Resource<^DNode> next;          # -- owns the next node
    ResourceHandle<^DNode> prev;    # -- names the previous one
};

rsrc_share(n^.prev);                # -- compile error: nothing is reached through a handle
```
:::

::::

In Hen the previous node is not reached through its handle, so unlinking
walks from the head, comparing handles: O(n) where C is O(1).

**Fluency.** It is safe, and slow for this one job. Rust programs mostly
give up too, with indexes into a `Vec`. Hen can do the same: nodes in one
array, `prev` and `next` as plain indexes.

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
type Link as struct { ^Link next; ^Link prev; };
type Task as struct { sint pid; Link link; };

^Task t = @(.trust) cast(ptr_offset<d008>(l, -offsetof(Task.link)));
```
:::

::::

The arithmetic is fine with `.trust`. The links are not: they are plain
pointers between items owned elsewhere, which only
[leaving the rules](../resources.md#leaving-the-rules) can make.

**Missing.** Hen has no safe intrusive list. Fine for code that talks to a
kernel; is it needed in pure Hen?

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

proc arena_alloc as (@(.share) Arena a, u064 n) ^[? u008] {
    ^[? u008] p = ptr_offset(a.block, a.used);    # -- of a share: a borrow
    a.used += n;
    return p;                                     # -- !(.from=a), filled in
}

^[? u008] x = arena_alloc(rsrc_share(arena), 16);
^[? u008] y = arena_alloc(rsrc_share(arena), 16);    # -- compile error: arena is passed on while x is used
x^[0] = 1;                                           # -- compile error: x is a borrow
```
:::

::::

Each piece is read-only, and the arena stays lent while any piece lives.
The built-in [`HeapArenaAllocator`](../allocator.md) does the job, but a
user-written arena cannot.

**Gap.** Rust's answer is `split_at_mut`: one share split into two that do
not overlap. Should Hen let a share hand out shares of parts it can prove
are apart, as the compiler already follows members one by one?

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
    @(.auto_rel) HeapArenaAllocator tmp;
    @(.allocator=tmp) [? data] s = format(name, id);    # -- proposed
    # -- ...
}    # -- tmp, and everything from it, freed here
```
:::

::::

**Gap.** Two things are open: how a variable is
[attached to an allocator](../design_notes.md#allocators), and whether the
pieces an arena hands out can be written to (F64).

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
for conns -> %sint c { sclose(c); }                # -- moved out? today it does not say

for conns -> @(.borrow) %sint c { show(c); }       # -- proposed: lent
for conns -> %sint c { sclose(c); }                # -- proposed: moved, each released once
```
:::

::::

For plain values, `for a -> sint x` gives each element. For resources it
does not say whether each is moved, borrowed or shared.

**Gap.** Proposed: moved by default, which empties the array as the `for`
rule already allows; `@(.borrow)` or `@(.share)` on the variable to lend
each instead.
