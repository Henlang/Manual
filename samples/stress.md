# Stress Test

These pages try to break Hen. Each case is a known hard problem, often a
real bug pattern from C, C++, Rust, Zig or Odin, written in Hen and checked
against the rules.

Lighter features first, then the ones built on them. On each page, the
open findings come first, then the settled ones, then everything else
that was checked and holds.

| # | Page | Covers | Findings | Open |
|---|------|--------|----------|------|
| 1 | [Pointers](stress_pointers.md) | stack, binary, heap, null, pointers from C | F1–F6 | 0 |
| 2 | [Owning Resources](stress_owning.md) | moves, release, loops, `defer`, `.auto_rel`, casts, templates | F7–F13 | 0 |
| 3 | [Sharing](stress_lending.md) | `rw` and `ro` shares, pointers from a resource, results that depend on it | F14–F19 | 0 |
| 4 | [Containers](stress_containers.md) | structs and arrays: plain pointers, then resources | F20–F29 | 0 |
| 5 | [Data Structures](stress_data_structures.md) | vectors, linked lists, trees | F30–F32 | 0 |
| 6 | [Edge Cases](stress_edge_cases.md) | where the newer rules meet: null marks, uncertain states, coroutines, swaps, contexts | F33–F57, F88–F89 | 0 |
| 7 | [Complex Programs](stress_complex.md) | graphs with cycles, LRU caches, self-pointing structs, coroutines, arenas, plugins | F95–F103 | 0 |

## To tackle

Nothing open: every finding is settled, and F93, the standard library,
is left to the compiler. All earlier findings were checked again against
the high-level memory model, with hidden cells and many shares in one
thread; F17, F18, F25, F30, F31, F32, F37, F47 and F55 changed their
reasoning, and all still hold.

**Quick:** a proposal is written; yes or no. **Style:** it works; a
shorter form or not. **Design:** needs real design work.

| Verdict | Means |
|---------|-------|
| **Holds** | the rules catch the problem, or handle it cleanly |
| **Fluency** | it holds, but is awkward to write |
| **Gap** | the rules do not say what happens: a decision is needed |
| **Hole** | the rules as written let a bug through |
| **Missing** | a common use Hen has no way to write yet |
| **Grammar** | how the code is read, not what it means |
| **Scrapped** | the feature it tested was taken out of Hen |

The [Showcase](showcase.md) carries on the numbers, from F58.

Findings are numbered F1, F2, ... across all pages. Each page keeps its
findings' code and verdicts; [Design Notes](../design_notes.md) holds
only what is still open.

```{toctree}
:hidden:

stress_pointers
stress_owning
stress_lending
stress_containers
stress_data_structures
stress_edge_cases
stress_complex
```
