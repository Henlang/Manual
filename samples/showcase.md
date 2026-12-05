# Showcase

Code people actually write, from C, C++, Rust, Zig, Odin, C3 and others,
set beside how Hen does it: each case has a tab for each language. Not
translations line by line: where Hen does a thing differently, it is
done the Hen way. Procedures a standard library would give are declared
with `# import label`, as for C.

Each case asks three things: does Hen hold, does Hen lack something, does
Hen need something new. The findings carry on the
[Stress Test](stress.md) numbers, from F58.

| # | Page | Covers | Findings | Open |
|---|------|--------|----------|------|
| 1 | [Data Structures](showcase_data.md) | vectors, ring buffers, hash maps, linked lists, arenas, temporary allocators, loops over resources | F58–F64, F83–F84 | 6 |
| 2 | [Patterns and Architecture](showcase_patterns.md) | interfaces, callbacks, tagged unions, state machines, cleanup, guards, generators, contracts, distinct types | F65–F74, F81–F82, F86–F87 | 7 |
| 3 | [Low Level](showcase_low_level.md) | registers, network headers, bit tricks, tagged pointers, bit structs | F75–F80, F85 | 3 |

## To tackle

| # | Finding | Kind |
|---|---------|------|
| [F61](showcase_data.md#f61-a-cursor-deep-in-a-list) | a share passing a share of its member down a call | design |
| [F62](showcase_data.md#f62-a-doubly-linked-list) | unlinking from the middle of a doubly linked list | style |
| [F63](showcase_data.md#f63-an-intrusive-list) | a safe intrusive list | design |
| [F64](showcase_data.md#f64-an-arena) | splitting a share into parts that do not overlap | design |
| [F65](showcase_patterns.md#f65-an-interface) | a type-erased `self` that keeps the lending rules | design |
| [F66](showcase_patterns.md#f66-procedure-pointers-with-lending) | lending on a procedure pointer type | quick |
| [F69](showcase_patterns.md#f69-an-expression-tree) | resources in a tagged union | design |
| [F70](showcase_patterns.md#f70-a-state-machine) | every enum value, or union member, in a `which` | quick |
| [F72](showcase_patterns.md#f72-undoing-on-error-only) | a `defer` that runs only on an error | style |
| [F77](showcase_low_level.md#f77-bit-tricks) | bitwise symbols; `asm.shr` on signed numbers | style |
| [F78](showcase_low_level.md#f78-a-tagged-pointer) | flags in a resource pointer's spare bits | design |
| [F80](showcase_low_level.md#f80-string-literals) | a string literal as a read-only pointer | quick |
| [F81](showcase_patterns.md#f81-contracts) | contracts | design |
| [F82](showcase_patterns.md#f82-distinct-types) | distinct types | quick |
| [F83](showcase_data.md#f83-a-scoped-temporary-allocator) | a scoped temporary allocator | design |
| [F84](showcase_data.md#f84-a-loop-over-resources) | a `for` over resources | quick |

The kinds and verdicts are those of the [Stress Test](stress.md), with
one more: **Missing**, for a common use Hen has no way to write yet.

```{toctree}
:hidden:

showcase_data
showcase_patterns
showcase_low_level
```
