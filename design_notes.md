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
option per line. Question 3 asks about comments in it.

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

### Coroutine state

**Status:** Open. What happens when two threads call the same global
coroutine? Threads are out of scope for now; the simplest answer is the
rule for any global variable, once there is one.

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
templates (question 53) and where a `which` ends.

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
2. **`.reduce` or `.lossy`?** See [A better name](#a-better-name-than-reduce).

### Compiler and literals

3. **The command file.** `hen @build.txt`, one option per line, as
   proposed? Can it hold comments (`# --`)?
4. **Comparing with `0c`.** `0c"A" == 65` compares a `d008` with a number.
   Can `data` be compared with numbers anywhere, or only through `0c`?
5. **Feature names.** A feature is requested as `USE_R080_TYPE` and tested
   as `HAS_R064_TYPE`. Is the `USE_` / `HAS_` pairing the rule for every
   feature?
6. **`bool` default.** The example configuration lists `sint`, `uint`,
   `real` and `data`. What does `bool` map to by default?
7. **Numbers in `\c[ ]`.** Is each number in `\c[0xffeedd]` a code point,
   or raw UTF-8 bytes?
8. **`# import data "Hello World";`** How is the embedded string reached
   afterwards? The example gives it no name.

### Arrays

9. **A unit into a longer array.** `x = 44;` is shown for a one-element
   array. Is it an error for `[10 sint]`, or does it set every element?
10. **`Array` back to `[sint]`.** A static array converts to `Array`
    automatically. Does an `Array` convert back automatically, and what is
    checked?
11. **An element of an array of arrays.** `y[2][5]`?
12. **`ptrof` on a string at module level.** Inside a procedure the
    temporary is on the stack. At the top of a module, is it in storage?
13. **A short copy found while the program runs.** When an array's length
    is only known at runtime, is copying it into a shorter array an abort?

### Control flow and loops

14. **Scope of an `if` block.** A block has its own scope and can shadow
    outer variables. Should shadowing be allowed at all?
15. **`else then`.** Is `then` required after `else` in the single
    statement form, or optional?
16. **`..=` with a custom step.** When the step skips over the end, does
    the range stop below it, or at the first value past it?
17. **The variable's type in a `for`.** `for s -> b008 i` goes over a
    `[data]` with a `b008`. Must the sizes match? Is `i` a copy, or does
    writing to it change the array?
18. **A `for` variable afterwards.** After `for n..m -> c`, does `c` hold
    the last value, or one past it?
19. **A missing `;` before `}`.** Can the last statement in braces leave it
    out?

### Procedures

20. **Constants in seal and pure procedures.** Can they read a module-level
    constant such as `var MAX as 100;`?
21. **Coroutine parameters.** Are they read on the first call only, or on
    every call?
22. **Seal coroutines.** Can a coroutine be `@(.seal)`?
23. **`try other()` on a value.** For a call that returns a `sint`, must
    the procedure after `try` return a `sint` too?
24. **An empty procedure pointer.** What happens when `proc x;` is called
    before it is given a procedure: a compile error where the compiler can
    tell, an abort otherwise?
25. **Overflow in release builds.** Wrap, as recommended in
    [Number rules](#number-rules-how-zig-and-rust-compare)?

### Types

26. **Clashing inherited members.** When two inherited structs have a
    member with the same name, is that an error?
27. **The base type shortcut with unions and templates.**
    `type U as SomeUnion { }` or `type B as Box<sint> { }`?
28. **Too few values for a struct.** Do the members not given become
    zero, as with arrays?
29. **Types in destructuring.** Can the type be left out:
    `var { x; y } = foo();`?
30. **What the enum match procedure is for.** Is it used to compare a
    value against the enum's values in `which` and `when`?
31. **Writing through a guarded `Pointer`.** When a `Pointer` wraps a
    read-only pointer and the program writes through it, is that an
    `Error`, or an abort?
32. **Struct members through a pointer.** `pb^.name`, or may `pb.name`
    follow one level by itself, as in Go and Zig? Declaring `^Book pb^`
    already gives `pb.name`.
33. **Indexing through a pointer to an array.** `pa^[2]`, or `pa[2]` as
    in C?
34. **Automatic dereference on a struct member.** A member declared
    `^sint count^;` cannot be pointed elsewhere, so when is it given its
    address: only when the struct is created?

### Resources and automations, from the stress test

Found by the [stress test](samples/stress.md), which has the code for each.
**Holes** first: the rules as written let a bug through.

35. **Hole: the auto-cast to a plain number (F1).** A borrow or share
    given to a plain parameter passes the plain number. For a Hen
    procedure, that lets it keep the number and use it after the owner
    releases it. Recommended: the auto-cast applies to foreign procedures
    only.
36. **Hole: resources that depend on others (F6).** Nothing ties a lock to
    its mutex, or an iterator to its list: the one it depends on can be
    released first. A way to say "this one must be released before that
    one, which cannot move meanwhile"?
37. **Hole: a struct pointing into itself (F7).** A copy or a move leaves
    the pointer aimed at the old place. Forbid it, or make such a struct
    move only?
38. **Moving out of a struct member, or out through a share (F2).** Needed
    for linked lists (Rust's `mem::replace`). Proposed: allowed, leaving
    the container partly moved; it must be filled again before the
    container is used, moved or released.
39. **Releasing a container that still holds a resource (F3).** A compile
    error, or an abort for a `Resource`?
40. **The loop rule (F4).** "Moving a resource declared outside a loop is a
    compile error" rejects a resource moved and filled again in the same
    pass. Today: `Resource: x;` in the body, checked while running.
    Proposed: the same state at the end of each pass as at the start,
    proven while compiling, at no cost.
41. **A pointer into heap memory that owns nothing (F5).** Without one,
    parent links and doubly linked lists cannot be written; arrays with
    indexes work today. Add an unchecked pointer, a checked handle in the
    style of a generational index, or keep indexes as the answer?
42. **`defer` and moves (F8).** Does a deferred release count as the
    release at the end of the scope, so moving the resource after it is a
    compile error? Or is `defer` on a resource not allowed?
43. **Two errors at once (F9).** An `.auto_rel` release returns an error
    while the procedure is already returning one. Which leaves?
44. **A borrow and a share in one call (F10).**
    `push(rsrc_share(v), len(rsrc_borrow(v)))`. Proposed: arguments are
    worked out first, so the borrow has ended when the share begins.
45. **`for` over a resource (F11).** Does it borrow it for the whole loop?
    Proposed: yes, which stops iterator invalidation.
46. **An array of automations with a `# .init` (F12).**
    `[4 Buffer] pool = {(64), (64), (64), (64)};`, a `for` that fills each
    element once, or both?
47. **Unions and implicit resources (F13).** The ban on resources in unions
    reaches structs that hold one, through every level. Confirm.
48. **Swapping two elements by runtime index (F14).** A built-in
    `rsrc_swap(a[i], a[j])`, which always leaves both full?
49. **Templates given a resource (F15).** The error shows only when the
    template is used. A way to say "T cannot be a resource"?
50. **Signatures and `.borrow` / `.share` (F16).** In a procedure
    automation, do they make two `%sint` parameters different?
51. **Null (F17).** Hen has no null. How is a C pointer tested, and how is
    an empty link written?
52. **`Resource<^T>` at no cost (F18).** Keep its state in the pointer, null
    for released, as Rust does for `Option<Box<T>>`?
53. **Grammar: `>>` (L1).** In `Resource<Pointer<sint>>`, read `>>` as two
    closing brackets inside template brackets, as C++ does since 2011?
54. **Grammar: `Coloring{(0.5)}` (L2).** Reads the same as a struct
    initializer starting with a value in brackets, until the type is
    known. Fine for the compiler; tools that only read the text cannot
    tell them apart.
55. **Grammar: a borrow or share as a member (L3).** No way to write one.
    Needed, for example, by a lock guard that holds its mutex.

### Automations

56. **Public and private members with the same name.** Is a public `r` its
    own value, or a way to reach a private `c.r`?
57. **Procedure automations and kinds.** Can the procedures behind one
    name be of different kinds, one `@(.pure)` and one regular?

### Allocators

58. **`# macro allocator`.** What goes inside it, and how a new allocator
    reuses a built-in one, now that object automations do not inherit.
59. **`# .event overflow # error;`** A compile error when the compiler can
    see the overflow, or an abort while the program runs?
60. **Attaching a variable to an allocator.** `@(.allocator=heap)`, or
    another spelling?
61. **Allocator events in release builds.** Always run, since they are
    behaviour the programmer asked for?

### Foreign procedures

62. **Exporting a template.** C has no templates. One exported label for
    each type it is used with? With `as`, the name could be given:
    `# export label twice<sint> as twice_sint;`.
63. **Exporting a coroutine.** Allowed, with its state hidden in a
    generated struct, or a compile error?
64. **Exporting methods.** Must each be wrapped by hand in a plain
    procedure, as [Working with C](foreign.md#exporting-to-c) shows, or
    can `# export label` generate the wrapper?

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
| `!` for `not` | `not` only; `!` is free for later use |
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
| `macro.md`, `void.md`, `range.md`, `complex_types.md` pages | Compile-Time Code, Primitive Types, Loops and Ranges, Structs |
