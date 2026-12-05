# Stress Test

These pages try to break Hen. Each case is a known hard problem, often a
real bug pattern from C, C++, Rust, Zig or Odin, written in Hen and checked
against the rules.

Lighter features first, then the ones built on them. On each page, the
open findings come first, then the settled ones, then everything else
that was checked and holds.

| # | Page | Covers | Findings | Open |
|---|------|--------|----------|------|
| 1 | [Pointers](stress_pointers.md) | stack, binary, heap, null, pointers from C | F1–F6 | 2 |
| 2 | [Owning Resources](stress_owning.md) | moves, release, loops, `defer`, `.auto_rel`, casts, templates | F7–F13 | 3 |
| 3 | [Lending](stress_lending.md) | borrow, share, pointers from a resource, results that depend on it | F14–F19 | 0 |
| 4 | [Containers](stress_containers.md) | structs and arrays: plain pointers, then resources | F20–F29 | 5 |
| 5 | [Data Structures](stress_data_structures.md) | vectors, linked lists, trees | F30–F32 | 3 |

## To tackle

| # | Finding | Kind |
|---|---------|------|
| [F1](stress_pointers.md#f1-ptr_offset-past-the-end) | `ptr_offset` past the end, or misaligned | quick |
| [F2](stress_pointers.md#f2-null-from-c) | testing a pointer from C | quick |
| [F7](stress_owning.md#f7-refilling-in-a-loop) | the loop rule: same state at each pass | quick |
| [F8](stress_owning.md#f8-choosing-one-of-two) | choosing one of two resources | style |
| [F9](stress_owning.md#f9-two-closing-brackets) | `>>` in templates | quick |
| [F20](stress_containers.md#f20-packed-members) | pointers to packed members | quick |
| [F21](stress_containers.md#f21-auto_rel-on-a-struct) | `.rel_proc` on a struct type | quick |
| [F22](stress_containers.md#f22-lending-one-member) | lending one member | quick |
| [F23](stress_containers.md#f23-a-member-of-each-element) | the `for` rule and members | quick |
| [F24](stress_containers.md#f24-a-pointer-into-a-moved-container) | a pointer into a moved container | quick |
| [F30](stress_data_structures.md#f30-a-vector) | vectors of resources | design |
| [F31](stress_data_structures.md#f31-a-tree-with-parent-links) | parent links | design |
| [F32](stress_data_structures.md#f32-resource-at-no-cost) | null as the released state | design |

**Quick:** a proposal is written; yes or no. **Style:** it works; a
shorter form or not. **Design:** needs real design work.

| Verdict | Means |
|---------|-------|
| **Holds** | the rules catch the problem, or handle it cleanly |
| **Fluency** | it holds, but is awkward to write |
| **Gap** | the rules do not say what happens: a decision is needed |
| **Hole** | the rules as written let a bug through |
| **Grammar** | how the code is read, not what it means |

Findings are numbered F1, F2, ... across all pages. Each is also listed in
[Design Notes](../design_notes.md#from-the-stress-test), as item 31 plus
its number.

```{toctree}
:hidden:

stress_pointers
stress_owning
stress_lending
stress_containers
stress_data_structures
```
