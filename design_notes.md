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
| wrapping on purpose | `@(.wrpv) Number<u032>` | `+%` | `wrapping_add` |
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

**Status:** Settled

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

12. **Settled.** No shadowing, as in Zig, except inside a scope named with
    a label, where the outer name is reached as `z.x`.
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

32. **Settled (F1).** `ptr_offset` past the end, or misaligned, is a
    compile error or an abort; the result keeps the length left; a
    `^[d008]` result is never misaligned. `.wrpi` wraps an index, as in
    Python; `.wrap` became `.wrpv`. Open: the names.
33. **Settled (F2).** `0` is null.
34. **Settled (F3).** Dereferencing a pointer that is null, or may be, is a
    compile error, unless the procedure it came from has `!(.nullcheck)`,
    or every path marks it once with `ptr_notnull` or `ptr_isnull`. Marks
    are your word; the compiler does not look for the test. No mark is
    needed where the compiler knows: `ptrof`, `# address`.
35. **Settled (F4).** A returned pointer lives no longer than what it came
    from: `!(.from=x)`, filled in from the body, written for a foreign
    procedure.
36. **Settled (F5).** Pointer to integer needs `@(.reduce)`; nothing
    removes `.ro`, and a resource never becomes a plain number.
37. **Settled (F6).** A pointer to a local cannot be yielded, as it cannot
    be returned.

#### Owning resources

38. **Settled (F7).** A resource moved in a loop is fine if it is filled
    again before its next use.
39. **Settled (F8).** `if fast then set a else set b` works: an uncertain
    block, cast up to `Resource` by the compiler.
40. **Settled (F9).** Hen has no shift operators, so `>>` is always two
    closing brackets.
41. **Settled (F10).** A cast of a resource moves it; never a plain number;
    dropping a member that holds a resource is a compile error.
42. **Settled (F11).** A `defer` is checked as if written at each exit.
43. **Settled (F12).** `.auto_rel` takes only a `.rel_proc` that cannot
    return an error; a release that can fail is called by hand.
44. **Settled (F13).** Holds as it is. Template limits came out of it:
    `<T is {sint, real}>`, `<T is not Resource>`, groups such as
    `Integer`, and
    `type Numeric as ___hen_builtin_type_type_grouping { ... };`.

#### Lending

45. **Settled (F14).** The auto-cast to a plain number is for foreign
    procedures only.
46. **Settled (F15).** Arguments are worked out before the call. A share
    can lend with borrows; a share and its borrow in one call need
    `!(.mem_alias)` on the procedure. Passing a share on is like moving an
    owner, but only until the call returns and its result is unused. A
    borrow or share made from a parameter can be returned or yielded,
    never above its owner.
47. **Settled (F16).** A result made from something lent depends on its
    owner, with `!(.from=m)`: filled in when the compiler can tell, left
    out when it is tied to nothing, a compile error when it cannot tell.
    `!(.from=_)` says "tied to nothing". It cannot reach above what it
    was built from.
48. **Settled (F17).** A `for` over a resource freezes the owner for the
    loop.
49. **Settled (F18).** `ptrof` and `ptr_offset` of an owner give a share,
    of a share or a borrow a borrow: write access goes one level down. A
    pointer from `ptrof` on a resource cannot be re-assigned. C APIs that
    do not fit are wrapped, stepping out of tracking only inside.
50. **Settled (F19).** `.borrow` and `.share` do not make a signature
    different.

#### Containers

51. **Settled (F20).** A pointer to a packed member gets `.align`, filled
    in and never removed; the compiler reads and writes it safely.
52. **Settled (F21).** `.auto_rel` on a container: the type's own
    `.rel_proc`, else each member's, the last first; a member with none is
    released by hand, or a compile error; no resources, nothing runs.
53. **Settled (F22).** Each member is lent on its own; the container is
    partly lent, and cannot be moved, lent or released as a whole.
54. **Settled (F23).** The `for` rule covers a member of each element;
    F26's partly-moved rules apply.
55. **Settled (F24).** A pointer to a member is a share of that member;
    the container is partly lent.
56. **Settled (F25).** A struct cannot hold a pointer into itself.
57. **Settled (F26).** A member can move out, leaving the container partly
    moved; it must be filled again before the container is used, moved,
    lent or released, and through a share before the procedure returns.
58. **Settled (F27).** The destructure swap,
    `{a[i], a[j]} = {a[j], a[i]};`, which always leaves both full.
