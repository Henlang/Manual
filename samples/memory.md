# Memory Management

Hen does not collect garbage, and memory is released by the program, as in
C. The difference is that the compiler tracks who owns each block, and
refuses to build a program that gets it wrong.

The C program below compiles without a warning, and has four bugs. The Hen
program does the same work, correctly. The sections after it show what
happens when each C bug is written in Hen.

::::{tab-set}

:::{tab-item} Hen
```{literalinclude} src/memory.hen
:language: hen
```
:::

:::{tab-item} C
```{literalinclude} src/memory.c
:language: c
```
:::

::::

## The C bugs, written in Hen

### Leak: an early return

```hen
%^[64 u008] a = filled(7);
if total(rsrc_share_ro(a)) == 0 then return 1;    # -- compile error: a is still held
```

A [resource](../resources.md) still held at the end of its scope is a
compile error. Release it on every way out, or let the compiler do it:

```hen
@(.auto_rel) %^[64 u008] a = filled(7);
if total(rsrc_share_ro(a)) == 0 then return 1;    # -- fine: mem.free(a) runs
```

`filled` says in its return type that `mem.free` releases the block, so
`.auto_rel` knows what to call. To give the block up on purpose instead,
`rsrc_leak(a)`.

### Use after free

```hen
mem.free(a);
total(rsrc_share_ro(a));              # -- compile error: a was moved into free
```

Passing `a` to `mem.free` moves it, as passing any resource does, so `a`
is dead.

### Use after free, through a second name

```hen
%^[64 u008] b = rsrc_share_ro(a);
mem.free(a);                       # -- a released: b ends
total(b);                          # -- compile error: b is used after a was released
```

A [share](../resources.md#sharing) cannot outlive its owner. The
compiler proves it where it can see it, and checks it while running
where it cannot.

### Double free

```hen
mem.free(a);
mem.free(b);                       # -- compile error: b cannot release
```

Only the owner can release, and only once.

### One past the end

```hen
u008 last = a^[64];                # -- compile error: the block has 64 bytes
```

The length is part of the type. With an index only known while running, the
check happens then, and a bad index [aborts](../error_handling.md#aborts).

## C, Rust and Hen

| Bug | C | Rust | Hen |
|-----|---|------|-----|
| Leak | not caught | released automatically when the owner goes out of scope | compile error, unless released, `.auto_rel` or `rsrc_leak` |
| Use after free | not caught | compile error | compile error |
| Double free | not caught | compile error | compile error |
| Using freed memory through another name | not caught | compile error, with lifetimes | compile error: a share never reaches above its owner, in scope or in ownership; `!(.from)` ties a returned one, filled in by the compiler; an abort where only the running program can tell |
| Index past the end | not caught | runtime panic | compile error when known; otherwise an abort |
| Reading memory never set | not caught | compile error | zero by default; `void{_}` to opt out |
| Returning a pointer to a local | not caught (a warning at best) | compile error | compile error |
| Changing memory while others read it | not caught | compile error: many readers or one writer | allowed in one thread: shares are aliases; a copy an alias may have made stale is a compile error, unless `@(.snap)` |
| Resizing while others look at it | not caught | compile error | allowed: other shares follow the new block; one past its new end aborts; inside a `for` over it, a compile error |
| Integer overflow, release build | undefined for signed | wraps | checked, unless the optimizer proves it is not needed; `@(.wrpv)(m + n)` wraps |
| Resource released on only some paths | not caught | allowed: a hidden flag decides at the end of the scope | allowed: the hidden cell keeps its state; by the end of its scope it must be certain |
| Handing a resource to C | by convention only | `unsafe` code | explicit: `rsrc_share_ro`, `rsrc_share_rw`, `rsrc_release` or `rsrc_leak`; exports in `Raw` types |

Both move by default, and both prove ownership while compiling. Both can
return a reference made from a parameter. Rust ties them with lifetime
names, often left out; Hen with one context, `!(.from=list)`, naming the
parameter, filled in by the compiler when it can tell, and written when
it cannot.

Hen is stricter in one way: Rust releases a value silently when its owner
goes out of scope, while Hen makes every release visible, either written
out or asked for with `.auto_rel`. Where a resource is released on only
some paths, both keep a flag while the program runs. Rust decides with it
at the end of the scope, silently; Hen requires the state to be certain
by the end of the scope.

They differ most in sharing. Rust allows many readers, or one writer.
Hen, in one thread, allows any number of `rw` and `ro` shares at once:
the program runs one step at a time, so they never write at the same
moment. They are aliases, and what the compiler checks instead is a value
copied through one and changed through another before it is used. Rust's
`&T` is closest to Hen's `rsrc_share_ro`, and `&mut T` to
`rsrc_share_rw`. Where Rust needs `Rc`, `Weak` or `RefCell` for parent
links and graphs, Hen uses shares stored below their owner.

:::{admonition} Not covered yet
:class: todo

- Threads: two threads using one resource. Interrupts are covered.
- Resizing heap memory, which belongs to the allocator design.
- A struct whose resource members are released by the struct itself.
:::
