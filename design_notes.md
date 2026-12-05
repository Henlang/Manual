# Design Notes

Hen is still being designed. This page holds what is **not** settled yet:
recommendations waiting for a yes or no, proposals, and open questions.
Settled decisions live in the pages themselves.

:::{note}
This page was cleaned up on 2 December 2026. Everything settled was taken
out, answered questions were removed, and the open questions were
numbered again from 1. The [Changes](#changes) table keeps earlier
spellings.

**Recommended** means the manual already documents it, but it is not final
until confirmed. **Proposed** means it is an idea, not yet in the manual.
**Open** means there is no recommendation yet.
:::

## Waiting for a decision

### A better name than `.reduce`

**Status:** Recommended: **`.lossy`**

| Name | Says |
|------|------|
| `.reduce` | something gets smaller, but not what |
| `.lossy` | information is lost; the word readers know from "lossy compression" |
| `.narrow` | C++'s word, but it is about numbers only, not pointers |
| `.drop` | short, but drop what? |
| `.trunc` | numbers only, and only one way of losing |

`.lossy` says exactly what the cast does, and is as short as `.reduce`.
The manual uses `.reduce` until this is confirmed.

### Number rules: how Zig and Rust compare

**Status:** Recommended (the manual is not changed yet)

| Decision | Hen now | Zig | Rust |
|----------|---------|-----|------|
| `u032 + s032` | `s032`, checked in debug | compile error: no type holds both | compile error: no mixing at all |
| `u016 + s032` | `s032` | `i32`: it holds every `u16` | compile error |
| `u032 + s016` | `s032`, size before sign | compile error | compile error |
| smaller to larger | automatic | automatic, when no value is lost | `From`, or `as` |
| larger to smaller | `cast`, checked in debug | `@intCast` checked; `@truncate` drops bits on purpose | `as` drops bits silently; `try_from` checks |
| overflow, debug | abort | abort | abort |
| overflow, release | unchecked (open) | undefined in ReleaseFast; abort in ReleaseSafe | wraps: defined |
| wrapping on purpose | `@(.wrap) Number<u032>` | `+%` | `wrapping_add` |
| saturating | none | `+\|` | `saturating_add` |
| division | toward zero | signed needs `@divTrunc` or `@divFloor` | toward zero |
| divide by zero, compiler can see | compile error | compile error | compile error |
| divide by zero, release | unchecked | undefined in ReleaseFast | always aborts |
| integer to `bool` | non-zero is `true` | `@intFromBool` one way only | none: compare instead |
| literal `5` | signed integer | `comptime_int`: fits any type | inferred, `i32` if nothing says |

**Recommendations for Hen:**

1. **Mix signed and unsigned only when nothing can be lost** (Zig's rule).
   `u016 + s032` is `s032`, because every `u016` fits. `u032 + s032` and
   `u032 + s016` are compile errors, and need a `cast`.
2. **Say that release builds wrap** on overflow, as Rust does. C leaves
   signed overflow undefined, and compilers optimise on that. `Number<T>`
   already checks in every build for those who want it.
3. **Check division by zero in release too**, as Rust does. The check is
   one compare next to a division, which is far slower.
4. **Keep `cast` checked, and let `@(.reduce) cast` drop bits on
   purpose.** That is Zig's `@intCast` and `@truncate`.
5. **Integers to `bool`:** allow them in a condition (`if count`), but not
   in an assignment (`bool b = 2;`).
6. **Consider saturating arithmetic**, such as `@(.saturate) Number<T>`.
   Sensor and audio code uses it a lot.

### The command file

**Status:** Recommended: `hen @build.txt`

A file of options given with `@` is what GCC, Clang and MSVC call a
response file, so C programmers already know it. The manual shows one
option per line. **Open:** can it hold comments (`# --`)?

### An integer as an array of bytes

**Status:** Recommended: **yes**. The manual does not show it yet.

`@(.LEnd) [s008]({s032(50)});` treats an integer as an array, in the order
given. It is the number version of `0c`: same attribute, same meaning.
Rust has `50i32.to_le_bytes()`, Zig `std.mem.writeInt`.

```hen
@(.LEnd) [s008]({s032(50)});    # -- {50, 0, 0, 0}
@(.BEnd) [s008]({s032(50)});    # -- {0, 0, 0, 50}
```

To settle:

- **The other way round:** `@(.LEnd) [s032]({s008(50), 0, 0, 0})`, so that
  bytes read from a file become a number.
- **Without an attribute:** big endian, as for `0c`?
- **Only literals, or any value?** Any value costs nothing, since the order
  is stated by the attribute.

### asm.BEnd() and asm.LEnd()

**Status:** Proposed (your suggestion)

Convert between this platform's order and the named one, as C's
`htobe32` and Linux's `cpu_to_le32` do. On a machine that already uses that
order, it does nothing.

```hen
u032 size = asm.LEnd(raw_size);    # -- raw_size came from a file stored little endian
u016 len = asm.BEnd(length);       # -- ready to send: network order is big endian
```

### The enum match procedure is pure

**Status:** Recommended: check duplicates with it

The match procedure is `@(.pure)`, so the compiler can run it on every pair
of values and reject an enum with two equal values. Struct enums then get
the same "no value twice" rule as integer ones.

### Nested procedures

**Status:** Recommended

**No capture.** A nested procedure cannot use the variables of the
procedure around it; pass them as parameters. Capturing needs a hidden
context pointer, which breaks the rule that every procedure is a plain
pointer. Constants (`as`) can be used, as at module level.

### Endless loops and calls

**Status:** Recommended: warnings

The compiler checks every call chain, and every `loop` and `goto`, for
ones that can never end by mistake. A **warning**, since the compiler can
only be sure in simple cases. Not reported: `loop {}` with no condition,
and anything inside an `@(.noreturn)` procedure.

### Testing names: is

**Status:** Done, with points to confirm

- **Extended by the manual (confirm):** `struct`, `union`, `enum`, `proc`
  and `label` as kinds.
- **Open:** on a [tagged union](union.md#tagged-by-default), does
  `typeof(x)` give the union type (known while compiling) or the member it
  holds now (the runtime tag)? `which typeof(x) when is sint` only makes
  sense with the second, so the two may need different spellings.

### The code instruction

**Status:** Waiting for your redesign. Settled so far: the code is always
a code string, one line between single backticks, several between three.

- **Under discussion:** what `# code` is: logic run while compiling that
  resolves to a code string, which is then inserted; whether `set` is used
  inside it; and whether it merges with `# run`. Recommended: worked out
  while compiling, the code string inserted, no `set`, kept apart from
  `# run`.
- **Which pass.** Generated code can declare names that later code and
  `x is _` tests depend on. Recommended: resolved top to bottom, while
  names are resolved, so `x is _` sees only what is above it.
- **Checking the dropped code.** Recommended: parse every branch, type
  check only the chosen one, since platform code often names things that
  do not exist here.
- **Partial code.** A code string such as `` `+` `` cannot be checked
  alone. Recommended: whole tokens only, so a code string never opens a
  block or a string it does not close.

### Compiler instructions end with a semicolon

**Status:** Recommended. Every instruction ends with `;`, except comments.
`# code` spans lines, so the end of the line cannot be the rule.

### Naming a procedure with as

**Status:** Recommended: keep `as`. `proc foo as () {}` follows the same
`as` rule as every other constant, leaves `proc handler = foo;` for a
procedure variable, and cannot be misread as a call.

### The pipe operator

**Status:** Open. Pipe with `|`, as now, or `|>` with parentheses on the
last call: `4 |> double |> add25 |> sum(7)`? C readers see `|` as *or*.

### Error handling

**Status:** Recommended: keep `code` in `Error`. Errors passed up are cast
down to `Error`, and an empty one would say nothing at the top. C and
hardware speak in codes too.

### which and when

**Status:** Recommended: `set` is a keyword, not `# set`. Also: a
value-giving `which` with no `else` that cannot cover every value should
be a compile error, not an abort.

### Operators

**Status:** Recommended: symbols for the everyday bit operations (`&`,
`|`, `<<`, `>>`), with the `asm` module for the rest. Drivers set and test
bits on almost every line.

The remainder stays in the `math` module: `%` now marks a
[resource](resources.md), so it cannot also be an operator.

### Naming the direct attribute

**Status:** Recommended: `.nocopy` in place of `.direct`. What changes is
that the string is not copied to the stack.

### Smaller recommendations

- **Templates:** placeholders with a default come last.
- **`varg` and `Varg`:** `varg` exactly C's `va_list`; a high-level `Varg`
  with the count and the types.
- **Pointers that pass a reference:** only `Pointer<T>` shares one cell
  between copies; `^T` stays a plain address.
- **Invalid casts:** say which ones are compile errors and which abort.
- **Casts (confirm):** narrowing is checked in debug builds, as for
  overflow; an integer turned into a pointer needs `@(.trust)`.
- **Loops (to consider):** `@(.once)` on `loop` could become a named part,
  `loop .once x < 20 { }`, like `.init`, `.cond` and `.next`.
- **Not planned yet:** inline assembly and inline C.

**Before writing the compiler:** write the grammar down (EBNF or similar).
It shows the ambiguities that prose hides, such as `<` and `>>` in
templates (question 50) and where a `which` ends.

## Proposals

### Allocators: the base allocator

**Status:** On hold until [`# macro allocator`](allocator.md) is designed.
These are ideas to draw on then.

**Handlers: the jobs.**

| Job | Required | Called when | Signature |
|-----|----------|-------------|-----------|
| `alloc` | yes | memory is asked for | `(u064 size, u064 align) ^void &Error` |
| `free` | yes | memory is given back | `(^void)` |
| `resize` | no | memory grows or shrinks | `(^void, u064 size) ^void &Error` |
| `get` | no | an element is read | `(^void, u064 index)`, returning the element |
| `set` | no | an element is written | `(^void, u064 index, value)` |

`get` and `set` optional, and cheap when absent: otherwise every `a[i]`
becomes a call.

**Events: what can happen.**

| Event | Happens when | Sensible default |
|-------|--------------|------------------|
| `overflow` | an index past the end | abort |
| `underflow` | an index before the start | abort |
| `out_of_memory` | `alloc` fails | abort |
| `scope_exit` | the holder leaves scope | nothing |

Double frees, use after free and leaks are no longer events: the
[resource](resources.md) rules make them compile errors, or aborts for a
`Resource`.

**Actions:** a procedure call such as `extend()`, which fixes the problem
and the access is tried once more; `abort`; `ignore`; `free`.

**Using one:** explicitly, `heap.alloc<sint>(100)`, or attached,
`@(.allocator=heap) [? sint] list;`. Either way, the resource remembers
its allocator, so freeing it with another is a compile error.

| Allocator | Outline |
|-----------|---------|
| `HeapAllocator` | `alloc`, `free`, `resize` from the `memory` module |
| `StackAllocator` | a fixed block on the stack, freed in reverse order; not a resource |
| `HeapArenaAllocator` | big heap blocks; `free` does nothing; all freed at once |

## Open questions

### Pointers and constants

1. **`as` while the program runs.** `^sint f as alloc();` takes its value
   at runtime. Is `sint n as read_sensor();` allowed the same way?
### Compiler and literals

2. **Comparing with `0c`.** `0c"A" == 65` compares a `d008` with a number.
   Can `data` be compared with numbers anywhere, or only through `0c`?
3. **Feature names.** A feature is requested as `USE_R080_TYPE` and tested
   as `HAS_R064_TYPE`. Is the `USE_` / `HAS_` pairing the rule for every
   feature?
4. **`bool` default.** The example configuration lists `sint`, `uint`,
   `real` and `data`. What does `bool` map to by default?
5. **Numbers in `\c[ ]`.** Is each number in `\c[0xffeedd]` a code point,
   or raw UTF-8 bytes?
6. **`# import data "Hello World";`** How is the embedded string reached
   afterwards? The example gives it no name.

### Arrays

7. **A unit into a longer array.** `x = 44;` is shown for a one-element
   array. Is it an error for `[10 sint]`, or does it set every element?
8. **`Array` back to `[sint]`.** A static array converts to `Array`
    automatically. Does an `Array` convert back automatically, and what is
    checked?
9. **An element of an array of arrays.** `y[2][5]`?
10. **`ptrof` on a string at module level.** Inside a procedure the
    temporary is on the stack. At the top of a module, is it in storage?
11. **A short copy found while the program runs.** When an array's length
    is only known at runtime, is copying it into a shorter array an abort?

### Control flow and loops

12. **Scope of an `if` block.** A block has its own scope and can shadow
    outer variables. Should shadowing be allowed at all?
13. **`else then`.** Is `then` required after `else` in the single
    statement form, or optional?
14. **`..=` with a custom step.** When the step skips over the end, does
    the range stop below it, or at the first value past it?
15. **The variable's type in a `for`.** `for s -> b008 i` goes over a
    `[data]` with a `b008`. Must the sizes match? Is `i` a copy, or does
    writing to it change the array?
16. **A `for` variable afterwards.** After `for n..m -> c`, does `c` hold
    the last value, or one past it?
17. **A missing `;` before `}`.** Can the last statement in braces leave it
    out?

### Procedures

18. **Constants in seal and pure procedures.** Can they read a module-level
    constant such as `var MAX as 100;`?
19. **Coroutine parameters.** Are they read on the first call only, or on
    every call?
20. **Seal coroutines.** Can a coroutine be `@(.seal)`?
21. **`try other()` on a value.** For a call that returns a `sint`, must
    the procedure after `try` return a `sint` too?
22. **An empty procedure pointer.** What happens when `proc x;` is called
    before it is given a procedure: a compile error where the compiler can
    tell, an abort otherwise?
### Types

23. **Clashing inherited members.** When two inherited structs have a
    member with the same name, is that an error?
24. **The base type shortcut with unions and templates.**
    `type U as SomeUnion { }` or `type B as Box<sint> { }`?
25. **Too few values for a struct.** Do the members not given become
    zero, as with arrays?
26. **Types in destructuring.** Can the type be left out:
    `var { x; y } = foo();`?
27. **What the enum match procedure is for.** Is it used to compare a
    value against the enum's values in `which` and `when`?
28. **Writing through a guarded `Pointer`.** When a `Pointer` wraps a
    read-only pointer and the program writes through it, is that an
    `Error`, or an abort?
29. **Struct members through a pointer.** `pb^.name`, or may `pb.name`
    follow one level by itself, as in Go and Zig? Declaring `^Book pb^`
    already gives `pb.name`.
30. **Indexing through a pointer to an array.** `pa^[2]`, or `pa[2]` as
    in C?
31. **Automatic dereference on a struct member.** A member declared
    `^sint count^;` cannot be pointed elsewhere, so when is it given its
    address: only when the struct is created?

### From the stress test

Found by the [stress test](samples/stress.md), which has the code for
each. Item numbers are the finding numbers plus 31.

#### Pointers

32. **`ptr_offset` past the end, or misaligned (F1).** Proposed: a compile
    error on a known length, and the result keeps the remaining length; a
    misaligned offset is a compile error unless the result is `^[d008]`.
33. **Null from C (F2).** How is a pointer that comes from C tested, as
    after `realloc`?
34. **Settled (F3).** A pointer the compiler cannot prove was set cannot be
    used; an empty one is a `Resource` or a `Pointer`.
35. **Settled (F4).** A returned pointer lives no longer than what it came
    from: read from the callee, or from `@(.from=x)`.
36. **Settled (F5).** Pointer to integer needs `@(.reduce)`, and is a
    compile error for read-only memory or a resource.
37. **Settled (F6).** A pointer to a local cannot be yielded, as it cannot
    be returned.

#### Owning resources

38. **The loop rule (F7).** "Moving a resource declared outside a loop is a
    compile error" rejects a resource moved and filled again in the same
    pass. Proposed: the same state at the end of each pass as at the
    start, proven while compiling.
39. **Choosing between two resources (F8).** `if fast then a else b` needs
    each branch to release the other. Fine, or a shorter form?
40. **Grammar: `>>` (F9).** In `Resource<Pointer<sint>>`, read `>>` as two
    closing brackets inside template brackets, as C++ does since 2011?
41. **Settled (F10).** A cast of a resource moves it; never a plain number;
    dropping a member that holds a resource is a compile error.
42. **Settled (F11).** A `defer` is checked as if written at each exit.
43. **Settled (F12).** `.auto_rel` takes only a `.rel_proc` that cannot
    return an error; a release that can fail is called by hand.
44. **Settled (F13).** `<type T as not Resource>`: the error shows at the
    call.

#### Lending

45. **Settled (F14).** The auto-cast to a plain number is for foreign
    procedures only.
46. **Settled (F15).** Arguments are worked out before the call.
47. **Settled (F16).** A result made from something lent depends on its
    owner: read from the procedure's body, or from `@(.from=m)`.
48. **Settled (F17).** A `for` over a resource freezes the owner for the
    loop.
49. **Settled (F18).** `ptrof` on a borrow or a share is a compile error.
50. **Settled (F19).** `.borrow` and `.share` do not make a signature
    different.

#### Containers

51. **Pointers to packed members (F20).** A compile error, as for a bit
    field, or the pointer keeps the struct's alignment?
52. **`.rel_proc` on a struct type (F21).** `.auto_rel` is how a struct
    cleans up, but `.rel_proc` goes on every variable. Allow it on the
    type declaration?
53. **Lending one member (F22).** Does it freeze only that member?
    Proposed: yes, while compiling.
54. **The `for` rule and members (F23).** Does releasing `a[i].fd` in a
    `for` over every index count? Proposed: yes.
55. **A pointer to part of a resource (F24).** Proposed: a share of the
    whole container.
56. **Settled (F25).** A struct cannot hold a pointer into itself.
57. **Settled (F26).** A member can move out, leaving the container partly
    moved; it must be filled again before the container is used, moved,
    lent or released, and through a share before the procedure returns.
58. **Settled (F27).** `rsrc_swap(a[i], a[j])`, which always leaves both
    full.
59. **Settled (F28).** Freeing a container that still holds a resource is a
    compile error; an abort for a `Resource`.
60. **Settled (F29).** The union ban covers implicit resources, at any
    level.

#### Data structures

61. **Vectors of resources (F30).** "The first `used` elements are full",
    followed while compiling, a built-in vector, or `Resource` per
    element?
62. **A pointer into heap memory that owns nothing (F31).** Parent links
    and doubly linked lists. Add an unchecked pointer, a checked handle,
    or keep indexes?
63. **`Resource<^T>` at no cost (F32).** Keep its state in the pointer, null
    for released, as Rust does for `Option<Box<T>>`?

### Automations

64. **Procedure automations and kinds.** Can the procedures behind one
    name be of different kinds, one `@(.pure)` and one regular?

### Allocators

65. **`# macro allocator`.** What goes inside it, and how a new allocator
    reuses a built-in one.
66. **`# .event overflow # error;`** A compile error when the compiler can
    see the overflow, or an abort while the program runs?
67. **Attaching a variable to an allocator.** `@(.allocator=heap)`, or
    another spelling?
68. **Allocator events in release builds.** Always run, since they are
    behaviour the programmer asked for?

### Foreign procedures

69. **Exporting a template.** C has no templates. One exported label for
    each type it is used with? With `as`, the name could be given:
    `# export label twice<sint> as twice_sint;`.
70. **Exporting a coroutine.** Allowed, with its state hidden in a
    generated struct, or a compile error?

## Changes

Earlier spellings, kept here so the manual pages can describe only the
current language.

| Was | Now |
|-----|-----|
| `none`, then `void(_)` | `void{_}` |
| `Pos(d)`, `s016(20)`, `Error({FAILURE})` | initializers: `Pos{d}`, `s016{20}`, `Error{FAILURE}` |
| `def`, `isdef x` | `x is _` |
| `begin`, `end` | braces |
| `errn` | `Error` |
| `!` for `not` | `not` only (final); `!` is free, and only `!=` uses it |
| `rsrc` type, `.rsrcprof`, `.track`, `.rsrc(...)`, `.free` | `%T`, `Resource<T>`, `.rel_proc`, `.auto_rel` |
| the mandatory resource layer, `Raw` | nothing is added unless written: `Resource<T>` |
| `# resource x released;` | `rsrc_release(x);` |
| `@(.leak)`, `# .leak` | `rsrc_leak(x);` |
| `.take`, `.maybe_rel`; passing lends by default | passing moves by default |
| `ptr_borrow`, and earlier meanings of `rsrc_borrow` and `rsrc_share` | `rsrc_borrow`: any number, read only; `rsrc_share`: one, can write and replace |
| `@(.reduce) cast` on a resource | `rsrc_leak` or `rsrc_release` first |
| `rsrc_release` giving nothing back | gives back the plain number |
| foreign procedures with plain types only; "C may release" through `Resource` | plain or Hen types; `rsrc_share_releasable` |
| `!(.out)`, out-parameters for resources | a procedure returns the resource |
| `@(.wrap) u008`, `Integer<T>` | `@(.wrap) Number<u008>` |
| `macro foo();` | `# run foo();` |
| `macro if`, `# run if`, `# import if` | `# code` |
| `# code c { ... }`, `# code c then ...` | `` # code c `...`; `` |
| `# include` | `# import` |
| `# import file data` | `# import binary` |
| `# redefine` | `--redefine` on the command line, type defaults only |
| `0..20 of (.step=2)` | `@(.step=2) 0..20` |
| `loop sint x 'x < 20' x++ { }` | named parts: `.init`, `.cond`, `.next` |
| `__varg` | `varg` |
| automatic dereference by default, `p:`, `ptrval`, `:=`, `:as` | `p^`; automatic only when declared `^sint p^` |
| `offset` | `ptr_offset`, always a pointer, counting in elements |
| `.type="bitcasting"`, `.from="data"` | `@(.bits)`, `.from=d032` |
| struct mapping without an attribute | `@(.map) cast` |
| `# automation`, "Automations", "interface" | `# macro object`, "Macro Automations", "interface automation" |
| `SELF` | `self`, a keyword |
| `# macro proc bar # .call {bar1, bar2};` | `# macro procedure bar { bar1, bar2 };` |
| `# .own <resource> { }` in `# .quit` | release or `rsrc_leak` each member directly |
| `# .copy ( ) { }`, `# .move;` | none: an automation with resources moves |
| `# .method add(c);` (alias) | `# .method proc add as () { }`; a plain call inside an automation always goes outside; `Coloring.add()` for its own |
| `# .operator` in object automations | none: use procedures, such as `vec_add(a, b)` |
| `# inherit` and `@(.override)` on object automations | removed: reuse by holding a member; `# inherit` is for structs only |
| allocators inheriting a built-in allocator | `# macro allocator` (work in progress) |
| `Object`, `ObjectPtr` | `Anything` |
| parameter automation | scrapped |
| `# macro object`, `# .init`, `# .quit`, `# .method`, `# .field`, `self` | scrapped: structs and procedures; `.auto_rel` and `defer` for cleanup; privacy by module |
| `# macro interface` | scrapped: a [table of procedures](procedure.md#tables-of-procedures) |
| `Anything`, type ids, `--project` | scrapped: [tagged unions](union.md#tagged-by-default) |
| "Macro Automations" page | Procedure Automations |
| `macro.md`, `void.md`, `range.md`, `complex_types.md` pages | Compile-Time Code, Primitive Types, Loops and Ranges, Structs |