59. **Settled (F28).** Freeing a container that still holds a resource is a
    compile error; an abort for a `Resource`.
60. **Settled (F29).** The union ban covers implicit resources, at any
    level.

#### Data structures

61. **Settled (F30).** The automatic cast lasts as long as the procedure
    needs, and covers struct members in the struct's body. A state still
    uncertain at the end of the procedure is a compile error: write the
    high-level type.
62. **Settled (F31).** `rsrc_handle` gives a `ResourceHandle<T>`, from an
    owner, share or borrow, low-level or high-level: names the owner's
    place, ended by a move or release. Only compared: nothing is read or
    changed through a handle, and there is no borrow, share or cast from
    one. Children are
    returned, and the owner adds them. High-level only.
63. **Settled (F32).** `Resource` keeps its state apart from the
    pointer; null is not "released". The compiler may store it more
    cheaply where it makes sense.

#### Edge cases

64. **Settled (F33).** An assignment drops a null mark.
65. **Settled (F34).** A copy carries the mark, until either is assigned
    again.
66. **Settled (F35).** A member can be marked, until it, or anything
    holding it, is written.
67. **Settled (F36).** A borrow or share across a `yield` is fine when
    the coroutine's state lives no higher than the owner; global state
    cannot hold one.
68. **Settled (F37).** Lending an uncertain resource: the automatic cast
    applies, checked while running; or settle it by hand first.
69. **Settled (F38).** Uncertainty is settled before returning an error.
70. **Settled (F39).** A place named twice in a swap: a compile error, or
    an abort when runtime indexes match.
71. **Settled (F40).** A swap that is not a reordering: a warning for
    plain values; for resources, a compile error or an abort.
72. **Settled (F41).** A parameter context variable, `!: s = ...`, must be
    used.
73. **Settled (F42).** Only in a call with two or more parameters.
74. **Settled (F43).** In any order; the compiler works out dependencies
    first, and a cycle is a compile error.
75. **Settled (F44).** `!(.from)` passes through each call.
76. **Settled (F45).** `.mem_alias` works with a borrow from `ptr_offset`.

77. **Settled (F46).** A result from one of several parameters:
    `!(.from={a, b})`, filled in.
78. **Settled (F47).** An uncertain member is cast up in the struct's
    body; a fixed layout has it written.
79. **Settled (F48).** A coroutine's state is a container: what it may
    still hold where it ends is `.auto_rel`, or a compile error, unless it
    has provably finished.
80. **Settled (F49).** A mark against what the compiler knows is a
    compile error.
81. **Settled (F50).** `.wrpi` on a length of zero: a compile error when
    known, an abort while running.
82. **Settled (F51).** A parameter context variable holding a resource
    must hand it to an argument, or it is still held when the call ends.
83. **Settled (F52).** A parameter context variable follows the scope
    rule: no name already visible.
84. **Settled (F53).** It follows the move rules.
85. **Settled (F54).** `defer` on an uncertain resource needs
    `if rsrc_active(x)`.
86. **Settled (F55).** A returned share keeps the share it came from dead
    while it is used.
87. **Settled (F56).** Procedures that call each other: `.from` filled in
    if the compiler can tell, written if not.
88. **Settled (F57).** A swap keeps every type, `.ro` included.

### From the showcase

Code people write, in Hen: [Showcase](samples/showcase.md). Item numbers
are the finding numbers plus 31.

89. **Settled (F58).** A growable vector holds: only a share replaces the
    block, and a borrow into it blocks the share.
90. **Settled (F59).** A ring buffer holds with `.wrpi`.
91. **Settled (F60).** A hash map of resources holds, with `Resource`
    slots.
92. **A cursor deep in a list (F61).** Should a share pass a share of its
    own member down a call, dead until it returns, as Rust's reborrow?
93. **A doubly linked list (F62).** Unlinking from the middle walks from
    the head, since nothing is reached through a handle. Fine, or does it
    need more?
94. **An intrusive list (F63).** No safe form; only by leaving the rules.
    Needed in pure Hen?
95. **An arena (F64).** Pieces are borrows, and the arena stays lent.
    Split a share into parts that do not overlap?
96. **An interface with a `^void` self (F65).** Erasing a resource's type
    loses the lending rules. Needed, and in what form?
97. **Lending on a procedure pointer type (F66).** Proposed: written in
    the type, as for a foreign procedure.
