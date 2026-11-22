# Design Notes

Hen is still being designed. This page records decisions that were made, why
they were made, and the questions that are still open.

:::{note}
**Settled** decisions come from the concept designs. **Recommended**
decisions were proposed while tidying the manual: they are what the manual
documents, but they are not final until you confirm them.
:::

## Decisions

### if has a block form and a single statement form

**Status:** Settled

**Decision:** `if condition { ... }` for a block, `if condition then ...;`
for exactly one statement. `else if` and `else` follow the same two forms.
The earlier `then ... end` form is gone.

**Why:** It is always clear where an `if` finishes. Braces close a block, and
`then` covers one statement.

### Code generation is an import feature

**Status:** Settled

**Decision:** `# import if condition { ... } else { ... };` imports code
chosen by a condition. Its braces have no scope.

**Why:** It is a feature of `# import`, not a kind of `if`: it imports code
selected through a logic choice, and `if` is the most common choice. Braces
after `# import` hold "the code to bring in", not a scope. This replaces
three earlier ideas: the scopeless block `#{ ... #}`, double braces
`{{ ... }}`, and `macro if ... begin ... end`.

:::{warning}
Braces mean "scope" after `if` and "no scope" after `# import if`. The manual
points this out wherever the two meet. It is worth keeping an eye on whether
it confuses people in practice.
:::

### Running at compile time is separate from generating code

**Status:** Settled

