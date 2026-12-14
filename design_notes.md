# Design Notes

Hen is still being designed. This page holds what is **not** settled yet.
Settled decisions live in the pages themselves.

:::{note}
Cleaned up on 10 December 2026. Every question was either answered and
written into the pages, or left undefined on purpose: what the manual
does not say is not part of Hen yet. The [Changes](#changes) table keeps
earlier spellings.
:::

## Still to do

- **Threads.** Kept simple: the platform starts threads; a thread
  procedure is `@(.thread)` and `@(.seal)`; resources go in through thread
  shares; nothing is promised yet. Safety is future work. See
  [Threads](procedure.md#threads).
- **The standard library.** A project of its own, apart from the compiler
  and this manual. Until it exists, programs use C libraries.
- **Importing C headers.** The compiler will read C headers directly, as
  Zig does. The manual has no syntax for it yet: to be written first.
- **`.nullterm`.** New (2026-12-14): marks data that ends in a `0`, filled
  in for `"text\0"` and `"text" 0`, and checked on C imports that take a
  string. The name is a placeholder until confirmed. See
  [Marking a terminated string](foreign.md#marking-a-terminated-string-nullterm).
- **Atomics.** `@(.atomic)` is not handled yet; it comes with threads,
  memory ordering and compare-and-swap.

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
| low-level by default; `Resource<T>` for state while running | high-level by default: a hidden cell where needed; `Raw<T>` for the C layout |
| `Resource<T>` as its own type, the automatic cast up for uncertain blocks | `%T` keeps its state in the hidden cell; `Resource<T>` is its long form |
| `rsrc_borrow`, `@(.borrow)` | `rsrc_share_ro`, `@(.share_ro)` |
| `rsrc_share`, `@(.share)` | `rsrc_share_rw`, `@(.share_rw)` |
| `rsrc_share_releasable` | `rsrc_share_rw_releasable` |
| `@(.ro_share)`, `@(.rw_share)`, `.rsrc(.rw_share)` | `@(.share_ro)`, `@(.share_rw)`, `.rsrc(.share_rw)` |
| `rsrc_ro_share`, `rsrc_rw_share`, `rsrc_rw_share_releasable` | `rsrc_share_ro`, `rsrc_share_rw`, `rsrc_share_rw_releasable` |
| many readers or one writer | in one thread, any number of `rw` and `ro` shares: aliases; stale copies are compile errors, `@(.snap)` to keep one |
| write access one level down from the owner | an `rw` share makes `rw` shares, at any depth |
| uncertain at the end of a procedure: write `Resource` | certain at the end of its scope; on `Raw`, uncertain is a compile error |
| a runtime index into an array of resources: compile error | checked through each element's cell; on `Raw`, a compile error |
| a share cannot be stored in a struct | stored in data below its owner; never above it |
| `# resource x released;` | `rsrc_release(x);` |
| `@(.leak)`, `# .leak` | `rsrc_leak(x);` |
| `.take`, `.maybe_rel`; passing lends by default | passing moves by default |
| `ptr_borrow`, and earlier meanings of `rsrc_borrow` and `rsrc_share` | `rsrc_borrow`: any number, read only; `rsrc_share`: one, can write and replace |
| `@(.reduce) cast` on a resource | `rsrc_leak` or `rsrc_release` first |
| `rsrc_release` giving nothing back | gives back the plain number |
| foreign procedures with plain types only; "C may release" through `Resource` | plain or Hen types; `rsrc_share_releasable` |
| `!(.out)`, out-parameters for resources | a procedure returns the resource |
| `@(.wrap) u008`, `Integer<T>`, `@(.wrpv) Number<u008>` | `@(.wrpv){m + n}` on the expression |
| `Number<T>`: checked in every build | scrapped: `--overflow-check`, `--div0-check`, `@(.ud0){m / n}` |
| `u032 + s032` gives `s032` | compile error: mixed only when one type holds every value of both (Zig) |
| `bool b = 42;` | `bool b = cast(42);`; only `0` and `1` convert by themselves |
| `x is var`, `x is as var`, `z is type`, `a is struct`, `x is _` | `is` tests types only: `typeof(x) is sint`, `typeof(x) is @(.struct) type`; `declareof(x)`; `consistof(attrof(x), ".const")` |
| `Booking b = ();`, `Page p = (5);`, `use(Page{(5)})` | `Page p = Page(5);`, `var p = Page(5);`, `use(Page(5))` |
| `Var`: infer the high-level type | scrapped: `var` only |
| `!: s = ...`, a parameter context variable | scrapped: name the value before the call |
| `@(.inline)` | scrapped: the compiler decides |
| `proc main as (s032 argc, ^[? [? d008]] argv) s032` | `proc main as (@(.ro) ^[? ^[? data]] args) s032`, lengths in the cells |
| `proc((sint) bool)` | `proc<(sint) bool>` |
| pipe values separated by spaces: `sum 7 8` | separated by commas: `clamp lo, hi`; `$` moves the piped value |
| the owner frozen while shared | the owner is one more alias; moving or releasing ends the shares |
| inline assembly, inline C (not planned) | scrapped |
| `.wrap` | `.wrpv`, wrap a value; `.wrpi`, wrap an index |
| no null; a pointer must be set | `0` is null; `!(.nullcheck)`, `ptr_notnull` and `ptr_isnull` |
| `@(.from=x)` on a return type, for what a result depends on | `!(.from=x)`, a context |
| `.from` on a cast, the type passed through | `.interm` |
| `Resource: x;` for a resource moved on some paths | nothing: the compiler casts up in uncertain blocks |
| a block may shadow an outer variable | a name cannot be declared again where it is visible, except in a scope named with a label |
| `Type: x;`, the re-declaration cast | nothing: the compiler casts up in uncertain blocks |
| `rsrc_swap(a, b)` | the destructure swap, `{a, b} = {b, a};` |
| `typeof` shows `%Foo` for an implicit resource | `(%)Foo` |
| `Pointer<T>`, `Array<T>`, `Resource<T>`: long forms | scrapped: `^T`, `[T]`, `%T`; settings are attributes |
| the automatic cast ends with the scope | it lasts as long as needed, up to the end of the procedure; struct members in the struct's body |
| only owners are returned | a borrow or share made from a parameter can be returned or yielded, tied with `!(.from)` |
| `<T as not Resource>` | `<T is not Resource>`, and `is` for every template limit |
| `macro foo();` | `# run foo();` |
| `macro if`, `# import if` | `# run if`, with `# code` inside |
| `# code c { ... }`, `# code c then ...`, `` # code c `...`; ``, `` # code if c `...` else `...`; ``, `# code which` | `` # run if c { # code `...`; } `` |
| `codestring` | `cdstr` |
| groups: `Integer`, `Resource`, `Pointer`, `Array`, `Number`, `___hen_builtin_type_type_grouping` | kinds: `<@(.sint, .uint) type T>`, `<@(.res) type T>`, ... |
| `<T is sint>`, `<T is {sint, real}>`, `<T is not sint>` | kinds only: `<@(.sint) type T>` |
| `@(.once) loop` | `@(.atleast_once) loop` |
| `@(.LEnd) [s008]({s032(50)})` (proposed) | `cast(asm.LEnd(x))` |
| `varg` read through `ptrof(v)` | `Varg`: `.count`, `.types`, `.get<T>(i)` |
| `hen @build.txt` | `hen project.henbuild` |
| `v is real`, `when is sint` on a tagged union | `typeof(v) is Value.real`, `when is Value.sint` |
| `test "name" { }` | `# test "name" { }` |
| `# include` | `# import` |
| `# import file data` | `# import binary` |
| `# redefine` | `--redefine` on the command line, type defaults only |
| `0..20 of (.step=2)` | `@(.step=2) 0..20` |
| `loop sint x 'x < 20' x++ { }` | named parts: `.init`, `.cond`, `.next` |
| `__varg`, `varg` | `Varg`, with the count and the types |
| automatic dereference by default, `p:`, `ptrval`, `:=`, `:as` | `p^`; automatic only when declared `^sint p^` |
| `offset` | `ptr_offset`, always a pointer, counting in elements |
| `ptr_offset(a, n)` on an array or struct | `ptr_offset(ptrof(a), n)`: the first argument is always a pointer |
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
| allocators inheriting a built-in allocator | `# macro allocator`, then scrapped: allocators are objects |
| `# macro allocator`, `# .handler`, `# .event`, the `Allocator` type | scrapped: an allocator is a `# macro object` |
| `u064 n = @(.reduce) cast(p)` | `uptr n = cast(p);` |
| `!(.require=len > 0)` (proposed), `` !(.req=`...`) `` | `` !(.require=`len > 0`) ``, on parameters and on the result |
| `type Meters as @(.distinct) r064;` (proposed) | `@(.distinct) type Meters as r064;` |
| `Object`, `ObjectPtr` | `Anything` |
| parameter automation | scrapped |
| `# macro object`, `# .init`, `# .quit`, `# .method`, `# .field`, `self` | scrapped, then back as `# macro object` with `# .state`, `.init`, `.quit` and `# .public`; no `self` |
| `# macro interface` (2026-12-09 draft), `# .field`, `# .method` | `# macro object`, `# .public` |
| `# macro interface` | scrapped: a [table of procedures](procedure.md#tables-of-procedures) |
| `Anything`, type ids, `--project` | scrapped: [tagged unions](union.md#tagged-by-default) |
| "Macro Automations" page | Procedure Automations |
| `macro.md`, `void.md`, `range.md`, `complex_types.md` pages | Compile-Time Code, Primitive Types, Loops and Ranges, Structs |
| a coroutine called by its name, its state kept beside the name | a state variable: `foo f; f();` |
| format strings while running | made while compiling only; print run-time values with a procedure |
| `if c then a else b` as a value | `if c then set a else set b` |
| `0c` with the first character in the lowest byte | the highest byte (big-endian); `@(.LEnd)` for the other |
