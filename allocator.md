# Allocators

An allocator hands out memory and takes it back. In Hen, an allocator is
declared with its own macro, `# macro allocator`. Memory from a heap
allocator is a [resource](resources.md): the compiler tracks it, and the
allocator decides what happens to it. Memory from `StackAllocator` is
stack memory, which is not a resource: it goes when its scope ends.

:::{admonition} Design note
:class: design

Allocators are being redesigned around `# macro allocator`. This page
holds what is decided. Earlier proposals, on hold until then, are in
[Design Notes](design_notes.md#allocators-the-base-allocator).
:::

## Two ways to get memory

| Way | Gives |
|-----|-------|
| the `memory` module | raw memory: `alloc` and `free`, nothing more |
| an allocator | memory looked after by the allocator: it reacts to events, such as an index past the end |

```hen
# import module "memory" as mem;

%^void p = mem.alloc(64);    # -- raw memory: a resource
mem.free(p);
```

Raw memory is still a tracked resource. The compiler still checks that it
is freed. What it does not get is the allocator's automatic support. If
`mem.alloc` cannot give the memory, the program aborts.

## The built-in allocator types

| Type | Is |
|------|----|
| `Allocator` | the rawest base. Nothing is defined: you write every part |
| `HeapAllocator` | memory from the heap, ready to use |
| `StackAllocator` | memory from the stack, ready to use |
| `HeapArenaAllocator` | an arena on the heap: many allocations, freed together, ready to use |

The last three can be used as they are. A new allocator is declared with
`# macro allocator`:

```hen
# macro allocator MyAllocator
{
    # -- every part written here
}
```

:::{admonition} Work in progress
:class: todo

`# macro allocator` is still being designed: what goes inside it, and how
a new allocator reuses a built-in one.
:::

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
- [Procedure Automations](automation.md)
- [Pointers](pointer.md)
- [Attributes](resources.md) for resource tracking.
- [High-Level Types](high_level_types.md)
:::
