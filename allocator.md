# Allocators

An allocator hands out memory and takes it back. In Hen, an allocator is
an [object automation](object.md): a `# macro object` whose procedures
hand out memory. You write your own, or use one the standard library
defines for you. Like every object, an allocator is a resource, and it is
taken down at the end of its scope.

## Two ways to get memory

| Way | Gives |
|-----|-------|
| the `memory` module | raw memory: `alloc` and `free`, nothing more |
| an allocator | memory handed out and taken back by the allocator's own procedures |

```hen
# import module "memory" as mem;

%^void p = mem.alloc(64);    # -- raw memory: a resource
mem.free(p);
```

Raw memory is still a tracked resource. The compiler still checks that it
is freed. If `mem.alloc` cannot give the memory, the program aborts.

## Writing an allocator

An arena: one block, handed out in pieces, freed together.

```hen
# macro object Arena
{
    %^[? u008] block;
    u064 used;

    # .state {
        .init (u064 size) {
            block = @(.trust) cast(mem.alloc(size));
            used = 0;
        }

        .quit () {
            mem.free(block);                         # -- every piece, at once
        }
    }

    # .public proc alloc as (u064 n) ^[? u008] {
        ^[? u008] p = ptr_offset(block, used);       # -- an rw share of block
        used += n;
        return p;                                    # -- past the end: aborts
    }
}

() {
    Arena tmp = Arena(4096);
    ^[? u008] a = tmp.alloc(16);
    ^[? u008] b = tmp.alloc(16);
    a^[0] = 1;
}    # -- tmp quits: the block, and every piece, freed here
```

Each piece is a [share](resources.md#pointers-worked-out-from-a-resource)
of the block, so it cannot outlive the arena.

## Memory released for you: .auto_rel and .rel_proc

A procedure that hands out memory to be given back one piece at a time
marks its result with `.rel_proc`, the procedure that gives it back.
With `.auto_rel` too, the variable that receives it is released at the
end of its scope, as if it were marked
[`.auto_rel`](resources.md#every-resource-must-be-released) itself:

```hen
# macro object Heap
{
    # .public proc alloc as (u064 n) @(.auto_rel, .rel_proc=free) %^[? u008] {
        return @(.trust) cast(mem.alloc(n));
    }

    # .public proc free as (%^[? u008] p) {
        mem.free(p);
    }
}

() {
    Heap heap = Heap();
    %^[? u008] buf = heap.alloc(64);    # -- released for you, with heap.free
}    # -- buf freed first, then heap quits
```

Only a variable declared with the call as its value takes it. Assigned to
a variable that already exists, the result keeps that variable's own
attributes.

`.rel_proc` names a procedure of the same object, and it is called on the
object that gave the memory. The memory is tied to that object: it
cannot outlive it.

## Allocators in the standard library

| Object | Is |
|--------|----|
| `HeapAllocator` | memory from the heap, each piece released for you |
| `HeapArenaAllocator` | an arena on the heap: many pieces, freed together |
| `StackAllocator` | a fixed block on the stack, freed in reverse order |

They are ordinary objects: what they do can be read in the library, and
an allocator of your own works the same way.

## When memory runs out

`mem.alloc` aborts. An allocator decides for itself: its procedure can
abort, or return an [error](error_handling.md) for the caller to handle.

:::{seealso}
- [Object Automations](object.md)
- [Resources](resources.md)
- [Pointers](pointer.md)
:::
