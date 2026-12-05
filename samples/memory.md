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
if total(rsrc_borrow(a)) == 0 then return 1;    # -- compile error: a is still held
```

A [resource](../resources.md) still held at the end of its scope is a
compile error. Release it on every way out, or let the compiler do it:

```hen
@(.auto_rel) %^[64 u008] a = filled(7);
if total(rsrc_borrow(a)) == 0 then return 1;    # -- fine: mem.free(a) runs
```

`filled` says in its return type that `mem.free` releases the block, so
`.auto_rel` knows what to call. To give the block up on purpose instead,
`rsrc_leak(a)`.

### Use after free

```hen
mem.free(a);
total(rsrc_borrow(a));              # -- compile error: a was moved into free
```

Passing `a` to `mem.free` moves it, as passing any resource does, so `a`
is dead.

### Use after free, through a second name

```hen
%^[64 u008] b = rsrc_borrow(a);
mem.free(a);                       # -- a released: b ends
total(b);                          # -- compile error: b is used after a was released
```

A [borrow](../resources.md#borrowing-and-sharing) cannot outlive its owner,
and the compiler must prove it.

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
| Using freed memory through another name | not caught | compile error, with lifetimes | compile error: a borrow or share cannot be stored past its owner, or returned above it; `!(.from)` ties it, filled in by the compiler |
| Index past the end | not caught | runtime panic | compile error when known; otherwise an abort |
| Reading memory never set | not caught | compile error | zero by default; `void{_}` to opt out |
| Returning a pointer to a local | not caught (a warning at best) | compile error | compile error |
| Changing memory while others read it | not caught | compile error: many readers or one writer | compile error: many borrows or one share |
| Resizing while others look at it | not caught | compile error | compile error: only a share can replace, and no borrow exists meanwhile |
| Integer overflow, release build | undefined for signed | wraps | unchecked; `Number` checks it, `@(.wrpv) Number` wraps |
| Resource released on only some paths | not caught | allowed: a hidden flag decides at the end of the scope | allowed: the compiler keeps its state while running, as long as the procedure needs; by its end it must be certain, or the type is written as `Resource` |
| Handing a resource to C | by convention only | `unsafe` code | explicit: `rsrc_borrow`, `rsrc_share`, `rsrc_release` or `rsrc_leak` |

Both move by default, and both prove ownership while compiling. Both can
return a borrow made from a parameter. Rust ties them with lifetime
names, often left out; Hen with one context, `!(.from=list)`, naming the
parameter, filled in by the compiler when it can tell, and written when
it cannot.

Hen is stricter in one way: Rust releases a value silently when its owner
goes out of scope, while Hen makes every release visible, either written
out or asked for with `.auto_rel`. Where a resource is released on only
some paths, both keep a flag while the program runs. Rust decides with it
at the end of the scope, silently; Hen requires the state to be certain
again by the end of the procedure, or the type written as `Resource`.

Both lend the same way: many readers, or one writer. Rust's `&T` is Hen's
`rsrc_borrow`, and Rust's `&mut T` is Hen's `rsrc_share`. A
[pointer to a resource](../resources.md#a-pointer-to-a-resource-ptrof),
from `ptrof`, is a share; from a share, it is a borrow. Write access goes
one level down from the owner, where Rust lets it go any number.

:::{admonition} Not covered yet
:class: todo

- Threads: two threads using one resource.
- Resizing heap memory, which belongs to the allocator design.
- A struct whose resource members are released by the struct itself.
:::
