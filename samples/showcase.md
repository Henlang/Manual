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
| 1 | [Data Structures](showcase_data.md) | vectors, ring buffers, hash maps, linked lists, arenas, temporary allocators, loops over resources | F58–F64, F83–F84 | 0 |
| 2 | [Patterns and Architecture](showcase_patterns.md) | interfaces, callbacks, tagged unions, state machines, cleanup, guards, generators, contracts, distinct types | F65–F74, F81–F82, F86–F87 | 0 |
| 3 | [Low Level](showcase_low_level.md) | registers, network headers, bit tricks, tagged pointers, bit structs | F75–F80, F85 | 0 |

## To tackle

Nothing open: every showcase finding is settled.

The kinds and verdicts are those of the [Stress Test](stress.md), with
one more: **Missing**, for a common use Hen has no way to write yet.

```{toctree}
:hidden:

showcase_data
showcase_patterns
showcase_low_level
```
