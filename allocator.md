# Allocators

An allocator hands out memory and takes it back. In Hen, an allocator is an
[object automation](automation.md) that builds on one of the built-in
allocator types. Memory from an allocator is a
[resource](attribute.md#tracking-resources): the compiler tracks it, and
the allocator decides what happens to it.

:::{admonition} Design note
:class: design

Allocators are being designed now. This page holds what is decided. The
proposals are in [Design Notes](design_notes.md#allocators-the-base-allocator).
:::

## Two ways to get memory

| Way | Gives |
|-----|-------|
| the `memory` module | raw memory: `alloc` and `free`, nothing more |
| an allocator | memory looked after by the allocator: it reacts to events, such as an index past the end |

```hen
# import module "memory" as mem;

^void p = mem.alloc(64);    # -- raw memory
mem.free(p);
```

Raw memory is still a tracked resource. The compiler still checks that it
is freed. What it does not get is the allocator's automatic support.

## The built-in allocator types

| Type | Is |
|------|----|
| `Allocator` | the rawest base. Nothing is defined: you write every part |
| `HeapAllocator` | memory from the heap, ready to use |
| `StackAllocator` | memory from the stack, ready to use |
| `HeapArenaAllocator` | an arena on the heap: many allocations, freed together, ready to use |

The last three can be used as they are, or
[inherited](automation.md#data-is-private) to build on them or override
parts of them.

```hen
# macro object MyAllocator
    # inherit Allocator
{
    # -- every part written here
}
```

## Handlers: what does the work

`# .handler` names the procedure that does each job.

```hen
# .handler alloc alloc;    # -- the procedure that allocates
# .handler get get;        # -- reads an element
# .handler set set;        # -- writes an element
# .handler free quit;      # -- frees: here, a procedure named quit
```

The first word is the job. The second is the procedure that does it.

## Events: what happens when

`# .event` says what the allocator does when something happens to memory it
gave out.

```hen
# .event overflow extend();    # -- an index past the end: grow the memory
```

`HeapAllocator` and the other ready-made allocators already define some
events.

:::{seealso}
- [Automations](automation.md)
- [Pointers](pointer.md)
- [Attributes](attribute.md#tracking-resources) for resource tracking.
- [High-Level Types](high_level_types.md)
:::