**Decision:** `# run` (formerly `macro`) runs code during compilation. The
procedures involved must be fully resolvable at compile time. It does not
generate code; that is the job of `# import if`. See
[Running code at compile time](#running-code-at-compile-time).

### Macro keyword changes

**Status:** Settled

**Decision:** `def` is renamed `isdef`. `is` is removed.

### Uninitialized variables use void(_)

**Status:** Settled

**Decision:** `s032 x = void(_);` leaves `x` uninitialized. The `none` keyword
is removed.

### import brings in everything from outside

**Status:** Settled

**Decision:** `# include` is renamed `# import`. It has several features:
`# import module`, `# import file`, `# import data`, `# import binary` and
`# import if`.
`# embed` is removed, and so is the original `import module "std::math" as
math;` statement.

**Why:** A module is not pasted in the way a file is, so "include" was the
wrong word for it. "Import" fits modules, files, data and selected code
alike.

### The space after `#` is optional

**Status:** Settled

**Decision:** `# import`, `#import` and `#     import` are the same
instruction. The manual writes one space.

### Compiler instructions end with a semicolon

**Status:** Recommended

**Decision:** Every compiler instruction ends with `;`. Comments are the only
exception.

**Why:**

- `# import if` spans several lines, so "an instruction ends at the end of
  the line" cannot be the rule.
- One rule for statements and instructions is easier to learn than two.
- An instruction can share a line with other code, as in
  `# run if foo() then # print "hello";`.

The concept designs wrote some instructions without `;` (`# line set 40`,
`# feature USE_R080_TYPE`, `# redefine sint=s032`). The manual adds it.

### Platform support: features, redefine and feature enums

**Status:** Settled

**Decision:** Core features plus requested features (`# feature`). An
unsupported feature is a compile error. Handle it with `--redefine` on the
command line (recommended) or by testing a `HAS_` feature enum in code. This
replaces the earlier `HAVE_` defines.

### Type defaults

**Status:** Settled

**Decision:** `sint`, `uint`, `real`, `bool` and `data` are weakly defined by
the compiler per platform. They can be redefined with `--redefine`
everywhere, or with `# redefine` per module. Code redefinition is only allowed
for type defaults, and labels that use it in their signature cannot be
exported.

### as versus =

**Status:** Settled

**Decision:** `as` binds a constant, `=` binds something that can change. The
same rule applies to `type`, to `var`, and to typed constants such as
`sint x as 10;`.

### Attributes go before the declaration

**Status:** Settled

**Decision:** `@( ... )` is written before the declaration. A separate line
is optional.

### Closing a documentation block

**Status:** Settled

**Decision:** The `!` or `!<` marker is optional on the closing line of a
multiline documentation comment. `# -- ]]` closes any multiline comment.

### Comments always use `# --`

**Status:** Recommended

**Decision:** A bare `#` is never a comment, because `#` followed by a word
is a compiler instruction.

### Literal additions

**Status:** Settled

**Decision:**

- Numbers may contain `_` anywhere between digits.
- `0c"A"` is a UTF-8 character. Officially it is `data`, and it can be cast
  to an integer. When it does not fit in one integer it acts as an array of
  integers.
- `0u00A9` is a number, like the other numeric literals.
- Reals can carry an exponent, `XeY`. `X` is an integer, an integer with a
  trailing point, or a real. `Y` is an integer with an optional sign. `e`
  and `E` are the same.
- A character literal is a string with a single-character rule enforced.
- `"""` makes a block string that keeps its line breaks. A backslash at the
  end of a line removes that line break.
- `\r"..."` is a raw string: no escapes, no `{ }` replacement.
- `\r` and `\f` work on block strings too.
- `\c[65]` inserts a character from an escape sequence inside a string. A
  grapheme lists its numbers: `\c[0uff,0ufe]`. This replaces the earlier
  `\c65\e` form.

### Ranges

**Status:** Settled

**Decision:** `a..b` is an inclusive range. `..=` is the same, `..<` stops
before the end, `..>` stops at the first value past the end.
`@(.step=2) 0..20` sets a fixed step; `@(.iterate=(sint) sint { ... })`
gives a procedure that works out the next value. `of` is dropped.

### Static arrays

**Status:** Settled

**Decision:** `[10 sint]` is a static array of fixed size. `[_ sint]` and
`[sint]` take their size from the values. Values go in `{ }`, with `.[n]=`
to pick an element, `.[a..b]=` to pick several and `...value` for all the
remaining ones. Declared at the top of a module it is a storage array;
declared in a procedure it is a stack array. A single unit and a one-element
array are equivalent.

### Equivalent types

**Status:** Settled

**Decision:** Low-level types (`[sint]`, `^sint`) are exactly their data, as
in C, and are tracked by the compiler at compile time only. Each has a
built-in high-level equivalent (`Array<sint>`, `Pointer<sint>`) that keeps the
tracked information in the compiled program. The two convert automatically.
Exporting a low-level type is allowed, and then the programmer is
responsible for it.

**Why:** What you see is what you get. A low-level type never grows hidden
fields, and safety across an export is something you opt into by choosing
the high-level type.

`var` infers the exact type; `Var` always infers the high-level type.
High-level types cost CPU time and memory, and the compiler may keep using
the low-level type under the hood until a conversion is needed.

### Pointers

**Status:** Settled

**Decision:** `^T` is a pointer to `T`, `ptrof(x)` takes an address, and
`^void` points to something unknown. A pointer is a resource. The compiler
tracks the pointed-to type, whether the memory can be written, and the length
when it knows it.

- `ptrof(10)` stores the value in a temporary and points at that.
- `ptrof("text")` points at a copy on the stack. With `@(.direct)` it points
  straight into the binary, and the compiler rejects writes through it.
- `^[? sint]` says the length is unknown. Anything that needs the length is
  a compile error.
- `cast` makes the programmer the source of truth for memory the compiler
  knows nothing about.
- `# address 0x...` marks a literal memory address.

### Resources are tracked with an attribute

**Status:** Settled

**Decision:** The `rsrc` type is removed. `@(.track="req_free=1;proc_free=sfree;")`
asks the compiler to track a value, and `@(.free="sfree")` is the shortcut.
This replaces `.rsrcprof`.

### Pointers dereference automatically

**Status:** Settled (in the concept designs as "thinking of")

**Decision:** A pointer's name means the value it points to. `px:` means the
pointer itself, including at initialization: `^sint px: = ptrof(x);`.
`px := ...` is the same as `px: = ...`.

This reverses the earlier recommendation, which was for plain assignment to
pass the address.

**Worth watching:**

- **A forgotten `:` is silent.** `^sint px = ptrof(x);` would mean "store an
  address into whatever `px` points to". The type check will catch most of
  these (an address is not a `sint`), but not with `^^` pointers or
  `^void`. A compiler warning for a pointer used before it is given an
  address would cover the rest.
- **`:=` reads as one operator.** In Go and Pascal `:=` means "declare" or
  "assign". In Hen it is `:` then `=`. If `:=` is kept as a style, it is
  worth making the formatter print one spelling.
- **`pi = pr;` changes meaning.** It used to be the type error example. It is
  now an allowed value conversion, and `pi: = pr:;` is the error. The
  manual has been updated to match.

**Why it can work well:** values are what code touches most often, so the
common case is the short one, and every address operation is marked with
`:`, which makes the risky part visible.

### Naming the direct attribute

**Status:** Recommended

**The question:** Is `.direct` a good name for "point straight at the
literal in the binary"?

**Decision:** `.nocopy`.

**Why:** What `.direct` changes is that the string is **not copied** to the
stack. `.nocopy` says exactly that, and the read-only rule follows from it
naturally: there is no copy of your own to write to. `.direct` could be
read as "direct memory access" or "no indirection", which is the opposite
of a pointer.

| Name | Says |
|------|------|
| `.direct` | unclear: direct to what? |
| `.nocopy` | the behaviour: no stack copy is made |
| `.rodata` | the location, for readers who know binary sections |
| `.readonly` | the consequence, but not why |

The manual uses `.direct` until this is confirmed.

### Embedding a file uses import binary

**Status:** Settled

**Decision:** `# import binary "f"` embeds a file as data, like `#embed` in C.
`# import file data` is removed.

### import module without as

**Status:** Settled

**Decision:** `as` is optional. Without it, the module's labels are
imported into the same space as the importing code, and names can clash.

### High-level types

**Status:** Recommended

**The question:** Rename "dynamic type" to "high-level type", or have both
names?

**Decision:** Use **high-level type** only.

**Why:**

- It pairs with "low-level type", which the manual already uses. The two
  names explain each other.
- It frees "dynamic" and "dynamically" to mean "at runtime", which is how
  you use them in the concept designs.
- Two names for one thing means readers wonder whether they are different
  things.

| Meaning | Word |
|---------|------|
| while the compiler is working | compile time |
| while the compiled program is running | runtime, or dynamically |
| a type that is exactly its data | low-level type |
| a type that carries tracked information into the program | high-level type |
| the matching type for a low-level type | high-level equivalent |

The [Glossary](glossary.md) holds these definitions.

### Attributes that are booleans

**Status:** Settled

**Decision:** `.direct` is a boolean: `.direct=true` or `.direct=1`. Naming
a boolean member alone is the shortcut for setting it to `true`, so
`@(.direct)` is the same. This works for any boolean struct member, not only
attributes.

### Procedures

**Status:** Settled

**Decision:** The core procedure is `() {}`: parameters in the parentheses,
return values after them, code in the braces. `proc foo as () {}` gives it a
name. `then` replaces the braces for a single statement. `void` can be left
out, and parameters can be unnamed. `$1`, `$2` ... reach the parameters and
`$0` the return value. The return value can be named. `return` is only
needed when nothing else sets the return value. `proc foo as ();` declares
the signature only. `() {}();` runs an unnamed procedure. The semicolon after
the closing brace is optional.

There are three kinds: regular, `@(.seal)` and `@(.pure)`. Regular calls
anything; seal reaches globals only through parameters and calls seal and
pure; pure has no global state at all and calls only pure. Pure procedures
can be piped. `coroutine` and `yield` make a procedure that keeps its state.

### Naming a procedure with as

**Status:** Recommended

**The question:** Is `as` too much? Should `proc foo as () {}` be
`proc foo () {}`?

**Decision:** Keep `as`.

**Why:**

- **It is the rule you already have.** `as` binds a compile-time constant:
  `sint x as 10;`, `type sint as s032;`, `# import module "io" as io;`. A
  named procedure is exactly that, a name bound for good to a value. Taking
  `as` away makes procedures the one exception.
- **It leaves room for `=`.** By the same rule, `proc handler = foo;` would
  be a procedure *variable* that can be changed later, which is what a
  driver callback or a function pointer needs. `as` and `=` then mean the
  same thing for procedures as they do everywhere else.
- **The core stays one thing.** `() {}` is a procedure on its own, with or
  without a name. `proc foo as` in front just names it. With
  `proc foo () {}` the parentheses become part of the declaration, and an
  unnamed procedure looks like a different construct.
- **`foo ()` reads as a call.** `proc foo ();` is one space away from
  calling `foo`. `proc foo as ();` cannot be mistaken for one.

The cost is three characters per procedure, which is small for the
consistency it buys.

### The pipe operator

**Status:** Open (the main reason for the recommendation is gone)

**Update:** bitwise operations now live in the `asm` module, so `|` is not
bitwise *or* in Hen. The first reason below no longer applies, and `|` is
free for piping. What remains is that C programmers will read `|` as *or*,
and that `sum 7` is a call without parentheses. Both are matters of taste.

**The question:** Pure procedures are piped with `|`:
`4 | double | add25 | sum 7`.

**Decision:** Use `|>` instead, and keep the parentheses on the last call:
`4 |> double |> add25 |> sum(7)`.

**Why:**

- **`|` is bitwise or.** Hen is for drivers, where `flags | ENABLE` is on
  every other line. With `|` meaning both, `x | f` depends on whether `f`
  happens to be a pure procedure, and the reader has to look it up.
- **`|>` is what readers know.** F#, OCaml, Elixir and R all pipe with
  `|>`, and it cannot be confused with anything else.
- **`sum 7` is a new kind of call.** Everywhere else a call has parentheses.
  `sum(7)`, meaning "`sum` with the piped value first, then `7`", keeps the
  one rule. Elixir does exactly this.

The manual shows your `|` and `sum 7` until this is confirmed.

### Coroutine state

**Status:** Settled

**Decision:** A coroutine's name holds the procedure's address, and the
compiler keeps its state in hidden variables that go with that name. The
state lives where the name is declared: global at the top of a module, local
inside a procedure. `proc bar as foo;` gives `bar` a copy of the state, so
the same logic runs with a separate state. `proc bar as coroutine (foo);`
says so explicitly.

This is the per-value state the previous recommendation asked for, with the
name itself as the value.

What happens when several threads call a global coroutine is still open.

### Writing the kind of a procedure out

**Status:** Settled

**Decision:** `proc ( ... )` and `coroutine ( ... )` state the kind of a
value explicitly, like a cast: `proc (() {});`, `proc (coroutine () {});`.

### import label

**Status:** Settled (`from` is under consideration)

**Decision:** `# import label "name": declaration;` brings in one label from
an external binary. `from "math.lib"` names the binary.

**Note on `from`:** worth keeping. Without it, the linker has to search
every library for the name, and two libraries with the same label give a
confusing error at link time instead of a clear one at compile time.

### Running code at compile time

**Status:** Settled

**Decision:** The `macro` keyword is removed. `macro foo();` is now
`# run foo();` and `macro if foo() then ...;` is now
`# run if foo() then ...;`. Running code during compilation is talking to
the compiler, so it belongs with the other compiler instructions.

### Naming a complex type

**Status:** Settled

**Decision:** Name first: `type Color as struct { real r, g, b, a; };`, the
same order as `type sint as s032;`. Members of one type can share a
declaration.

### Inheriting a struct

**Status:** Settled

**Decision:** `# inherit Pos;` inside a struct places `Pos`'s members
directly in it. The struct can then be cast to `Pos`, and the compiler picks
out the members from where they sit.

### Casting between structs

**Status:** Settled, with a recommendation

**Decision:** `Pos(d)` is a type cast, for related types only. `cast(d)`
also maps unrelated structs: name and type first, then type only when there
is no clash, then name only. `@(.from="data", .type="bitcasting") cast(x)`
changes how the cast is done.

**Recommendation:** drop the type-only step, or put it behind an attribute
such as `@(.match="type")`.

**Why:** with type-only matching, a struct `{sint count; real r;}` cast to
`Pos {sint x; sint y;}` finds one `sint` for two members, which is a clash
and an error, so that case is safe. But `{sint count;}` cast to
`{sint x;}` quietly pairs `count` with `x`. And adding a second `sint` to
a struct later turns a working cast into a compile error far from the
change. Matching by name is what a reader expects; matching by type is a
surprise. Making it opt-in keeps the power and removes the surprise.

**Also:** `.from` and `.type` take strings. A type name and a word would let
the compiler check them: `@(.from=data, .type=.bitcast)`.

### Automations

**Status:** Settled

**Decision:** There are two kinds.

- **Object automation**, `# macro object Name { }`: data, the methods that
  act on it, and how to start and stop it. Data is private unless marked
  `# .public`. Members cannot be initialized where they are declared; that
  is `# .init`'s job. `# .init` and `# .quit` are optional. `# .method`
  declares a method, or aliases an existing procedure. Procedures declared
  inside without `# .method` are for the methods only. `# inherit` and
  `@(.override)` build on another automation, such as the built-in
  `Allocator`.
- **Procedure automation**, `# macro proc name # .call {a, b, c};`: one
  name for several procedures. Every signature in the list must be unique.
  This is Hen's only form of overloading.

### Naming the automation

**Status:** Recommended

**The question:** `# automation`, `# auto` or `# macro`? (Earlier: or
`# class`?)

**Decision:** `# macro`, as the latest concept designs already write it.

| Word | For | Against |
|------|-----|---------|
| `# macro` | an automation is the compiler writing code for you, which is what "macro" means in C, Rust and Lisp; it sits with the rest of Macro Programming; the word was freed when the `macro` keyword was dropped | C programmers may first think of `#define` text replacement |
| `# auto` | short | `auto` means type inference in C++ and a storage class in C. Hen already has `var` for inference, so the word would mean something unrelated to what readers expect |
| `# automation` | describes the feature | long; in embedded work it suggests industrial control |
| `# class` | familiar | brings the object-oriented picture with it |

`# macro object` and `# macro proc` read well: "a compiler-made object",
"a compiler-made procedure". The manual still calls the feature an
**automation** in prose, the way it calls `proc` a procedure.

**Is Hen object-oriented?** The earlier answer still holds. It depends on
when an override is chosen. Resolve overrides at compile time, and allow a
runtime choice only through a high-level type such as `Allocator`. Then Hen
is not object-oriented: object automations are data with procedures
attached, and private data is a compile-time rule only, with no runtime
cost.

### One return value

**Status:** Settled

**Decision:** A procedure has at most one return value, and `$0` is it. To
give back several values, return a struct and
[destructure](destructuring.md) it.

### return and yield

**Status:** Settled

**Decision:** `return` and `yield` leave the procedure directly around
them, never an outer one.

### Destructuring

**Status:** Settled

**Decision:** `var { real x; real y } = foo();` takes a struct apart by
order. `_` skips a member, and the list can stop early. `var ${ real r $x; }`
takes members by name; every variable needs a `$` target, and `_` cannot be
used. Struct members can be unnamed (`real _;` or `real;`) and are then
reachable only through basic destructuring.

### Error handling

**Status:** Settled, with recommendations

**Decision:** `errn` is removed. `Error` is a built-in high-level struct with
one 32-bit `code`, plus a hidden boolean the compiler sets when the error is
returned; that flag decides the branch. `&Error` after the return type means
"may return an error". The caller handles it with:

- `try value`: the value's type must match the return type;
- `try other()`: its return type must match, unless the call returns
  nothing;
- `try(Error e) { }`: any value `set` in it must match.

`return Error({code})` inside a `try` block passes the error on (a throw).
An error returned up the chain is cast to the outer procedure's error type.
`return foo();` is allowed between procedures that return nothing. An
unhandled error stops the program. Custom errors inherit from `Error`, with
`Error` first. `$-1` is proposed for the error value.

**Keep `code` in `Error`** (the question was: empty struct, or keep it).

- **Every error then says something.** Passing an error up casts it to a
  smaller type, down to `Error` at the top. If `Error` were empty, an error
  that reached the top would say nothing at all: not what failed, not what
  to log.
- **C and hardware speak in codes.** `errno`, driver status registers and
  OS error numbers are all integers. A `code` maps straight onto them in
  both directions, which matters for 100% C compatibility.
- **`which e.code` works everywhere,** for any custom error, because
  every one of them starts with the code.
- An empty `Error` would save four bytes, and only on the error path.

**On custom errors:** keep `# inherit Error;` as the rule, rather than "any
struct that starts with a 32-bit integer". With the loose rule, every struct
that happens to start with a `sint` is an error type by accident, such as
`Pos { sint x; sint y; }`. With `# inherit Error;` the intent is written
down, and the layout is exactly the same.

**On `$-1`:** it fits. `$` numbers already follow position, the error sits
"before" the return value, and it reads as one token.

### Enums

**Status:** Settled

**Decision:** Integer enums behave like C, with explicit values allowed.
A value is written `RED` when the target type tells the compiler which enum
it is, or `Color.RED` explicitly. An enum can list literals
(`enum s016 {8, 16, 32}`). A literal listed separately is its own value;
`RED or 0` makes the label and the literal the same value. A variable of an
enum type only accepts the enum's values. An enum of any other type needs a
pure match procedure, `# .match (T, T) bool { }`. The compiler does not
check uniqueness. Enums cannot be templates.

### Struct layout and unions

**Status:** Settled

**Decision:** `@(.pack)` removes padding and `@(.align=16)` sets the
alignment of a struct. Unions can have unnamed members. Unions are **tagged**
by default: a hidden field, as small as possible, records which member was
assigned. `@(.untag)` removes it.

**Worth deciding:** a union declared in `# import label`, or shared with C
in any other way, has to be untagged to match C's layout. The compiler
could require `@(.untag)` there, or apply it automatically.

### which and when

**Status:** Settled, with a recommendation

**Decision:** `which x when 0 then ...; else then ...;` is Hen's
`switch`. It is bare, low-level branching. With `set` it gives a value:
`sint y = which x when 0 then set 5; else then set 9;`.

**Make `set` a keyword** (the question was: keyword, or `# set`).

- Compiler instructions talk to the compiler, and run while compiling.
  `set` does its work while the program runs. `# set` would be the only
  instruction that does.
- `set` sits next to `return` and `yield`: all three hand a value back from
  where they are. Those are keywords.
- `# line set` already uses `set` as a feature word, which stays as it is;
  the two do not clash.

**No fall-through** (settled): every `when` and the `else` ends by itself.
`when 0, 1, 3 { }` lists several values. `break` leaves a `when` early.
`when` also takes a block.

**Ranges** (settled): `when 3..9 then ...;`.

**Where it ends** (settled): after the `else`, or after the last `when`. An
extra `;` marks the end explicitly, and is optional.

**No match** (settled): a `which` that gives a value, has no `else`, and
matches no `when` panics.

**Make it a compile error where possible.** Often the compiler can see the
problem: `x` is a `sint`, and two `when`s cannot cover every `sint`. A
warning, or an error, for "value-giving `which` with no `else` that does
not cover every value" catches the mistake before it runs. With an enum,
listing every value covers it, and no `else` is needed.

**Watch out:** `break` in a `when` leaves the `which`, so inside a loop it
does not leave the loop. C has the same trap with `switch`. The manual
points it out and shows the labelled loop as the way out.

### Strings and arrays

**Status:** Settled

**Decision:** A string copied into an array does not bring a null
terminator, and no room is made for one. `"text\0"` stores it as part of
the string; `"text" 0` makes room for a terminating zero without it being
part of the string.

### ArrayView and offset

**Status:** Settled

**Decision:** `ArrayView` is a built-in high-level type holding an offset
and a length; an array converts to it automatically. `offset` moves a
pointer by bytes, or by elements with a template argument
(`offset<sint>(p:, 1)`), and also works on arrays and structs. `main` is
the program's entry point, with the shortcut `main { }`.

### Templates

**Status:** Settled, with a recommendation

**Decision:** `<type T>` (or `<T>`) makes a procedure or a complex type a
template: `proc foo as <type T> () {}`, `type Box as <type T> struct { T a; };`.
Several placeholders and defaults are allowed. Placeholders without a
default are filled first; `foo<.T=real>()` names the one to set. Enums
cannot be templates.

**Put defaults last.** With
`<type T = sint, type K>`, `foo<real>()` sets `K`, the second placeholder.
That is a special rule the reader has to know. If placeholders with a
default must come after those without (as in C++ and Rust), arguments
simply fill from the left, and `foo<real>()` means the first. Named
arguments, `foo<.T=real>()`, still cover any other case.

### Memory safety

**Status:** Settled, with two questions

**Decision:** Hen does not try to prevent every unsafe operation. It marks
where information is lost or memory is cast from the unknown, so bugs can
be found there. Spatial safety is checked at compile time when the size and
index are known, and at runtime through `Array`. Type safety: strongly
typed, invalid casts panic, explicit `cast` is marked. Every variable starts
at zero. Temporal safety: the compiler tracks use after free. Data-race
safety is not a goal yet. Pointers know what memory they point at (stack,
heap, binary read-only, binary read-write); losing that information when
passing a pointer is a compile error unless written as `cast`.

**Pointers that pass a reference.** The concept design says a pointer
"under the hood passes a reference to the pointer", so freeing it in one
place updates it everywhere. That is a second level of indirection and a
shared cell, which a `^sint` cannot have and still be "exactly an address,
like C". The recommendation is to give this behaviour to `Pointer<T>` only,
where hidden cost is expected, and to keep `^T` plain, checked by the
compiler at compile time.

**Invalid casts.** "An invalid cast causes a panic": at compile time (an
error) or at runtime (the program stops)? Both make sense for different
casts, so the manual should say which is which.

### Under consideration

**Status:** Not planned yet

- **Inline assembly.** A low-level language should have it, as C does.
- **Inline C.** Hen aims at full compatibility with C, so C code could be
  written directly inside Hen.

### Compared with C: what is still missing

**Status:** Updated

Last round's list of gaps, and where each one stands now.

| Gap | Now |
|-----|-----|
| Loops | **done**: `for`, `loop`, `break`, `continue`, labels, `goto` |
| Operators | **done**: C precedence; bitwise in the `asm` module |
| Integer overflow | **done**: checked in debug; `.wrap`; release behaviour still to say |
| Procedure pointers | **done**: `proc`, `proc(())` |
| Atomics and fences | **deferred** to libraries |
| Exporting | **done**: `# export label`. Calling conventions are still open |
| Variadic procedures | **done**: `__varg`; the name is open |
| Interrupts and placement | **answered** below; not in the language yet |
| Bit fields | **done**: sub-byte members pack automatically |
| `alignof` and byte order | `alignof` and `countof` **done**; byte order is open |
| Runtime read-only values | **done**: `@(.ro)` |
| Inline assembly | under consideration; the `asm` module covers single instructions |

`goto` is now in the language as well.

### Several variables at once

**Status:** Settled

**Decision:** `real x, y, z;` and `sint p = 4, q = 7, r;`. The type covers
every name, so `^sint a, b, c;` declares three pointers, unlike C.

### Default parameter values

**Status:** Settled

**Decision:** Parameters can have defaults. A call fills the parameters
without a default first, the same rule as templates. `.x=4` sets a
parameter by name.

**One rule for both.** The earlier recommendation for templates (defaults
last) applies here too. Whatever is chosen, parameters and templates
should follow the same rule, and the manual documents them the same way.

### Base type shortcut

**Status:** Recommended: **yes, add it**

**The question:** should `type MyError as Error { sint id; };` be allowed as
a shortcut for a struct whose first member is `# inherit Error;`?

**Why yes:**

- **The common case is one base.** Custom errors always start with
  `Error`, and most other inherited structs have one base too. The
  shortcut covers almost every use.
- **It reads the way it works.** The base type comes first in the layout,
  and it is written first.
- **It costs nothing new.** It is pure spelling for something Hen already
  has.

**Things to fix in the rule:**

- `type MyError as Error;` (no braces) stays a type alias. The braces are
  what make it a new struct. The difference is one `{ }`, so the compiler
  should make sure an alias is never confused with an empty struct:
  `type E as Error {};` is a new type, `type E as Error;` the same type.
- Say whether the base can be a union or a template (`as Box<sint> { }`).
  The simplest rule is: structs only.

### Loops

**Status:** Settled, with comments

**Decision:** `for` when the range is known, `loop` when it is not.
`for 1..10 -> sint i { }`, `for x -> data c { }` over an array, and
`-> c` for an existing variable. The variable can be left out.
`@(.step=2)` and `@(.iterate=...)` go in front of the range. `loop { }` runs
forever, `loop cond { }` while true, `@(.once) loop` at least once. `'`
divides setup, condition and step: `loop sint x 'x < 20' x = x + 1 { }`.

**On `for`: it is good.**

- **Two loops for two jobs** is clearer than C's one `for` that does
  everything. A `for` that can only go over a range cannot run off forever
  by accident.
- **`->` reads well**: "for 1 to 10, into i". It also does not take the
  word `in`, which many languages use.
- **No variable** (`for 0..<10 { }`) is a nice touch that C lacks.
- **Reusing a variable** (`-> c`) is useful for searches: the index
  survives the loop. Say what it holds afterwards: the last value given,
  or one past it?

**On `'`** (settled): the condition is wrapped in `'` whenever there is more
than a condition. Setup goes left of it, the step right. No counting is
needed: `loop 'x < 20' x = x + 1 { }`, `loop sint x 'x < 20' { }`.

**Arrays start at 0.** The index example `for 1..countof<data>(x)` read past
the end on its last pass. The manual writes `0..<countof<data>(x)`.

### Labels and goto

**Status:** Settled

**Decision:** `label name;` marks a place, and `goto name;` jumps there.
`label name::loop { }` attaches a label to a loop, and `break name;` and
`continue name;` reach it from any depth. A label attached to a loop or
block cannot be a `goto` target. A labelled `if` becomes visible to
`break`. `defer name` ties a `defer` to a labelled block.

**One word, two meanings.** "Label" also means a name in a binary, as in
`# import label` and `# export label`. The glossary now explains both. If
it confuses people, the jump target could be called a "mark", but the
overlap with C's labels (which also name jump targets) argues for keeping
the word.

**`goto` follows C's rules, with two limits** (settled): it cannot jump into
a block, and it cannot jump forward past a declaration that is still in
scope where it lands. Both keep the promise that every variable starts
at zero.

**`goto` out of a labelled block runs its deferred calls** (settled), as
`break` does. However a block is left, its deferred calls run.

### Operators

**Status:** Settled, with a recommendation

**Decision:** C precedence. `+ - * /`, `++` and `--` before or after,
`+= -= *= /=`. Logic is words: `and`, `or`, `xor`, `not`, and `!` for
not. Bitwise operations come from the built-in `asm` module, whose
procedures compile to single instructions, **return** their result, and are
pure, so they pipe: `5 | asm.shr 1 | asm.ror 2;`. The `math` module gives
modulus. `true` and `false` convert to and from `1` and `0`; any non-zero
integer is `true`. Reals do not convert to `bool`.

**Comparisons cannot be chained** (settled). `a < b > (c)` is written
`a < b and b > (c)`. That leaves `foo<real>()` free to be a template call
without the parser needing a symbol table. The `# chain` idea is dropped.

*On semantic predicates*, for the record: they would solve it too. The
parser asks the symbol table whether `foo` is a template, which is what
C++ compilers do. The cost is that parsing depends on names, so
everything must be declared before it is parsed, and a typo becomes a
confusing syntax error. Banning chains avoids that, and also C's
`a < b < c` trap. Template arguments must still look like types, so
`a < b and c > (d)` is not read as a template: `b and c` is not a type.

**Consider symbols for the everyday bit operations.** Drivers set and test
bits on almost every line:

| C | Hen now |
|---|---------|
| `reg \|= 1 << 5;` | `reg = asm.or(reg, asm.shl(1, 5));` |
| `if (status & READY)` | `if asm.and(status, READY)` |

The `asm` module is the right home for rotates, bit counts and the
unusual instructions. For `&`, `|`, `<<` and `>>`, a symbol is what the
reader expects. Note what each symbol already means in Hen: `&` only
appears in a type (`&Error`) and `^` only in a type (`^sint`), so both are
free as operators between values; `|` is the pipe.

**Also consider `%`** for modulus. Ring buffers and clock math use it
everywhere, and C programmers will look for it.


### Integer overflow

**Status:** Settled, with a recommendation

**Decision:** In debug builds the compiler checks for overflow and panics.
In release builds it does not check, by default. `@(.wrap)` makes a
variable wrap, and a compiler flag makes all of them wrap.

**Say what release does: wrap.** C makes signed overflow *undefined*, and
compilers optimise on the assumption that it never happens, which turns
a small overflow into baffling behaviour. If release-mode Hen says "no
check, it wraps", the program does what the hardware does, the debug
check still catches the mistake, and nothing is undefined.

### Procedure pointers

**Status:** Settled

**Decision:** `proc` is itself a pointer type, so `^proc` is never needed.
`proc x;` holds a procedure of unknown signature, which can be stored but
not called. `proc(()) x;` gives the signature. `type ProcPtr as proc((sint,
data));` names one. Procedures can be passed as parameters.

**What a "driver table" is** (the question in the concept design): a
struct whose members are function pointers. C does this everywhere. The
Linux kernel's `struct file_operations` has members `open`, `read`,
`write` and so on. Every driver fills in its own copy with its own
procedures. The kernel calls `ops->read(...)` without knowing which driver
it is talking to. It is C's way of doing what other languages do with
interfaces. The manual now shows it as "Tables of procedures".

**Worth deciding:** a coroutine pointer. A `proc` holding a coroutine
would have to carry the coroutine's state with it, or point at one name's
state.

### Exporting labels

**Status:** Settled

**Decision:** `# export label x;`, or a list, `# export label { foo; x; };`.
Types and labels an exported label depends on go with it. `My _;` exports a
type alone. Features C does not have, such as `sint &Error`, are exported
through generated wrapper structs.

Entries in the list end with `;`: `# export label { foo; x; };`.

**Still open:** calling conventions. When C calls an exported procedure,
how are arguments passed, and does the name in the binary stay `foo`? The
simplest answer is "the platform's C convention, and the name as
written".

### Variable arguments

**Status:** Settled, with a recommendation on the name

**Decision:** `__varg` takes any number of arguments, as C's `...` does.
It can be read as in C, and when it can, the compiler gives more:
`v.number_of_params`, `v.params[0].type_size`.

**Call it `varg`, and consider `Varg` for the extra information.**

- `__` is C's sign for "reserved for the compiler". Nothing else in Hen
  uses it, so it would look borrowed.
- `...` is already taken: it means "the rest of the array" in an array
  value.
- Hen already pairs a low-level name with a high-level one: `var` and
  `Var`, `[sint]` and `Array<sint>`. `varg` could be exactly C's
  `va_list`, for calling C; `Varg` the high-level one, with the count and
  the types. That says up front which one costs extra.

**Also:** `cast<sint>(offset(v, 0))` uses `cast` with a template argument,
which is new. The manual now shows `cast<T>(x)` as the way to name a
target when there is nothing to assign to. `offset` gives a pointer, so
reading the value may need the value rather than the pointer; worth
checking the example.

### Interrupts and section placement

**Status:** Answered, not planned

**The question:** does C have these, and are they needed?

**Standard C has neither.** Every embedded compiler adds them as
extensions, because they are needed:

- **Interrupt handlers.** When hardware interrupts the CPU, the handler
  must save every register it touches and return with a special
  instruction (`iret`, `reti`). GCC writes
  `__attribute__((interrupt))` for this. A normal procedure would corrupt
  whatever the CPU was doing.
- **Section placement.** A vector table must sit at a fixed address, boot
  code in a particular section, and some data in fast RAM. GCC writes
  `__attribute__((section(".vectors")))`, and a linker script puts the
  section in place.

**Needed for bare-metal work, not for applications or most libraries.**
Without them, these parts are written in assembly. With `@( )` attributes
already in the language, they would fit naturally later:
`@(.interrupt) proc on_tick as () {}` and `@(.section=".vectors")`.

### Bit fields

**Status:** Settled, with comments

**Decision:** sub-byte members next to each other are packed into as few
bytes as possible, and the compiler does the masking and shifting.

**Comments:**

- **Bit order** (settled): the first member goes in the lowest bits. C
  leaves this to the compiler, which is the main reason C bit fields are
  avoided in drivers.
- **No pointer to a member** (settled): `ptrof(f.a)` is a compile error.
- **`s001` holds `0` and `-1`.** The example assigned `true` to an `s001`.
  The manual uses `b001` there.
- **Padding.** Say whether `@(.pack)` is needed for sub-byte members to
  share a byte with whole-byte ones.

### alignof, countof and read-only values

**Status:** Settled

**Decision:** `alignof` and `countof` join `sizeof`. `@(.ro)` makes a
parameter read-only at runtime.

**On `.ro`** (settled): it applies to what follows it. `@(.ro) ^data p` makes
the pointer read-only, `^@(.ro) data p` the data, and
`@(.ro) ^@(.ro) data p` both.

**Is there a better design?** This one is good, and the manual documents
it. The reasons:

- **It is one rule.** "An attribute applies to what comes directly after
  it" is how attributes already work everywhere. Nothing new to learn.
- **It is C's rule.** C writes `char * const` and `const char *`, and the
  position of `const` decides. C programmers will read Hen's version
  straight away, and the mapping to C is exact for `# import label` and
  `# export label`.
- **It is precise.** Every combination has exactly one spelling.

Two things could make it better:

1. **Let the compiler suggest it.** For a Hen procedure, the compiler sees
   the body and knows whether data behind a pointer is ever written. It
   can warn "`text` is never written: mark it `^@(.ro) data`". The
   attribute then matters most where there is no body to look at:
   signatures, procedure pointers, and labels shared with C.
2. **Read-only by default**, as in Rust, with `.rw` to allow writing.
   Safer, and it makes the common case the short one, but it reverses
   C's habit and every C signature would need converting. Worth thinking
   about only for pointer parameters, if at all.

### Atomics

**Status:** Not now

**Decision:** Hen has no atomics yet. Libraries provide them. They will
probably come later as attributes or compiler instructions.

### Number conversions

**Status:** Settled, with comments

**Decision:** When types mix, the smaller converts to the larger, unsigned
converts to signed, and an integer converts to a real. A literal like `5`
is a signed integer.

**Comments:**

- **Unsigned to signed can change the value.** A `u032` holding 4 000 000
  000 does not fit in an `s032`. Two ways to make it safe: convert to the
  next larger signed type (`u032 + s032` gives `s064`, so every value
  fits), or keep the width and let the debug overflow check catch it. The
  first is safe but has no answer for `u064`; the second is simple and
  matches the overflow rules. Say which.
- **Same width, one each.** `u016 + s032`: the rules agree (larger, and
  signed), so `s032`. `u032 + s016`: larger says `u032`, signed says
  signed. The natural reading is "larger first, then signed": `s032`.
  Worth writing down.
- **Going smaller is not covered.** `s016 x = some_s032;` and
  `sint i = 2.7;`: automatic, or a `cast` needed? Most safe languages
  require the cast, because the value can be lost. With a literal that
  fits (`u008 x = 5;`), the compiler can allow it.
- **A large integer into a real** can lose precision: an `r032` holds only
  24 bits exactly. Probably fine as automatic, as in C.

### The conditional expression

**Status:** Settled, with a recommendation

**Decision:** `c ? a : b`, as in C.

**The question:** `:` now means "the pointer itself", the colon in
`# import label`, and the ternary. Should pointers change to `%`
(`^void p %= # address 0xff;`)?

**Keep `:` for pointers.**

- **The three uses do not meet in practice.** `# import label "x": ...`
  is inside a compiler instruction. `p:` is always right after a name,
  with nothing between. The ternary `:` stands between two values, with
  spaces. A parser tells them apart without trouble.
- **The one awkward case is a pointer in a ternary:** `c ? p: : q:`. It
  parses, but reads badly. Parentheses fix it: `c ? (p:) : (q:)`. That is
  rare, and a formatter could add them.
- **`%` would be worse.** Every C-family reader sees `%` as modulus, and
  `p %= x` as "p modulo-assign x". It also takes `%` from modulus, which
  is still recommended as an operator.
- **Pointers are everywhere; the ternary is not.** Changing the symbol for
  the common case to make room for the rare one is the wrong trade.

`?` is also used in `[? sint]`, but only in a type, so it does not clash.

### Pointer comparison and conversion

**Status:** Settled

**Decision:** `p: - q:` gives an `s064`, and `p: < q:` a `bool`. Pointers
convert to integers and back.

**Worth saying:** whether `p: - q:` counts in bytes or in elements. C counts
in elements of the pointed-to type, so `q + (p - q) == p`. Hen's `offset`
counts in bytes unless given a type, so bytes would match `offset`, and
`offset<T>` already covers elements. The manual writes the conversions as
`cast(p:)` and `cast(n)`; confirm.

### Arrays of arrays

**Status:** Settled

**Decision:** `[10 [20 data]] y;` is 10 arrays of 20 `data`. `[[data]]`
takes its sizes from the values.

### Module privacy

**Status:** Settled

**Decision:** Everything in a module is private unless exported. What an
exported label depends on is exported with it.

### Variables that keep their value

**Status:** Settled: not supported

**Decision:** No `static` local variables. Use a module-level variable.

**Does C do that under the hood?** Yes. A `static` variable inside a C
function is stored exactly like a global, in `.data` or `.bss`. The only
difference is that its **name** can be used only inside that function. So
Hen loses nothing in the compiled program, only the name hiding, and a
module-level variable that is not exported is already hidden from other
modules. A coroutine's state is kept the same way.

### Small attributes

**Status:** Settled

**Decision:** `.inline` is a request the compiler may ignore. `.noreturn`
is checked: the compiler makes sure the procedure cannot return. Variables
are read-write by default; `.ro` is mainly for parameters. `.align` on
variables and thread-local storage are on the back burner.

### What C still has that Hen does not

**The question** (asked again): Is Hen complete? What is it missing
compared to C, leaving out the back burner?

**Last round's list is done.** Conversions, `? :`, pointer difference and
comparison, pointer to integer, arrays of arrays, module privacy,
`.inline`, `.noreturn`, unary minus: all have answers. `static` locals and
the rest are decided against or deferred.

**What is left is detail, not features.** These are the questions a
compiler writer will hit first:

| Missing | Why it matters |
|---------|----------------|
| **Going to a smaller type** | `s016 x = y_s032;` and `sint i = 2.7;`: automatic, or `cast` only? The conversion rules so far only go up |
| **How arrays and structs are passed** | C passes an array as a pointer and a struct as a copy. In Hen, does `proc f as ([10 sint] a)` copy forty bytes, or pass an address? And can the procedure change the caller's array? |
| **Integer division** | does `-7 / 2` give `-3` (C) or `-4`? What does dividing by zero do: panic, like overflow? |
| **Comparing structs** | `a == b` on two `Pos`: allowed, member by member, or an error as in C? |
| **`main`'s arguments and exit code** | how a program reads its command line and tells the system it failed |
| **Initialising module variables** | can `sint x = foo();` appear at the top of a module? C allows only constants there; something has to run `foo` before `main` |

None of these needs new syntax. Each is one or two sentences in the
manual. With them written, Hen covers everything C does.

### Before the front end and back end

**The question:** Is the language closer to complete? What can be
improved, what is missing, and what should be done before writing the
compiler?

**Closer, yes.** Every gap from the last round has an answer, apart from
calling conventions, byte order, interrupts and atomics, and none of those
blocks a first compiler.

**Before the front end (the parser):**

1. **Write the grammar down**, in EBNF or similar. This is the single most
   useful step. A parser is written straight from it, and writing it shows
   the ambiguities that prose hides. These are already visible:
   - **`<` in templates.** `foo<real>()` and `a < b > (c)` start the same
     way. C++ solves this with a lot of rules; Rust writes `foo::<real>()`.
     Hen needs a rule, such as "after a name, `<` starts a template if a
     type follows".
   - **Where `which` ends.** `sint y = which x when ... else then set 9;`
     ends at the `else`. Without an `else`, or with a `which` inside a
     `when`, it is unclear which `when` belongs to which.
   - **`'` in `loop`**, counted to tell the parts apart.
   - **`type E as Error;` and `type E as Error { }`**: alias or new struct,
     by one pair of braces.
2. **Settle the Recommended items.** Several affect the grammar directly:
   `;` after instructions, `as` on procedures, `|` or `|>`, `.direct` or
   `.nocopy`.
3. **Scope and order:** declaration order (question 10) and shadowing
   (question 7).

**Before the back end (code generation):**

4. **Conversions between number types.** This is the biggest thing not yet
   written anywhere: `s016` plus `s032`, signed with unsigned, an integer
   into a `real`, and what type a literal like `5` has. C's rules here
   cause many bugs; Hen's can be stricter, but they must exist.
5. **Layout and calling rules:** struct layout, the calling convention,
   and how tagged unions, `&Error`, coroutines and the high-level types
   look in memory.
6. **What a panic does** (question 56).
7. **The resource tracking rules** in exact terms: what the compiler must
   prove, and what is an error rather than a warning.

**Also missing:** text at runtime. Strings are arrays of `data`, which is
fine, but a few standard procedures (length, compare, copy, format) will
be needed from the start, and so will the list of standard modules (`io`,
`math`, `string`, `asm`).

**A suggestion for the compiler itself:** generate C first. Hen aims at
full C compatibility, so C output gives every platform C has, its
debuggers, and its optimisers, for little work. A native back end can come
later. And start the front end on a small core (types, variables,
operators, `if`, loops, procedures). Parsing real code finds grammar
problems faster than reading designs.

### defer

**Status:** Settled

**Decision:** `defer` belongs to the **procedure**. `if` blocks and loops do
not change that. To tie a `defer` to a block, label the block and name it:
`defer l1 close();`. On a loop, it runs once, when the loop ends. Deferred
calls run in **reverse order**, last deferred first.

**The cost, for the record:** a `defer` inside an `if` runs only if the
`if` did. Belonging to the procedure, the compiler needs a hidden flag to
remember that. It is small, and the labelled form gives the zero-cost
option to anyone who wants it.

**Why reverse:** Go, Zig, Swift and D all do it, because what you set up
later usually depends on what you set up earlier.

```hen
^data a: = open_device();
defer close_device(a:);
^data b: = start_transfer(a:);
defer stop_transfer(b:);    # -- must run before close_device
```

In order, the device closes while the transfer still uses it.

**The scope question (now settled).** The example defers inside an `if`
and expects the call to run when the procedure returns.

| `defer` belongs to | Example works? | Cost |
|--------------------|----------------|------|
| the procedure (Go) | yes | a hidden runtime flag or list, to remember which defers actually ran |
| the nearest block (Zig, Swift) | no: the call runs at the `}` of the `if` | none: the compiler places each call at the block's exits |

Block scope fits "nothing under the hood" better. With it, the example is
written by deferring outside the `if` and testing inside:

```hen
() {
    bool failed = not OK;
    defer { if failed then QuitResources(); }
    return;
}
```

Both are now possible: the procedure form by default, the block form with
a label.

## Open questions

These need an answer before the pages that mention them can be finished.

1. **The feature enum example.** The concept design reads:

   ```hen
   if !HAS_R064_TYPE {
       r064 x = 40.5;
   }
   else
   {
       r032 x = 40.5;
   }
   ```

   Two things look like slips, and the manual changes both:

   - The `!` uses `r064` when the platform does *not* have it. The manual
     drops the `!`.
   - With a regular `if`, `x` is scoped to the braces and cannot be used
     afterwards. The manual uses `# import if`.

2. **Answered.** (Both are allowed; see [Operators](operator.md#logic).) Was: **`!` or `not`.** The example above uses `!`, while earlier examples use
   `not` (`not isdef z`). Are both allowed, or only one?

3. **`# line` labels.** An earlier draft had `# line aa:` to label a line and
   `{aa}` to refer to it in a message. The new design only shows
   `# line set 40`. The manual assumes labels are gone.

4. **`# error`.** It is not in the new concept designs, but it was not
   removed either. The manual keeps it.

5. **Feature names.** A feature is requested as `USE_R080_TYPE` and tested as
   `HAS_R064_TYPE`. Is the `USE_` / `HAS_` pairing the rule for every
   feature?

6. **`bool` default.** The example configuration lists `sint`, `uint`,
   `real` and `data`. What does `bool` map to by default?

7. **Scope of an `if` block.** The manual says a block has its own scope and
   can shadow outer variables. Is that the intent, and should shadowing be
   allowed at all? Many safe languages warn on it.

8. **`else then`.** In the single statement form the last branch is written
   `else then ...;`. Is `then` required after `else`, or optional?

9. **Answered.** (`macro if` is now `# run if`; see question 38.)

10. **Using a variable before it is declared.** An early draft wrote
    `var x = y;` one line *before* `s032 y = 5;`. Is declaration order meant
    to be free? The manual shows `y` declared first.

11. **Clashing inherited members.** If two inherited structs, or an
    inherited struct and the struct itself, have a member with the same
    name, is that an error?

12. **"Arrays that can not change".** The manual reads this as "the size
    cannot change", since the examples assign to elements (`x[0] = 50;`).
    Confirm.

13. **Answered.** (Any non-zero number converts to `true`; `true` and `false` convert to `1` and `0`.) Was: **Booleans from integers.** Signed integers convert to boolean
    automatically. Do unsigned integers convert as well?

14. **Attribute meanings.** `.volatile` and `.register` are documented with
    their usual C meanings. Confirm, and list the other attributes.

15. **`..=` with a custom step.** The concept design says `..=` stops "at
    exactly 20 (or less or first greater if it has a custom iterate logic
    that doesn't land exactly on 20)". Which is it when the step skips over
    20: stop below, or stop at the first value past it? As `..<` and `..>`
    already cover those two, the simplest rule is that `..` and `..=` never
    go past the end.

16. **`# import code`.** An earlier concept design listed `code` among the
    import features. What does it do, and is `if` written as
    `# import if ...` or `# import code if ...`?

17. **Quotes in raw strings.** The manual says a raw block string
    `\r"""..."""` can hold double quotes, since only `"""` ends it. Confirm.

18. **Casting a character.** A character is `data` that can be cast to an
    integer. Is `s032 a = 0c"😀";` an automatic cast, or should a cast be
    written out? And what happens when the character does not fit: a compile
    error, or must the variable be an array?

19. **Numbers in `\c[ ]`.** `\c[0xffeedd]` and `\c[0uddee1100]` are
    documented as written. Is each number a code point or raw UTF-8 bytes?

20. **Assigning a unit to a longer array.** `x = 44;` is shown for a
    one-element array. Is it an error for `[10 sint]`, or does it set every
    element?

21. **Clashing labels.** When a module is imported without `as` and one of
    its labels has the same name as another, is that an error, or does one
    win?

22. **A colon before the return type.** The first procedure example is
    `proc foo as () : void {}`; every later one has no colon
    (`proc bar as (real a, data b) void`). The manual uses no colon. `:`
    now means "the pointer itself", so a colon here would give it a second
    meaning.

23. **Pointer conversions at initialization.** The concept designs wrote
    `Pointer<Array<data>> pz = py;`, `Var pz = py;` and
    `^[10 sint] py = cast(px);` without `:`. With automatic dereference the
    manual writes them as `pz: = py:;` and `py: = cast(px:);`. Confirm.

24. **`# import data "Hello World";`** How is the embedded string reached
    afterwards? The example gives it no name.

25. **Conversion in the other direction.** A static array converts to
    `Array` automatically on export. Does an `Array` convert back to
    `[sint]` automatically, and what is checked when it does?

26. **`ptrof` on a string inside a procedure.** `ptrof("Hello World!")`
    copies the string into a temporary on the stack. Outside any procedure,
    at the top of a module, is the temporary in storage instead?

27. **The `.track` settings.** `req_free=1` and `proc_free=sfree` are the
    only two shown. What else can be tracked (closing, unlocking, use after
    free)?

28. **Writing through a guarded `Pointer`.** When `Var pz: = py:;` wraps a
    read-only pointer and the program writes through it, what happens at
    runtime: an `Error`, or the program stops?

29. **Answered.** (`proc` is a pointer type; see [Procedure pointers](#procedure-pointers). What happens on a call before it is set is question 72.) Was: **`proc bar;`** A procedure declared with no value. Is it a procedure
    variable that starts empty, like a zero pointer? What happens when it is
    called before it is given a procedure?

30. **Answered.** A procedure has one return value. (See
    [One return value](#one-return-value).)

31. **Changing parameters.** The examples assign `$1 = 10;`. Is a parameter
    a local copy that can be changed freely, and is the caller's value left
    untouched?

32. **Constants in seal and pure procedures.** A compile-time constant
    (`var MAX as 100;`) at module level is not state. Can seal and pure
    procedures read it? The natural answer is yes.

33. **Coroutine parameters.** `proc foo as coroutine (sint a, sint b) sint`
    takes parameters. Are they read only on the first call, or on every
    call? What happens if a later call passes different values?

34. **Seal coroutines.** Can a coroutine be `@(.seal)`? It cannot be pure,
    because it has state.

35. **A missing semicolon before `}`.** The pure examples were written
    `{ return $1 * 2 }` and `sint x = sum(...)` with no `;`. The manual adds
    one. Is the last statement in braces allowed to leave it out?

36. **Other boolean attributes.** The manual treats `.volatile`,
    `.register`, `.seal` and `.pure` as booleans like `.direct`, so
    `.volatile=false` is valid. Confirm.

37. **Global coroutines and threads.** A coroutine at module level has one
    shared state. What happens when two threads call it? The simplest rule
    is the one for any global variable, once that is decided.

38. **`# run if` with a block.** Only `# run if ... then ...;` is shown.
    Does `# run if ... { ... }` exist as well, and does `else` work with it?

39. **Return types in the new examples.** `proc add as (Param) { return
    $1.a + $1.b; }` returns a value but declares no return type, and
    `alloc` returns nothing. The manual writes `(Param) sint` and
    `(s032 size) ^void`. Confirm.

40. **Is `Pos(d)` the same kind of cast as `s016(20)`?** The manual
    assumes a type cast works the same for primitive types and structs.

41. **Struct values with `;`.** The concept design writes
    `c = {.a = 1;}`. Array and struct values elsewhere separate items with
    `,` (`{.[4]=5}`, `{1, 2, 3}`). The manual writes `{.a = 1}`. Confirm.

42. **`# method` or `# .method`.** The latest design writes `# .method`,
    with a dot like `# .init`. The manual uses `# .method` everywhere,
    including for aliases (`# .method add(c);`). Confirm.

43. **Private methods.** Data is private unless `# .public`. Is a
    `# .method` always public, and is a procedure declared inside without
    `# .method` the way to make a private one?

44. **Creating an object automation.** An earlier design wrote
    `Sum s = ();`, but `()` on its own is also an empty procedure signature.
    The manual writes `Coloring paint;`, which runs the `# .init` with no
    parameters. How are arguments for another `# .init` passed?
    `Coloring paint = Coloring(1.0);` would match the type cast form.

45. **Public members and private ones with the same name.** `Coloring` has
    a private `c` with `c.r`, and a public `r`. Is the public `r` its own
    value, or a way to reach `c.r` from outside? The manual treats it as its
    own value.

46. **Procedure automations and procedure kinds.** Can the procedures
    behind one name be of different kinds, for example one `@(.pure)` and
    one regular? Can a procedure automation be piped?

47. **`i032` or `s032`?** The new designs write `i032 code;`,
    `enum i032` and `enum i064`. Everywhere else signed integers are
    `sNNN`. Is `i` a new name for signed integers, or a slip? The manual
    keeps `s032`.

48. **Answered.** (See [which and when](#which-and-when).) Was: **`which` and `when`.** They appear once, in a `try` block:
    `which e.code when FAILURE { # set 0; } ;`. Is this a general way of
    choosing by value (like `switch`)? Can it have several `when`, an
    `else`, and what is the `;` at the end for?

49. **Answered.** (`set`; see [which and when](#which-and-when).) Was: **`# set` in a `try` block.** It gives the expression its value, because
    `return` and `$0` would mean the procedure. Is `# set` the final
    spelling? It is a compiler instruction doing runtime work, which nothing
    else does.

50. **`try` with a custom error.** Can it be `try(FileError e) { }`, and
    what happens if the error that comes back is a different custom type?

51. **`try other()` on a value.** For `bar() try foo();`, `bar` returns
    nothing. For a call that returns a `sint`, must the procedure after
    `try` return a `sint` too?

52. **Separators in destructuring.** The concept design mixes them:
    `var { real r; sint _, sint _, real s }`. The manual uses `;`
    throughout. Confirm.

53. **Too few values.** `return {7.5, 2.2};` is used for structs with four
    and five members, some of them `bool` or `sint`. Do the rest become
    zero, as with arrays? In
    `struct {bool a; bool b; real x; real y; sint z}` the two values would
    go to `a` and `b`, not `x` and `y`. The manual gives every member a
    value.

54. **Types in destructuring.** Every variable is written with its type
    (`real x`). Since `var` is in front, can the type be left out:
    `var { x; y } = foo();`?

55. **What the enum match procedure is for.** Is it used to compare a value
    against the enum's values, for example in `which` / `when`? And does
    `string.compare` return `true` for equal?

56. **What a panic does.** An unhandled error "either crashes the program or
    reports". Which one, and can a program choose? A driver usually cannot
    simply stop.

57. **`:pi` or `pi:`.** The pointer arithmetic example writes
    `offset(:pi, sizeof(sint))`, with the colon in front. Everywhere else it
    comes after (`pi:`). The manual writes `offset(pi:, ...)`.

58. **What `offset` gives.** On a pointer it gives a moved pointer. On an
    array, `offset(s, 1)` prints `e`, the element. Is the array result the
    element, or an address of it? And on a struct, is it a member's byte
    offset, like C's `offsetof`?

59. **`return;` in a procedure that returns a value.** The `which` example
    has `when 1 then return;` inside `() sint { }`. The manual returns a
    value there.

60. **Answered.** (`ArrayView` holds `pos` and `len`.) Was: **`ArrayView` and its element type.** Is it `ArrayView<data>`, like
    `Array<data>`, or does it take the type from what it views?

61. **Template call spelling.** The concept design wrote `proc();`,
    `proc(real);` and `proc(real, real);` for calls. The manual writes
    `foo();`, `foo<real>();` and `foo<real, real>();`.

62. **`type Size enum s016`.** Two enum examples leave out `as`. The manual
    adds it.

63. **`or` in an enum.** `RED or 0` reuses the logical `or`. Inside an enum
    there is no condition, so it cannot be misread, but a reader skimming
    may wonder. Keep it?

64. **Answered.** (Only `0` can follow a string.) Was: **`"text" 0`.** Is `0` the only value allowed after a string, or can it
    be any value (`"text" 0xff`)?

65. **Answered.** (Hen generates wrapper structs for C.) Was: **How `sint &Error` is returned.** The procedure gives back a `sint` or
    an `Error`, plus the hidden flag. What does that look like to C, through
    `# import label`?

66. **The index loop.** `for 1..countof<data>(x)` reads one past the end,
    since indexes start at `0`. The manual writes `0..<countof<data>(x)`.
    Confirm.

67. **`countof<data>(x)`.** Is the template argument needed when `x` is
    already `[data]`, or can it be `countof(x)`?

68. **The variable's type in a `for`.** `for s -> b008 i` goes over a
    `[data]` with a `b008`. Must the sizes match, and is it a conversion or
    a reinterpretation? Is `i` a copy, or does writing to it change the
    array? (`for s -> ^data p` could give a pointer to each element.)

69. **An existing `for` variable afterwards.** After `for n..m -> c`, does
    `c` hold the last value, or one past it?

70. **Answered.** (It returns the result.) Was: **`asm.shl(x, 8)`.** Does it change `x`, or return the result?

71. **Overflow in release builds.** Unchecked, but does it wrap, or is it
    undefined as in C? See [Integer overflow](#integer-overflow).

72. **An empty procedure pointer.** What happens when `proc x;` is called
    before it is given a procedure: a compile error where the compiler can
    tell, a panic otherwise?

73. **Reading a `__varg`.** `cast<sint>(offset(v, 0))`: `offset` gives a
    pointer, so is the cast reading the value, or converting the address?

74. **Answered.** (`;`: `{ foo; x; };`.) Was: **Separators in `# export label { }`.** `{ foo, x }` uses `,`;
    `{ My _; }` uses `;`.

75. **Bit fields.** The example used `s001` for a flag set to `true`; the
    manual uses `b001`. Bit order, pointers to members, and `@(.pack)`
    are discussed in [Bit fields](#bit-fields).

76. **Answered.** (The pointer. Read-only memory behind it is question 83.) Was: **`.ro` on a pointer.** Read-only pointer, or read-only memory behind
    it?

77. **The base type shortcut with unions and templates.** Can it be
    `type U as SomeUnion { }` or `type B as Box<sint> { }`?

78. **The deferred block example.** It ended with `proc foo as () {...}();`
    and had `label l1::if {` with no condition. The manual drops the `()`
    and writes `label check::if ready {`.

79. **Answered.** (The same as C, for now.) Was: **What `goto` cannot do.** Jump into a block, past a declaration, or
    over a `defer`?

80. **Answered.** (Yes.) Was: **Ranges in `when`.** `when 3..9 then ...;` would fit with the
    several-values form. Is it allowed?

81. **Answered.** (Yes: `5 | asm.shr 1 | asm.ror 2`.) Was: **Piping `asm` procedures.** `5 | asm.shr | asm.ror;` gives no shift
    count. Is it `5 | asm.shr 1 | asm.ror 2`?

82. **Answered.** (No chaining; `# chain` is dropped.) Was: **Chained comparisons.** No chaining, with `# chain ( )` as the way to
    ask for one: confirm both. What does a chain mean exactly?

83. **Answered.** (`^@(.ro) data p`.) Was: **Read-only memory behind a pointer.** C's `const char *`. See
    [the options](#alignof-countof-and-read-only-values).

84. **Answered.** (It panics.) Was: **A `which` that gives a value, with no `else`.** The extra `;` is
    optional. But in `sint y = which x when 0 then set 5;`, if no `when`
    matches, what is `y`? Zero, or should an `else` be required whenever
    `which` gives a value?

85. **Answered.** (No. Only integers convert to `bool`.) Was: **Real numbers and `bool`.** Does `0.0` convert to `false`, and `0.5`
    to `true`?

86. **Answered.** (Yes.) Was: **`goto` and labelled defers.** Does a `goto` out of a labelled block
    run the block's deferred calls, as `break` would?

87. **Unsigned to signed.** Does `u032 + s032` give `s032` (and the debug
    check catches values that do not fit), or `s064`?

88. **Going to a smaller type.** Automatic, or only with `cast`?

89. **Pointer difference.** In bytes, or in elements?

90. **Writing a pointer as an integer.** The manual writes `u064 n =
    cast(p:);` and `^sint q: = cast(n);`. Confirm.

91. **Reaching an element of an array of arrays.** `y[2][5]`?

92. **Passing arrays and structs to procedures.** By copy, or by address?

93. **Integer division.** Rounding for negative numbers, and dividing by
    zero.

94. **`==` on structs.** Allowed?

95. **`main`'s arguments and exit code.**

96. **Module variables set by a call.** `sint x = foo();` at module level:
    allowed, and when does it run?
