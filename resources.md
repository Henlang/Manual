# Resources and Ownership

A **resource** is something created outside your code, such as heap
memory, an open file or a port, and represented in it by a value. The
value is usually a number a system call gives back, an address or a file
handle; it can also be a struct, as some C libraries give. In the machine
it is a value like any other. What makes it a resource is what stands
behind it: one day it must be released, exactly once, and not used
afterwards.

Hen tracks resources to rule out the bugs C programs have with them: using
memory after it is freed, freeing it twice, and never freeing it. The
compiler proves what it can while compiling. What it cannot prove is
checked while the program runs, through a [hidden cell](#the-hidden-cell)
that keeps the resource's state.

## How Hen treats ownership

Hen gives each resource **one owner**, and others use it through
**shares**. The rules below are kept in every program:

- **While compiling**, wherever the compiler can see what happens. A
  broken rule is a compile error.
- **While running**, where it cannot, such as a move made on only one
  path. A broken rule [aborts](error_handling.md#aborts) the program,
  with a message saying where the resource was released.

There is no switch to turn a rule off. Allowing one would mean the compiler
trusting code it cannot check, which is the bug these rules exist to stop.

A type written with [`Raw`](high_level_types.md#raw-the-c-layout) has no
hidden cell, so it has no checks while running. The compiler still tracks
it, and anything it cannot prove on a `Raw` type is a compile error.

## Marking a resource: %

`%` in front of a type marks a resource, the way `^` marks a pointer.

```hen
%sint port = sopen();
%^void block = mem.alloc(64);    # -- heap memory is a resource too
```

| Type | Is |
|------|----|
| `%sint` | a number that must be released |
| `%Log` | a struct that must be released: `log.n` |
| `%^Log` | a pointer that must be released: `p^.n` |
| `^%sint` | a pointer to somebody's resource |

`^` is an address. `%^` is an address that must be released. Stack and
binary memory are never resources: they are looked after already.

`%sint` is a [high-level type](high_level_types.md): it has a hidden cell
where the compiler needs one. `Raw<%sint>` is a plain `sint` in memory,
still tracked while compiling.

## Acquiring and releasing

Three built-in commands mark the start and the end of a resource. They are
the building blocks that procedures such as `sopen`, `sclose` and the
[allocators](allocator.md) are written with.

| Command | Does |
|---------|------|
| `rsrc_acquire(n)` | marks the number `n` as a new resource, with one owner |
| `rsrc_release(x)` | marks `x` as released: `x` is consumed, and its plain value is given back |
| `rsrc_leak(x)` | marks `x` as never to be released, on purpose: `x` is consumed, and its plain value is given back |
| `rsrc_active(x)` | whether `x` holds a resource: false after a release, a leak or a move, and before one is assigned |

The commands only mark. The real work, such as closing the file, is done by
the procedure around them:

```hen
proc sopen as () %sint {
    sint fd = os_open(@(.direct) ptrof("port" 0));
    return rsrc_acquire(fd);
}

proc sclose as (%sint h) {
    os_close(rsrc_release(h));    # -- h is marked released; the OS gets the number
}

main {
    %sint x = sopen();
    sclose(x);              # -- moved in: x is dead
}
```

A procedure that releases a resource is one that takes it and does not give
it back.

`rsrc_active` costs nothing where the answer is known while compiling.
Elsewhere it reads the hidden cell:

```hen
if rsrc_active(buf) then mem.release(buf);
```

### Every resource must be released

A resource must be released, passed on, or leaked on purpose. One still
held at the end of its scope is a compile error:

```hen
proc foo as (%sint a) {
}    # -- compile error: a was not released or passed on
```

What a call gives is a resource too, even before it has a name. If nothing
keeps it, that is a compile error:

```hen
proc make as () %sint { return rsrc_acquire(1); }

proc bar as () {
    make();    # -- compile error: nothing keeps the resource
}
```

`.auto_rel` releases it at the end of its scope instead. It is paired with
`.rel_proc`, the procedure that releases the resource. `.rel_proc` is given
on the resource type, where the resource comes from, or beside `.auto_rel`
on the variable:

```hen
proc sopen as () @(.rel_proc=sclose) %sint { ... }

main {
    @(.auto_rel) %sint port = sopen();    # -- sclose runs at the end of the scope

    %sint fd = rsrc_acquire(n);
    @(.auto_rel, .rel_proc=sclose) %sint log = fd;    # -- given here instead
}
```

`.auto_rel` with no `.rel_proc` on either is a compile error.

The release runs at the end of the scope where the resource was acquired,
as if it were written there. If the variable no longer holds the resource
by then, because it was moved, released or leaked, nothing runs.

`.auto_rel` only takes a `.rel_proc` that cannot return an
[error](error_handling.md). A release that can fail would have nowhere to
send its error, above all while the procedure is already leaving with
another one. Call it yourself, and handle the error there:

```hen
proc fclose as (%File f) &Error { ... }

main {
    @(.auto_rel) %File f = fopen("log");    # -- compile error: fclose can fail
    %File g = fopen("log");
    fclose(g) try(Error e) { ... };         # -- fine: handled where it is called
}
```

The same holds when a procedure leaves early, for example with an error:
each resource it holds must be released, passed on or leaked first, or be
`.auto_rel`. A resource whose state is
[uncertain](#moves-on-only-some-paths) is settled first:

```hen
step() try(Error e) { return e; };            # -- compile error: x is uncertain here

step() try(Error e) {
    if rsrc_active(x) then sclose(x);         # -- settled first
    return e;
};
```

Only an owner is released. A share never is, except to
[replace](#growing-a-resource) the resource in place.

:::{tip}
Give a resource type, or the procedure that makes it, a `.rel_proc`
whenever you know how it is released. `.auto_rel` then works on it, and on
every container that holds it.
:::

### `.auto_rel` on a container

`.auto_rel` works on a container too: a struct or an array holding
resources, at any level. At the end of the scope, the compiler releases
what it holds:

- If the container's type has a `.rel_proc`, that runs, and releases the
  whole.
- Otherwise each member, or element, is released with its own
  `.rel_proc`: the last first, and an inner container in the same way.
- A resource with no `.rel_proc` must be released, passed on or leaked by
  hand before the scope ends. Otherwise it is a compile error, or an abort
  when that is known only while running, which says that there was no
  `.rel_proc`.
- Heap memory that holds resources is treated the same: what is in it goes
  first, then the memory.
- A container with no resource at any level: `.auto_rel` does nothing.

```hen
type Conn as struct { %sint fd; u032 sent; };
type Pair as @(.rel_proc=pair_close) struct { %sint log; %sint data; };

main {
    @(.auto_rel) Conn c = {sopen(), 0};    # -- sclose(c.fd): sopen gives fd its .rel_proc
    @(.auto_rel) Pair p = make_pair();     # -- pair_close(p): the type's own
    @(.auto_rel) View v = {items, 4};      # -- no resource: nothing runs
}
```

Each `.rel_proc` it calls must be one that cannot fail, as for any
`.auto_rel`.

### Acquiring the same number twice

The compiler follows **variables**, so it cannot always tell that two
resources are the same thing in the world:

```hen
sint fd = os_open(@(.direct) ptrof("log" 0));
%sint a = rsrc_acquire(fd);
%sint b = rsrc_acquire(fd);    # -- compile error: fd is already a resource
```

Here it can see it, so it stops. Where it cannot see it, for example when
the same number comes back from two different procedures, keeping each
number unique is up to you. Numbers from system calls already are.
`rsrc_acquire` is one of the two places where the compiler takes your
word; the other is what a [foreign procedure](#foreign-procedures) says it
does.

To have it checked, name the resources the new one must differ from, with
`.unique_from`. It is a plain equality check, made while the program runs,
and a match [aborts](error_handling.md#aborts):

```hen
%sint x = rsrc_acquire(5);
%sint y = rsrc_acquire(6, .unique_from = {x});    # -- aborts if 6 == x
```

Shares do not need to be unique: many shares of one owner is what a share
is for.

## Owners and moves

Assigning a resource **moves** it: the new name owns it, and the old one
is **dead**.

```hen
%sint x = sopen();
%sint y = x;       # -- x passes ownership to y
%sint z = y;       # -- y passes ownership to z
sclose(x);         # -- compile error: x is dead
```

Passing a resource to a procedure moves it too, and so does returning it,
and so does casting it: `cast(x)` moves `x`. A cast never gives a
plain number out of a resource; that would
[lose information](memory_safety.md#losses-that-are-never-allowed).

Nor does an assignment copy one into a plain value. The number can be
compared, `if x < 0`, but it is taken out only by giving the resource up:

```hen
%sint x = sopen();
sint n = x;                # -- compile error: a resource is not copied
sint m = rsrc_release(x);  # -- given up: a plain number again
```

A dead variable cannot be used until another resource is assigned to it.
Assigning to a variable that still owns a resource is a compile error,
because the first resource would be lost:

```hen
%sint x = sopen();
x = sopen();       # -- compile error: the first resource is lost
```

A constant resource, bound with `as`, is dead for the rest of its scope
once it has moved, since nothing can be assigned to it again.

Where it matters, the compiler clears a variable after its resource moves
out, so the old number is not left behind.

### Moves on only some paths

Where every path leaves a resource in the same state, the compiler knows
it while compiling. Where the state depends on the path taken, the hidden
cell keeps it while the program runs:

```hen
%sint x = sopen();

if ready then sclose(x);                   # -- uncertain from here: the cell keeps the state
if not rsrc_active(x) then x = sopen();    # -- held on every path: certain again
sclose(x);
```

Choosing one of two resources works the same way:

```hen
%sint h = if fast then set a else set b;    # -- one of a and b moved: both kept in their cells
if rsrc_active(a) then sclose(a);
if rsrc_active(b) then sclose(b);           # -- both certain again
sclose(h);
```

Using an uncertain resource is checked through its cell, and aborts if it
was released or moved. To avoid the check, settle the state by hand
first, with `rsrc_active`.

At the end of its scope, a resource must be certain: released, passed on
or leaked on every path, or `.auto_rel`. Otherwise it is a compile error.

On a [`Raw`](high_level_types.md#raw-the-c-layout) type there is no cell,
so an uncertain state is a compile error.

When the condition is worked out while compiling, with
[`# run`](compile_time.md#running-code-run), there is only one path,
and nothing is needed.

`break`, `continue` and `goto` are paths too: jumping past a release is the
same as leaving it out. And a loop body is a path that runs again. A
resource declared outside the loop can be moved in the body, as long as it
is filled again before it is used next:

```hen
%sint x = sopen();
loop ready {
    sclose(x);
    x = sopen();   # -- fine: filled again before the next pass uses it
}
sclose(x);

loop ready {
    sclose(x);     # -- compile error: the next pass uses x after it is gone
}
```

`yield` moves a resource out, as `return` does.

### Coroutines

A [coroutine](procedure.md#coroutines) that still holds a resource at a
`yield` may never be called again, so the compiler cannot tell whether the
release after it will run. The resource's cell keeps its state across the
`yield`.

The state is a container, and follows the rules of
[containers](#arrays-and-structs). It is a
[variable](procedure.md#where-the-state-lives), so it ends where that
variable does, at the end of the scope that declares it. Every resource it may
still hold there must be `.auto_rel`, which releases it if it is held.
Otherwise it is a compile error, unless the compiler can see that the
coroutine has finished.

```hen
proc reader as coroutine () sint {
    %sint f = sopen();              # -- held across the yield: its cell keeps the state
    loop ready {
        yield read(rsrc_share_ro(f));
    }
    sclose(f);
}

main {
    reader r;    # -- the state: f lives in it
    r();
}
```

### Arrays and structs

An array of resources starts with every element empty, since every
variable starts at zero. Each element has its own state:

- **Known while compiling**, with a literal index, `a[2]`, or a `for` over
  every index of the array that fills or releases each element once.
- **Kept while running** with any other index. Moving into an element
  that is full, or out of one that is empty, aborts.

```hen
[16 %sint] slots;
u008 used;

slots[used] = sopen();         # -- a runtime index: the element's cell keeps its state
used += 1;

[10 %sint] ports;
for 0..<10 -> sint i { ports[i] = sopen(); }
for 0..<10 -> sint i {
    sclose(ports[i]);          # -- every index once: known while compiling
}
```

The same holds for a member of each element:

```hen
[4 Conn] conns;
for 0..<4 -> sint i { conns[i] = {sopen(), 0}; }
for 0..<4 -> sint i { sclose(conns[i].fd); }    # -- each fd released once
```

An array whose [length is known only while running](array.md#a-length-known-only-while-running)
is made empty and then filled. What it still holds at the end of its scope
is released with `.auto_rel`; without it, the program aborts.

On a `Raw` array, a runtime index that moves a resource in or out is a
compile error.

A container with a resource member is itself a resource, even when it is
not declared as one: an **implicit resource**. This holds for every
container: a struct, a struct inside a struct, an array. It needs no `%` of
its own: write `Conn c;`, and release what it holds. `%Conn` would say that
the struct itself must be given back too, besides the `%sint` in it.

The states go where the container goes. Passed, returned or copied whole, a
struct with an empty member still has it empty in its new place, and
nothing releases it there.

Releasing a container's memory does not release what it holds. Freeing
memory whose members, or elements, still hold resources is a compile
error, or an abort when known only while running: release them first.

A resource member can be moved out on its own. The container is then
**partly moved**: as a whole, it cannot be used, moved, shared or released
until the member is filled again. Its other members can still be used.
Through a share, it must be filled again before the procedure returns, so
the owner never finds a hole.

```hen
type Conn as struct { %sint fd; u032 sent; };

main {
    %sint fd = c.fd;      # -- fine: c is partly moved
    send(c);              # -- compile error: c.fd is empty
    u032 n = c.sent;      # -- fine: a plain member can still be read
    c.fd = sopen();       # -- filled again
    send(c);              # -- fine
}
```

This works at every level: `t.conn.fd` leaves both `t` and `t.conn`
partly moved.

The compiler follows each member on its own when it is shared, too. Each
member has its own shares, and the container is **partly shared**: as a
whole, it cannot be moved or released until every share of a member has
ended:

```hen
type Pair as struct { %sint log; %sint data; };

main {
    %sint s = rsrc_share_rw(p.log);     # -- p partly shared while s is used
    send(p);                            # -- compile error: p is partly shared
    sclose(p.data);                     # -- fine: p.data is not shared
    use(s);
}
```

A [destructure swap](destructuring.md#destructure-swap) swaps resources.
Every place is full before and after, so it is allowed where a move is
not:

```hen
{ports[i], ports[j]} = {ports[j], ports[i]};    # -- fine: both stay full
```

A [tagged union](union.md#resources-in-a-tagged-union) can hold a
resource: it knows which member it holds, so the compiler follows that
member as it follows a struct member, and the union is a resource too.
Writing another member while one holding a resource is full is a compile
error, or an abort when known only while running: move it out first. An
`@(.untag)` union cannot hold a resource, implicit ones included, at any
level: a resource member in it is a compile error.

```hen
type Foo as struct {
    %sint a;
    sint b;
};

main {
    Foo f;        # -- f is a resource
    typeof(f);    # -- (%)Foo: implicit
}
```

`typeof` shows an implicit resource with its `%` in brackets, `(%)Foo`. A
pointer into a resource is implicitly a tracked one, `(%)^u032`. An
implicit type behaves exactly as if it were written out.

```hen
type Buffer as struct {
    %^[64 u008] bytes;
    u064 used;
};

main {
    Buffer a = {filled(0), 0};
    Buffer b = a;              # -- moved: a is dead
    mem.release(b.bytes);         # -- the member must still be released
}
```

## Sharing

The owner keeps the resource; others use it through **shares**. There are
two kinds:

| Written | Can | Made from |
|---------|-----|-----------|
| `rsrc_share_rw(x)` | read, write, and replace the resource | the owner, or another `rw` share |
| `rsrc_share_ro(x)` | read | the owner, or any share |

In one thread, any number of shares of one owner can exist at once,
`rw` and `ro` alike. The program runs one step at a time, so two shares
never write at the same moment.

```hen
%sint x = sopen();

%sint a = rsrc_share_ro(x);    # -- a reads
%sint b = rsrc_share_rw(x);    # -- b may write
%sint c = rsrc_share_ro(b);    # -- a share of a share
show(a);
fill(b);
```

While its resource is shared, the owner can still be read and written:
it is one more alias, under the same rule as the shares
([Shares are aliases](#shares-are-aliases)). Moving or releasing it
[ends](#when-shares-end) every share.

A share kept in a local is another name for the owner's place, a struct's
as well:

```hen
Conn d = rsrc_share_rw(c);
d.sent = 4;                    # -- c.sent is 4
```

A local can leave the attribute out: the compiler sees `rsrc_share_rw` or
`rsrc_share_ro`. A parameter must say it, since the procedure cannot see
where the value came from:

```hen
proc show as (@(.share_ro) %sint port) {}    # -- reads it
proc fill as (@(.share_rw) %sint port) {}    # -- may write to it

main {
    show(rsrc_share_ro(x));
    show(x);                     # -- compile error: show expects a share
}
```

`.share_rw` and `.share_ro` are short for `.rsrc(.share_rw)` and
`.rsrc(.share_ro)`.

Nothing is written through an `ro` share: not the resource, not a member of
it, not what it points at.

```hen
proc peek as (@(.share_ro) Conn c) {
    c.sent = 5;    # -- compile error: c is a share to read only
}
```

### How a share is passed

A share is never a copy. Under the hood it is a pointer to a small
wrapper that leads, through any shares in between, to the owner and its
[hidden cell](#the-hidden-cell). So what a procedure does through an `rw`
share happens to the owner itself, and the caller sees it afterwards:

```hen
type Conn as struct { %sint fd; u032 sent; };

proc send as (@(.share_rw) Conn c) {
    c.sent += 1;            # -- the caller's c.sent
}

proc reopen as (@(.share_rw) %sint port) {
    sclose(port);
    port = sopen();         # -- replaced in the caller's variable
}
```

This is the same for every resource: a `%sint`, a struct or array that
holds one, an [object](object.md). Passed **without** an attribute, a
resource moves instead. A plain value, with no resource in it, is copied
as in C.

A `%Log` that is a struct is used as the struct itself, on the owner and
through its shares. Only a `%^Log` is a pointer, followed with `^`:

```hen
type Log as struct { u032 n; };

proc add as (@(.share_rw) %Log log) { log.n += 1; }      # -- the owner's log.n
proc add_to as (@(.share_rw) %^Log log) { log^.n += 1; }
```

The compiler may pass an `ro` share of a small resource, such as a
`%sint`, by value, since nothing can change through it. It means the same.

A share of a container can also be written as a pointer. These are the
three spellings:

| Parameter | Inside | Called with |
|-----------|--------|-------------|
| `@(.share_rw) Conn c` | `c.sent` | `send(rsrc_share_rw(x))` |
| `@(.share_rw) ^Conn c^` | `c.sent` | `send(ptrof(x))` |
| `@(.share_rw) ^Conn c` | `c^.sent` | `send(ptrof(x))` |

The first two are the same thing: the first leaves the pointer
unwritten, the second writes it and [reads through it](pointer.md#automatic-dereference)
without `^`. Writing it out is allowed, and not reported. `ptrof` of an
owner already gives an [`rw` share](#pointers-worked-out-from-a-resource).

### Sharing from a share

A share can share in turn: an `rw` share makes `rw` and `ro` shares, an
`ro` share makes only `ro` shares. Every share reaches the resource
through its owner, so all of them follow the same rules, at any depth:

```hen
proc fill as (@(.share_rw) %^[? data] buf) {
    clear(rsrc_share_rw(buf));       # -- passed on, still writable
    show(rsrc_share_ro(buf));        # -- read only from here down
}
```

This is how a procedure reaches deep into a structure and changes it: each
step down takes a share of a member, and passes it on.

### Shares are aliases

Two `rw` shares of one owner are two names for the same thing. Writing
through one changes what the other sees. The compiler always knows which
shares are aliases, so it catches a value that may have gone stale:
copied out through one share, then changed through another before it is
used:

```hen
n = s1^.len;          # -- n is a copy
grow(s2);             # -- s2 is an alias of s1, and may change len
loop 0..<n { ... }    # -- compile error: n was copied before grow(s2) could change it
```

The error explains which write made the copy stale. Where the old value
is wanted on purpose, say so with `.snap`:

```hen
n = @(.snap) s1^.len;
grow(s2);
u064 added = s1^.len - n;    # -- fine: n is the length before grow
```

A copy goes stale when, between the copy and its use, something is
written through an alias, or an alias is passed to any procedure that
takes an `rw` share of it.

Giving a procedure two shares of the same memory in one call, one of them
`rw`, is a compile error by default: inside, writing through one would
change what the other is reading, the overlap bug of C's `memcpy`. A
procedure that is written for that says so with `!(.mem_alias)`, as
`memmove` is written for it:

```hen
proc copy_bytes as (@(.share_rw) %^[? data] dst, @(.share_ro) %^[? data] src, u064 n) { ... }
proc move_bytes as (@(.share_rw) %^[? data] dst !(.mem_alias=src), @(.share_ro) %^[? data] src, u064 n) { ... }

main {
    %^[? data] s = rsrc_share_rw(buf);
    move_bytes(s, rsrc_share_ro(s), n);     # -- fine: move_bytes handles overlap
    copy_bytes(s, rsrc_share_ro(s), n);     # -- compile error: copy_bytes does not
}
```

Without `.mem_alias`, the compiler may assume an `rw` share never overlaps
anything else in the call, as C's `restrict` does.

### Where a share can go

A share never reaches **above its owner**: not to a scope above the
owner's, and not to a place above the owner in ownership.

- **Down the scopes:** a share can be passed to any procedure called from
  the owner's scope, and on down.
- **Into data below the owner:** a share can be stored in a struct or an
  array declared in the owner's scope or below it, or inside the owner
  itself. Moving the owner ends those, as it ends every share.
- **Back up, as far as the owner's scope:** a procedure can return a share
  made from one of its parameters, tied to it with
  [`!(.from)`](#what-a-result-depends-on), and yield it the same way.
- **Never** into a module variable, into data that outlives the owner, or
  out through an export.

A `@(.share_rw)` member holds a writable share the same way, and can be
assigned a share and passed on to a `.share_rw` parameter:

```hen
type Holder as struct { @(.share_rw) ^Conn p; };

main {
    Holder h;
    h.p = rsrc_share_rw(a);
    send(h.p);    # -- forwarded to a .share_rw parameter
}
```

```hen
proc bad as () @(.share_ro) %^sint {
    %^[? sint] l = make_list(4);
    return first_item(rsrc_share_ro(l));    # -- compile error: reaches above l, which ends here
}
```

A child node can keep a share of its parent, since the parent owns it: the
child is below the parent. Moving the child out of the parent while it
still holds that share is a compile error, since the child would then be
above its owner:

```hen
type TreeNode as struct {
    sint value;
    [8 %^TreeNode] children;
    u008 count;
    @(.share_ro) %^TreeNode parent;    # -- a share of the node that owns this one
};

%^TreeNode c = p^.children[0];         # -- compile error: c still holds a share of p
```

The same holds for a plain pointer, `^T`: one that is kept where it would
outlive what it points at is a compile error, or an abort when known only
while running ([Where a pointer points](pointer.md#where-a-pointer-points)):

```hen
^Node first;

first = ptrof(list^.head);      # -- compile error: list may be released before first ends
b^.parent = ptrof(a^);          # -- compile error: a does not own b
a^.child^.parent = ptrof(a^);   # -- fine: a owns its child
```

`@(.bits) cast` copies bits, so it refuses a resource, and anything that
holds one: there would be two owners.

The compiler proves all of this inside each procedure and its signature.

### Links between things side by side

Two things owned by the same owner can hold shares of each other, made
from that owner: two cities on a map, an item in a cache, a listener and
the window it reports to. Each share is a way into the owner's memory,
not a copy of an address, so it is always checked:

| Changed through another share | The stored share sees |
|-------------------------------|-----------------------|
| the item's values | the new values |
| the array grows and moves | the same item, at its new place |
| the array shrinks past the item | an index past the end: aborts |
| the item is released | a released item: aborts |
| the item is released and its place filled again | whatever is in that place now |

The last row is never a memory error: the share reaches a real, live
item. It may be the wrong one, which is the program's own logic, as when
C reuses an array slot. Keep links up to date when a place is reused, or
compare the resource's address, cast to `uptr`, before trusting the share;
you own the risk.

### When shares end

Moving or releasing the owner ends every share of it. Using one after that
is a compile error, or an abort where the compiler cannot see it:

```hen
%^[n sint] list = make_list(n);
%^[n sint] view = rsrc_share_ro(list);

mem.release(list);
u008 first = view^[0];    # -- compile error: list was released
```

### What a result depends on

A result made from something a procedure was given as a share depends on
its owner. It cannot outlive the owner, and it is released first: the
owner cannot be moved or released while it lives. This ties a lock to its mutex:

```hen
proc lock as (@(.share_rw) %Mutex m) @(.rel_proc=unlock) %Lock !(.from=m) { ... }

main {
    @(.auto_rel) %Mutex m = mutex_make();
    @(.auto_rel) %Lock  g = lock(rsrc_share_rw(m));    # -- g depends on m

    mutex_free(m);    # -- m released: g can no longer be used
                      # -- compile error at the end of the scope: .auto_rel would unlock g
}
```

Without the `mutex_free`, the end of the scope releases `g` first, then
`m`.

`!(.from=m)`, a [context](attribute.md#context) on the return type, names
the parameters the result depends on. The compiler reads the body:

| The body shows | The compiler |
|----------------|--------------|
| the result comes from a parameter | [fills in](attribute.md#what-the-compiler-fills-in) `!(.from=m)` |
| the result comes from no parameter | leaves it out: the result is tied to nothing |
| it cannot tell | reports a compile error: write `!(.from=m)` or `!(.from=_)` |

`!(.from=_)` says outright that the result is tied to no parameter. If
`.from` is written, the compiler checks it against what it found. A
result that may come from one of several parameters is tied to all of
them: `!(.from={a, b})`.

```hen
proc pick as (^[? sint] list, bool c) ^sint {
    if c then return ptr_offset(list, 0);
    return c_global_item();          # -- a foreign procedure with no .from: tied to nothing
}                                    # -- fine: filled in as !(.from=list)
```

The same rule holds for [pointers](pointer.md#pointers-to-local-variables).

A returned share comes back through the procedure's hidden
[return context](high_level_types.md#the-return-context): the caller
provides the space for it, so it lives in the caller's scope, which is
below the owner:

```hen
proc first_item as (@(.share_ro) %^[? sint] list) @(.share_ro) %^sint {
    return ptr_offset(list, 0);                 # -- !(.from=list), filled in
}

proc pass as (@(.share_ro) %^[? sint] list) @(.share_ro) %^sint {
    return first_item(list);                    # -- fine: tied to pass's own parameter
}

main {
    %^[? sint] l = make_list(4);
    %^sint f = first_item(rsrc_share_ro(l));        # -- a share of l: fine
    mem.release(l);                                    # -- l released: f ends
    f^;                                             # -- compile error: f is used after l was released
}
```

`yield` hands one back the same way. A coroutine that keeps a share in its
state across a `yield` is held to the same rule: its state lives
[where its variable is declared](procedure.md#where-the-state-lives), and
that must be no higher than the owner. Until that state ends, the owner
stays shared:

```hen
proc demo as () {
    %^[? sint] l = make_list(4);

    proc walk as coroutine (@(.share_ro) %^[? sint] list) sint {
        for list^ -> sint x { yield x; }    # -- list held across each yield
        return 0;
    }

    walk w;                    # -- the state lives here, as l does
    w(rsrc_share_ro(l));       # -- fine
    mem.release(l);               # -- l released: the share in w ends
    w(rsrc_share_ro(l));       # -- compile error: l is used after it was released
}
```

A state declared at the top of a module is global, and outlives any local
owner: holding a share across a `yield` there is a compile error.

A [foreign procedure](#foreign-procedures) has no body to read. Its
`!(.from)` is written, and taken on trust:

```hen
# import label "mtx_lock": proc lock as @(.callconv("C")) (@(.share_rw) Raw<^%Mutex> m) @(.rel_proc=unlock) Raw<%Lock> !(.from=m);
# import label "first_item": proc first as @(.callconv("C")) (Raw<^[4 sint]> a) Raw<^sint> !(.from=a);
```

Without it, the result depends on none of the parameters. So
`c_alloc(64)`, imported from C's `malloc` with no `.from`, can be returned
freely. `!(.from=_)` says the same outright.

The compiler cannot check this: when a C procedure returns a pointer into
something it was given, write its `.from`.

### Growing a resource

An `rw` share can **replace** the resource the owner holds: release it, and
put a new one in its place. That is how a resource grows in place:

```hen
proc grow as (@(.share_rw) %^[? sint] list, u064 n) {
    %^[? sint] bigger = copy_into_new_block(list, n);
    mem.release(list);           # -- allowed: an rw share may replace
    list = bigger;            # -- the owner now holds the new block
}

main {
    grow(rsrc_share_rw(list), 2 * n);    # -- list still owns, now the bigger block
}
```

A share that releases must put a resource back on every path, so the owner
never finds itself empty. The same holds for a pointer to a resource,
`^%sint p`: `p^` is full when the procedure starts, and when it returns. And
for a pointer to a struct that holds one:

```hen
proc reopen as (^Conn c) {
    sclose(c^.fd);
    c^.fd = sopen();      # -- must be put back
}
```

Through a pointer from somewhere the compiler does not follow, such as
another struct's member or a call, a resource can be swapped or shared, but
not moved out or written over.

Other shares of the same owner see the new block: they reach the memory
through the owner, and keep an offset into it, not an address. One whose
offset is now past the end aborts when it is used.

A `%^[? sint]` keeps its length in its hidden cell, so the length grows
with the block:

```hen
%^[? sint] list = make_list(n);

grow(rsrc_share_rw(list), 2 * n);
list^[n] = 1;     # -- fine: the length is now 2 * n
```

### Pointers worked out from a resource

A pointer worked out with `ptr_offset` or `ptrof` is a share of the same
kind as what it was worked out from:

| Worked out from | Gives |
|-----------------|-------|
| the owner | an `rw` share |
| an `rw` share | an `rw` share |
| an `ro` share | an `ro` share |

```hen
^sint third = ptr_offset(list, 3);                   # -- an rw share of list
^sint peek = ptr_offset(rsrc_share_ro(list), 3);     # -- an ro share: read only
```

A `^T` given a `%^T` is such a pointer too. All of them end with the
resource:

```hen
%^Log a = make_log();
^Log  q = a;           # -- an rw share of a
mem.release(a);
q^.n = 3;              # -- compile error: a was released
```

A procedure that puts a new block in what it is given leaves a plain
pointer at the old one. The compiler knows which procedures do, and asks
for the pointer again after the call:

```hen
^Log q = a;
grow(rsrc_share_rw(a));    # -- a may be a new block
q = a;                     # -- without this, q^.n is a compile error
q^.n = 3;
```

A `%^Log q = rsrc_share_rw(a);` follows its owner, and needs no such step.

`ptr_offset` into an array gives a section of it: a smaller array, with
its own length, that is a share of the whole. Several sections can be
written in turn, as the pieces an arena hands out:

```hen
%^[? u008] a = ptr_offset(block, 0);     # -- an rw share: the whole block
%^[? u008] b = ptr_offset(block, 16);    # -- an rw share: from byte 16 on
a^[0] = 1;
b^[0] = 2;                               # -- fine: shares of one owner, in one thread
```

### Changing what a loop walks over

A `for` over an array of resources moves each element out by default,
or shares each one when its variable is marked `@(.share_ro)` or
`@(.share_rw)` ([Over an array of resources](loop.md#over-an-array-of-resources)).

A `for` over a resource walks over it through a share. Changing its shape
in the body, by growing, replacing or removing elements, is a compile
error, even through a procedure that takes an `rw` share of it. Changing
the values of its elements is fine:

```hen
for list^ -> sint x {
    if x == 0 then grow(rsrc_share_rw(list), 2 * n);    # -- compile error: list changes shape under the loop
}
```

### A pointer to a resource: ptrof

`ptrof` on a resource is an `rw` share in the form of a pointer:

```hen
%sint x = sopen();
^%sint p = ptrof(x);     # -- typeof(p) is %^%sint: a tracked pointer

use(p);                  # -- fine: p can read and write
show(rsrc_share_ro(x));  # -- fine: x and p are aliases
sclose(x);               # -- released: p ends
use(p);                  # -- compile error: p is used after the release
```

A pointer from `ptrof` on a resource **cannot be re-assigned**. It always
points at the same owner, so the compiler always knows what it shares.
Through an `ro` share, a re-assignment is a write, which it cannot do:

```hen
^%sint p = ptrof(x);                     # -- an rw share of x
^^%sint pp = ptrof(rsrc_share_ro(p));    # -- an ro share
show(pp^^);                              # -- fine: reads x
pp^ = ptrof(y);                          # -- compile error: an ro share cannot write
p = ptrof(y);                            # -- compile error: p cannot be re-assigned
```

To share `y`, take a new pointer.

`ptrof` on a variable that holds no resource is a compile error. A
procedure that makes a resource returns it, `%sint h = open_thing();`,
rather than filling in a variable.

### An owner that keeps a pointer

A pointer saved in the memory of an owner must stay valid as long as the
owner is there. So the owner depends on what the pointer points at, and is
released first:

```hen
type Node as struct { sint v; ^Node parent; };

proc child as (^Node p) %^Node {    # -- !(.from=p), filled in
    %^Node c = make(p^.v + 1);
    c^.parent = p;                  # -- p is kept in c
    return c;
}

main {
    %^Node a = make(1);
    %^Node c = child(a);
    mem.release(a);    # -- compile error: c still depends on a
}
```

A procedure can also save a pointer in something it was given. That is
`!(.kept_by)`, on the parameter that is saved; it names the parameters it is
saved in. Two owners made side by side do not end in a known order, so
neither may keep a pointer into the other:

```hen
proc link as (^Node c, ^Node p) { c^.parent = p; }    # -- p !(.kept_by=c), filled in

main {
    %^Node a = make(1);
    %^Node c = make(2);
    link(c, a);        # -- compile error: c keeps a pointer into a, another owner
}
```

| Context | On | Says |
|---------|----|------|
| `!(.from=p)` | the result | the **result** points into what `p` points at |
| `!(.kept_by=c)` | the parameter `p` | after the call, **`c`** points into what `p` points at |

Both are filled in from the body and checked against it. For a foreign
procedure they are written by hand, and so is the type of a procedure
pointer:

```hen
# import label "node_link": proc c_link as @(.callconv("C")) (Raw<^Node> c, Raw<^Node> p !(.kept_by=c));
type Link as proc<(^Node c, ^Node p !(.kept_by=c))>;
```

## The hidden cell

A resource, and a container that holds one, has a **hidden cell** just
before the value: its state, held or not. The compiler follows a local
owner while compiling and leaves the cell out; in heap memory, in a
struct and in a module variable it is always there. `sizeof` counts it.
See [Under the hood](high_level_types.md#under-the-hood).

## Resources at module level

A resource declared at the top of a module lives until the program ends,
and any procedure may change it. Its state is kept in the variable:

```hen
%sint port;

proc open as () { port = sopen(); }     # -- aborts if port already holds one
proc close as () { sclose(port); }      # -- aborts if port holds none

proc main as () {
    open();
    close();
}    # -- port still held here: a compile error, or an abort when known only while running
```

Where the compiler can tell, breaking a rule is a compile error. Marked
`.auto_rel`, with a `.rel_proc`, it is released when `main` ends. A library
has no `main`: what its module variables hold is for its users to release.

The module is the outermost scope, so a module resource can be shared
with every procedure below it.

A [`Raw`](high_level_types.md#raw-the-c-layout) resource at module level has
no cell to keep its state. The compiler follows it in `main` alone, and
wherever it cannot tell whether it is held, it reports an error.

## When memory runs out

If `mem.alloc` cannot give the memory asked for, the program
[aborts](error_handling.md#aborts). An [allocator](allocator.md) can
choose to return an error instead.

## Foreign procedures

A procedure from another compiler, brought in with
[`# import label`](compiler_instructions.md#import-label), works in the
layout C uses: every pointer and resource in its signature is written
with [`Raw`](high_level_types.md#raw-the-c-layout), as in an export. It can be
declared in two ways.

**With plain types**, as C sees it. Each crossing is then a command on the
Hen side:

| At the boundary | Written as |
|-----------------|------------|
| a resource comes from C | `%sint h = rsrc_acquire(c_open());` |
| C only reads it | `c_read(rsrc_share_ro(h));` |
| C changes it | `c_write(rsrc_share_rw(h));` |
| C releases it | `c_close(rsrc_release(h));` |
| C may or may not release it | `c_maybe(rsrc_share_rw_releasable(h));` |
| C keeps it | `c_keep(rsrc_leak(h));` |

A share given to a plain parameter of a foreign procedure passes the plain
number, and the owner keeps the resource. This is for foreign procedures
only: given to a plain parameter of a Hen procedure, it is a compile
error, since the procedure could keep the number
([losing information](memory_safety.md#losses-that-are-never-allowed)).
Sharing it that way is your promise about what C does: with an `ro`
share, that C does not change it; with an `rw` share, that C does not
release it. `rsrc_release` and `rsrc_leak` give back the plain number they
consume.

**With resource types**, saying what the procedure does with the
resource. `Raw<%sint>` is a plain number to C, and still a resource to the
compiler. The calls are then checked
like calls to any Hen procedure:

```hen
# import label "close": proc os_close as @(.callconv("C")) (Raw<%sint> fd) sint;    # -- releases fd

main {
    %sint h = sopen();
    os_close(h);    # -- h moves in, and is released
}
```

C gets what the declaration says, with no pointer added. An `ro` share
passes the value, a share of a `Raw<%^T>` passes that pointer, and an `rw`
share of anything else must show its pointer:

```hen
# import label "c_look": proc c_look as @(.callconv("C")) (@(.share_ro) Raw<%sint> fd);     # -- int
# import label "c_fill": proc c_fill as @(.callconv("C")) (@(.share_rw) Raw<%^void> buf);   # -- void *
# import label "c_swap": proc c_swap as @(.callconv("C")) (@(.share_rw) Raw<^%sint> fd);    # -- int *
# import label "c_bad": proc c_bad as @(.callconv("C")) (@(.share_rw) Raw<%sint> fd);       # -- compile error: write its pointer
```

The same holds for a Hen procedure made for C, one with
`@(.callconv("C"))` and a body. Write the procedure for Hen, and a wrapper
for C:

```hen
proc renew as (@(.share_rw) %sint fd) { sclose(fd); fd = sopen(); }

proc c_renew as @(.callconv("C")) (Raw<^%sint> fd) { renew(rsrc_share_rw(fd^)); }    # -- int *
```

The compiler cannot see into C, so the declaration is taken on trust: it
must say what the C code really does.

### When C may or may not release it

`rsrc_share_rw_releasable(x)` shares `x` with a procedure that may release
it. It passes the plain number, like a share. After the call, `x` is
**unknown**: it cannot be used until every path says what happened, with
`rsrc_release(x)` if it was released, or `rsrc_acquire(x)` if it is still
open. Leaving either out is a compile error.

```hen
# import label "ff": proc ff as @(.callconv("C")) (sint) sint;

main {
    %sint x = sopen();
    sint r = ff(rsrc_share_rw_releasable(x));    # -- x is unknown from here

    if r == 1 {
        rsrc_release(x);    # -- ff released it
    } else {
        rsrc_acquire(x);    # -- still open: x holds it again
        sclose(x);
    }
}
```

Which answer from `ff` means what is part of `ff`'s contract, which only
its documentation can tell.

:::{warning}
C can keep a pointer it was given, and use it after the owner releases it.
Hen cannot see into C, so this one risk stays with the C code.
:::

### Leaving the rules

Some C APIs do not fit the rules, such as one that takes a `T **` and may
replace the pointer. Call those through a small Hen procedure that keeps
the Hen-facing signature clean, and step out of tracking only inside it.

`rsrc_release` and `rsrc_leak` give back the plain number or pointer, and
`rsrc_acquire` takes it back in. In between, it is a plain value, checked
like C:

```hen
# import label "buf_resize": proc c_resize as @(.callconv("C")) (Raw<^^void> p, u064 n) s032;    # -- may replace *p

proc resize as (@(.share_rw) %^void buf, u064 n) &Error {
    Raw<^void> raw = rsrc_release(buf);   # -- out of tracking
    s032 r = c_resize(ptrof(raw), n);     # -- C may replace raw
    buf = rsrc_acquire(raw);              # -- back in: the share holds a resource again
    if r != 0 then return Error{r};
}
```

:::{important}
Step out of tracking only to call a foreign procedure, and only inside the
procedure that wraps it. Anywhere else, write the code within the rules:
that is what keeps the program, and its APIs, safe.
:::

## In C

High-level types never reach C. An exported signature is written with
`Raw` types, and is generated exactly as written:

```hen
proc foo as () %^void { ... }

proc bar as () Raw<%^void> {
    return Raw(foo());    # -- the C layout: a plain pointer; still tracked here
}

# export bar;
```

`Raw<%^void>` reaches C as a plain pointer, and `Raw<%sint>` as a plain
number. What C does with them is up to C: export a pair, one to open and
one to close, so that C has a clear rule to follow
([Working with C](foreign.md#exporting-to-c)).

:::{seealso}
- [Memory Safety](memory_safety.md) for the overview.
- [High-Level Types](high_level_types.md) for the hidden cell and `Raw`.
- [Allocators](allocator.md) for heap memory.
- [Working with C](foreign.md#resources-and-c) for examples of both ways
  to declare a C function.
:::
