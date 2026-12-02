# Stress Test: Automations and Resources

This page is different from the other samples. It does not show Hen at its
best: it tries to break it. Each case takes a known hard problem, often a
real bug pattern from C, C++, Rust, Zig or Odin, writes it in Hen, and
checks whether the rules of [resources](../resources.md) and
[macro automations](../automation.md) hold.

Each case ends with a verdict:

| Verdict | Means |
|---------|-------|
| **Holds** | the rules catch the problem, or handle it cleanly |
| **Gap** | the rules do not say what happens: a decision is needed |
| **Hole** | the rules as written let a bug through |
| **Grammar** | a question about how the code is read, not what it means |

## Findings at a glance

| # | Finding | Verdict | Case |
|---|---------|---------|------|
| F1 | a share or borrow auto-casts to a plain number for *any* plain parameter, so a Hen procedure can keep it | **Hole** | [Lock guard](#c-lock-guard) |
| F2 | moving a resource out of a struct member, or out through a share, is not defined | **Gap** | [Linked list](#rust-a-singly-linked-list) |
| F3 | releasing a container whose member still holds a resource is not defined | **Gap** | [Linked list](#rust-a-singly-linked-list) |
| F4 | the loop rule rejects a resource that is moved and refilled in the same pass; `Resource: x;` works around it | **Gap** | [Refilling in a loop](#refilling-a-resource-in-a-loop) |
| F5 | a pointer into heap memory that owns nothing cannot be stored, so parent links and doubly linked lists are impossible | **Gap** | [Tree with parents](#c-and-rust-a-tree-with-parent-links) |
| F6 | nothing ties one resource to another that it depends on: a lock to its mutex, an iterator to its list | **Hole** | [Lock guard](#c-lock-guard) |
| F7 | a struct can hold a pointer into itself, which a copy or a move leaves pointing at the old place | **Hole** | [Pointer into itself](#rust-a-struct-that-points-into-itself) |
| F8 | a `defer` that releases a resource is not tied to the move rules | **Gap** | [Odin defer](#odin-defer) |
| F9 | an error from an `.auto_rel` release while the procedure is already returning an error | **Gap** | [Zig errdefer](#zig-errdefer) |
| F10 | a borrow and a share of the same owner in one call | **Gap** | [Two-phase borrow](#rust-a-borrow-and-a-share-in-one-call) |
| F11 | whether `for` over a resource borrows it for the loop | **Gap** | [Iterator invalidation](#c-iterator-invalidation) |
| F12 | an array of automations that have a `# .init` cannot be written | **Gap** | [Array of automations](#an-array-of-automations) |
| F13 | the ban on resources in unions must reach implicit resources too | **Gap** | [Union](#a-union-holding-an-implicit-resource) |
| F14 | swapping two elements of an array of resources by runtime index needs `Resource` | **Gap** | [Swap](#rust-swapping-two-resources) |
| F15 | templates given a resource type: an error only when the template is used | **Gap** | [Template](#a-template-given-a-resource) |
| F16 | whether `.borrow` and `.share` make two signatures different, in a procedure automation | **Gap** | [Procedure automation](#a-procedure-automation-split-by-borrow-and-share) |
| F17 | Hen has no null: no way to test a C pointer, or write an empty link | **Gap** | [realloc](#c-the-realloc-leak) |
| F18 | `Resource<^T>` could keep its state in the pointer itself, null for released, at no cost | idea | [Linked list](#rust-a-singly-linked-list) |
| L1 | `>>` closing two template brackets, as in `Resource<Pointer<sint>>` | **Grammar** | [Grammar](#grammar) |
| L2 | `Coloring{(0.5)}` and a struct initializer starting with a value in brackets | **Grammar** | [Grammar](#grammar) |
| L3 | a share or borrow as a struct member: no way to write it | **Grammar** | [Lock guard](#c-lock-guard) |

## Cases that hold

### C++: using a value after it moved

C++ leaves a moved-from object "valid but unspecified", and lets you use
it:

```cpp
std::vector<int> a = make();
std::vector<int> b = std::move(a);
a.size();    // compiles; the result is anyone's guess
```

```hen
%^[? sint] a = make_list(8);
%^[? sint] b = a;    # -- moved
countof(a^);         # -- compile error: a is dead
```

**Holds.**

### C: the double free from a struct copy

```c
Buffer a = buffer_make();
Buffer b = a;          /* two owners of a.bytes */
free(a.bytes);
free(b.bytes);         /* freed twice */
```

```hen
Buffer a = (64);
Buffer b = a;          # -- moved: a is dead, and only b's # .quit runs
```

**Holds.** A struct or automation with a resource member is a resource
itself, so it moves.

### C: the realloc leak

The classic C bug: when `realloc` fails it returns null and leaves the old
block alone, and the assignment loses it.

```c
p = realloc(p, n);    /* on failure: p is null, and the old block leaks */
```

`realloc` may or may not release `p`, which is what
[`rsrc_share_releasable`](../resources.md#when-c-may-or-may-not-release-it)
is for:

```hen
# import label "realloc": proc c_realloc as (^void p, u064 n) ^void;

%^void p = mem.alloc(64);
^void q = c_realloc(rsrc_share_releasable(p), 128);

if q == 0 {               # -- F17: there is no null to compare with
    rsrc_acquire(p);      # -- failed: the old block is still ours
    mem.free(p);
} else {
    rsrc_release(p);      # -- realloc released the old block
    p = rsrc_acquire(q);  # -- p is dead, so it can take the new one
    mem.free(p);
}
```

Writing `p = c_realloc(...)` straight away is a compile error, since `p`
is unknown after the call. **Holds**, apart from F17.

### Zig: errdefer

Zig releases what was made so far when a later step fails:

```zig
fn openPair() !Pair {
    const log = try open("log");
    errdefer close(log);
    const data = try open("data");
    return .{ .log = log, .data = data };
}
```

In Hen, `.auto_rel` does the same, because it runs nothing when the
resource has moved:

```hen
type Pair as struct { %s032 log; %s032 data; };

proc open_pair as () Pair &Error {
    @(.auto_rel) %s032 log = fopen(@(.direct) ptrof("log")) try(Error e) { return e; };
    @(.auto_rel) %s032 data = fopen(@(.direct) ptrof("data")) try(Error e) { return e; };
    return {log, data};    # -- both move out: nothing is released
}
```

If the second `fopen` fails, `log` is closed on the way out. If both
succeed, both move into the result, and nothing runs. **Holds**, and with
no new feature.

**F9.** `fclose` can return an error itself. If it does while `open_pair`
is already returning `e`, which error leaves the procedure? The rules say
an error from a release belongs to the scope, and an unhandled one stops
the program. Here there would be two errors at once.

### C++: iterator invalidation

Adding to a vector while looping over it can move its memory, and the loop
keeps reading the old block:

```cpp
for (int x : v)
    if (x == 0) v.push_back(1);    // may reallocate under the loop
```

```hen
for list^ -> sint x {
    if x == 0 then grow(rsrc_share(list), 2 * n);    # -- compile error, if the loop borrows list
}
```

**Holds, if** a `for` over a resource borrows it for the whole loop.
**F11:** the rules do not say so yet.

## Cases that need a decision

### Refilling a resource in a loop

A loop that closes one file and opens the next on each pass:

```hen
%sint current = sopen();

loop more() {
    sclose(current);       # -- moved out
    current = sopen();     # -- and filled again before the next pass
}

sclose(current);
```

This is sound: at the start of every pass, `current` holds a file. But the
rule as written, "moving a resource declared outside the loop is a compile
error", rejects it.

Today the answer is a
[re-declaration cast](../cast.md#re-declaration-cast) at the top of the
body, which keeps the state while running, for this loop only:

```hen
loop more() {
    Resource: current;
    sclose(current);
    current = sopen();
}
```

**F4.** A rule the compiler could prove instead: a resource declared
outside a loop must be in the same state at the end of each pass as at
the start. Then this loop would need nothing, and cost nothing.

### Rust: a singly linked list

Rust's `Option<Box<Node>>` is a link that may be empty. In Hen, an empty
or full link known only while running is a `Resource`:

```rust
struct Node { value: i32, next: Option<Box<Node>> }
```

```hen
type Node as struct {
    sint value;
    Resource<^Node> next;     # -- may be empty
};

proc push as (@(.share) Resource<^Node> head, sint v) {
    Resource<^Node> n = @(.trust) cast(mem.alloc(sizeof(Node)));
    n^.value = v;
    n^.next = head;           # -- F2: moves the resource out of a share
    head = n;                 # -- and puts a new one in
}

proc free_list as (Resource<^Node> head) {
    loop rsrc_active(head) {
        Resource<^Node> next = head^.next;    # -- F2: moves a member out, through a pointer
        mem.free(head);                       # -- F3: is next checked as moved out first?
        head = next;
    }
}
```

**F2.** The rules cover moving a resource out of an array by a literal
index, but not out of a struct member, and not out of a share. `push`
needs both: Rust's `mem::replace`. One possible rule: a member can be moved
out, leaving the container partly moved, and it must be filled again
before the container is used, moved or released.

**F3.** `mem.free(head)` frees a `Node`. If `head^.next` still held a
node, the rest of the list would leak. Releasing a container with a live
resource member should be a compile error, or an abort for a `Resource`.

**F18.** A `Resource<^Node>` keeps its state while running. For a
pointer, null could be that state, so a list of `Resource<^Node>` costs no
more than C's list: Rust does the same for `Option<Box<T>>`.

### C and Rust: a tree with parent links

A tree where each node knows its parent, or a doubly linked list, is famously
hard in Rust. In Hen:

```hen
type TreeNode as struct {
    sint value;
    Resource<^TreeNode> left;
    Resource<^TreeNode> right;
    ^TreeNode parent;          # -- F5: points into heap memory, owns nothing
};
```

**F5.** There is no way to fill `parent`. A pointer to heap memory comes
only from a borrow or a share of its owner, and neither can be stored. Hen
has no pointer that refers to heap memory without owning it.

The way that works today is the one Rust and Zig programs often use: keep
the nodes in one array, and link them by index.

```hen
type TreeNode as struct {
    sint value;
    u032 left, right, parent;    # -- indexes into nodes; 0 for none
};

%^[? TreeNode] nodes = make_nodes(1024);
```

Whether Hen should also have an unchecked pointer for this, or a checked
one in the style of a generational index, is the decision.

### C++: lock guard

C++ unlocks when the guard leaves scope:

```cpp
{
    std::lock_guard<std::mutex> g(m);
    // ...
}    // unlocked here
```

In Hen, the lock can be a resource that `.auto_rel` releases:

```hen
proc lock as (@(.share) %Mutex m) @(.rel_proc=unlock) %Lock { ... }
proc unlock as (%Lock l) { ... }

@(.auto_rel) %Lock g = lock(rsrc_share(m));
```

**F6.** Nothing ties `g` to `m`. Releasing `m` while `g` is still held
compiles, and `unlock` then works on a mutex that is gone. Rust ties them
with a lifetime. Hen needs a way to say that one resource depends on
another: it must be released first, and the other cannot move or be
released while it lives.

**F1.** Worse: `unlock` needs to know which mutex to unlock, so `lock`
must keep it somewhere. The rules say a borrow or share given to a plain
parameter passes the plain number. If that holds for Hen procedures, and
not only foreign ones, then any Hen procedure with a plain parameter can
keep the number in a struct, and use it after the owner releases it:

```hen
proc keep as (^void p) { saved = p; }    # -- a plain parameter
keep(rsrc_borrow(block));                # -- passes the plain number
mem.free(block);
use(saved);                              # -- after the release: not caught
```

The auto-cast should apply to foreign procedures only.

**L3.** If `Lock` were an automation holding a share of the mutex, its
member would need to be written as a share. Attributes like `.share` are
allowed on parameters and locals, but not on members.

### Rust: a struct that points into itself

```hen
# macro object Parser
{
    [64 data] text;
    ^data cursor;                         # -- points into text

    # .init () { cursor = ptrof(text[0]); }
}

Parser a = ();
Parser b = a;    # -- a copy: b.cursor still points into a.text
```

**F7.** `Parser` holds no resource, so it copies freely, and the copy's
`cursor` points into the original. When `a` leaves its scope, `b.cursor`
points at a stack slot that has been reused. Rust forbids this by
default, and needs `Pin` to allow it. Hen could forbid a member pointing
into its own struct, or make such a struct move only, and never copy.

### Odin: defer

```text
f, err := os.open("x")
if err != nil { return }
defer os.close(f)
```

```hen
%sint f = sopen();
defer sclose(f);
consume(f);    # -- f moves away; the deferred sclose(f) then uses a dead f
```

**F8.** `.auto_rel` runs nothing if the resource has moved, but a `defer`
is plain code. Either a deferred release counts as the release at the end
of the scope, so moving `f` after it is a compile error, or `defer` on a
resource is not allowed, and `.auto_rel` is the only way.

### Rust: a borrow and a share in one call

Rust needed "two-phase borrows" to accept this:

```rust
v.push(v.len());
```

```hen
push(rsrc_share(v), len(rsrc_borrow(v)));
```

**F10.** The borrow is only used to work out an argument, and is over
before `push` runs. Whether that is allowed depends on when the share
begins: when it is written, or when the call starts. The simple rule is
that the arguments are worked out first, so the borrow has ended.

### Rust: swapping two resources

```hen
%sint a = sopen();
%sint b = sopen();
%sint t = a;    # -- a is dead
a = b;          # -- b is dead, a holds again
b = t;          # -- t is dead, b holds again
```

**Holds** for two variables. **F14:** for two elements of an array by
runtime index, `ports[i]` and `ports[j]`, moving out is a compile error,
so the array must be of `Resource`. A built-in swap would always leave
both elements full, so it could be allowed: `rsrc_swap(ports[i], ports[j])`.

### An array of automations

```hen
[4 Buffer] pool;                              # -- compile error: Buffer has a # .init
[4 Buffer] pool = {(64), (64), (64), (64)};   # -- F12: is this the way?
```

**F12.** An automation with a `# .init` cannot be declared without one, so
an array of them needs a way to start each element: a list of `( )` as
above, or a `for` that fills each element once, as for
[arrays of resources](../resources.md#arrays-and-structs).

### A union holding an implicit resource

```hen
type Conn as struct { %s032 fd; };

union {
    Conn c;     # -- Conn holds a resource
    sint code;
} u;
```

**F13.** A union cannot hold a resource, and `Conn` is one, implicitly.
The ban must follow implicit resources, through every level.

### A template given a resource

```hen
type Pair as <type T> struct { T a, b; };

proc twice as <type T> (T x) Pair<T> {
    return {x, x};     # -- x used twice
}

twice<sint>(5);        # -- fine
twice<%sint>(h);       # -- x is moved twice: a compile error, inside the template
```

**F15.** The error is found only when the template is used with a
resource, as in C++. That is safe, but the message points inside the
template. A way to say "T cannot be a resource" on the template would
move the error to the call.

### A procedure automation split by borrow and share

```hen
proc look as (@(.borrow) %sint h) {}
proc take as (%sint h) {}

# macro procedure use { look, take };

use(rsrc_borrow(x));    # -- look?
use(x);                 # -- take?
```

**F16.** Both have the parameter type `%sint`. Whether `.borrow` and
`.share` make the signatures different decides if this is allowed.

## Grammar

**L1: `>>`.** `Resource<Pointer<sint>>` ends with `>>`, which is also the
shift operator. C++ had this problem until 2011. The rule C++ uses: inside
template brackets, `>>` is read as two closing brackets.

**L2: `Coloring{(0.5)}`.** An automation made with an initializer around
its `# .init` values. A struct initializer can also start with a value in
brackets: `Pos{(1 + 2), 3}`. The two read the same until the compiler
knows whether the type is an automation. That is fine for the compiler,
which knows the type, but worth keeping in mind for tools that only read
the text, such as the highlighter.

**L3.** See [Lock guard](#c-lock-guard).

**Checked, and fine:**

- `%` is not an operator in Hen: the remainder is in the `math` module. So
  `%sint` cannot be misread.
- `rsrc_share` and `rsrc_share_releasable` are separate words, so neither
  is read as part of the other.
- `0c"h"` gives a character as a number, so automation methods that take a
  `data` need no character literal.