98. **Settled (F67).** A sort with a callback holds, with a template.
99. **Settled (F68).** A tagged union is branched on with `is`, `if` and
    `which`.
100. **Resources in a tagged union (F69).** Proposed: allowed in a tagged
    union; writing over a full one is a compile error or an abort.
101. **Every value in a `which` (F70).** Proposed: over an enum or a
    tagged union, with no `else`, a missing value or member is a compile
    error.
102. **Settled (F71).** The `goto` cleanup chain is `.auto_rel`.
103. **A `defer` only on an error (F72).** Works today with a resource
    token and `rsrc_leak`; a shorter form?
104. **Settled (F73).** A lock guard holds, with `.auto_rel` and
    `!(.from)`.
105. **Settled (F74).** A tokenizer as a coroutine holds.
106. **Settled (F75).** A device register holds, with bit fields and
    `.volatile`.
107. **Settled (F76).** A packed network header holds, with `.pack` and
    `.align`.
108. **Bit tricks (F77).** Bitwise symbols; and whether `asm.shr` keeps
    the sign.
109. **Flags in a resource pointer (F78).** Proposed: `@(.tag_bits=n)`,
    with the compiler doing the masking.
110. **Settled (F79).** Duff's device is not needed: no fall-through, and
    the compiler unrolls.
111. **String literals as arguments (F80).** Proposed: a literal passed to
    `@(.ro) ^[? data]` points into the binary.

112. **Contracts (F81).** C3's `@require` and `@ensure`. Proposed: a
    context, `!(.require=len > 0)`.
113. **Distinct types (F82).** `type X as Y` is a new name. Proposed:
    `@(.distinct)`, mixed only through a cast.
114. **A scoped temporary allocator (F83).** C3's `@pool`. Open with
    attaching a variable to an allocator, and F64.
115. **A `for` over resources (F84).** Proposed: each element moved by
    default; `@(.borrow)` or `@(.share)` on the variable to lend.
116. **Settled (F85).** C3's bit structs are Hen's bit fields.
117. **Settled (F86).** C3's `?? 0` is `try 0`.
118. **Settled (F87).** A swap macro is the destructure swap.

### Automations

119. **Procedure automations and kinds.** Can the procedures behind one
    name be of different kinds, one `@(.pure)` and one regular?

### Allocators

120. **`# macro allocator`.** What goes inside it, and how a new allocator
    reuses a built-in one.
121. **`# .event overflow # error;`** A compile error when the compiler can
    see the overflow, or an abort while the program runs?
122. **Attaching a variable to an allocator.** `@(.allocator=heap)`, or
    another spelling?
123. **Allocator events in release builds.** Always run, since they are
    behaviour the programmer asked for?

### Foreign procedures

124. **Exporting a template.** C has no templates. One exported label for
    each type it is used with? With `as`, the name could be given:
    `# export label twice<sint> as twice_sint;`.
125. **Exporting a coroutine.** Allowed, with its state hidden in a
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
| `@(.wrap) u008`, `Integer<T>` | `@(.wrpv) Number<u008>` |
| `.wrap` | `.wrpv`, wrap a value; `.wrpi`, wrap an index |
| no null; a pointer must be set | `0` is null; `!(.nullcheck)`, `ptr_notnull` and `ptr_isnull` |
| `@(.from=x)` on a return type, for what a result depends on | `!(.from=x)`, a context |
| `.from` on a cast, the type passed through | `.interm` |
| `Resource: x;` for a resource moved on some paths | nothing: the compiler casts up in uncertain blocks |
| a block may shadow an outer variable | a name cannot be declared again where it is visible, except in a scope named with a label |
| `Type: x;`, the re-declaration cast | nothing: the compiler casts up in uncertain blocks |
| `rsrc_swap(a, b)` | the destructure swap, `{a, b} = {b, a};` |
| `typeof` shows `%Foo` for an implicit resource | `(%)Foo`, and `(Resource)<Foo>` |
| the automatic cast ends with the scope | it lasts as long as needed, up to the end of the procedure; struct members in the struct's body |
| only owners are returned | a borrow or share made from a parameter can be returned or yielded, tied with `!(.from)` |
| `<T as not Resource>` | `<T is not Resource>`, and `is` for every template limit |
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
| `.type="bitcasting"`, `.from="data"` | `@(.bits)`, `.interm=d032` |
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
