# High-Level Types

Pointers, resources, and the containers that hold them are **high-level by
default**: what the compiler knows about them can travel with the value
into the running program, so safety is checked there too where the
compiler could not prove it. `Raw<T>` gives the same type in the plain
layout C uses.

Numbers, booleans, `data`, and structs and arrays made only of them, are
plain: exactly their bytes, as in C.

| Written | C layout |
|---------|----------|
| `^sint` | `Raw<^sint>` |
| `%sint` | `Raw<%sint>` |
| `^[? sint]` | `Raw<^[? sint]>` |
| `sint` | `sint` is already plain |

Settings for a pointer or a resource, such as
`.ro`, `.align` or `.rel_proc`, are [attributes](attribute.md).

## The hidden cell

A high-level value has a **hidden cell**: a small piece of memory beside
it, managed by the compiler. It keeps what the compiler could not prove
while compiling:

- whether a [resource](resources.md) is held, has moved, or was released;
- the length of an array that a pointer points at;
- what a [share](resources.md#sharing) is a share of, and whether it may
  write.

```hen
%sint x = rsrc_acquire(20);    # -- x has a cell: held
%sint y = x;                   # -- x's cell: moved
```

A share refers to its owner's cell, so it sees a move or a release at
once, and a failed check [aborts](error_handling.md#aborts) with a message
saying what was used, and where it was released.

The cell follows a few rules:

- **It lives where the owner lives**: on the stack for a local, or inside
  the heap memory that holds the owner. It does not move when the owner
  moves on; it records the move instead.
- **It is small**: at most 8 bytes beside the value, 16 where really
  needed, with room kept for later use. The compiler sizes it for the
  target.
- **It costs nothing where it is not needed.** Inside a module, the
  compiler removes every cell, and every check, that it can prove is not
  needed. In most code, that is all of them.

What the cell holds, and how, is not part of the language. Only what it
does is.

An [array](array.md) of plain values, `[10 sint]`, needs no cell: its
length is part of its type. A pointer to an array of unknown length,
`^[? sint]`, keeps the length in its cell, and every index through it is
checked.

## The return context

A procedure has one more hidden parameter: its **return context**. The
caller reserves room for what the procedure returns, cells included, and
passes it in. A result made inside the procedure is built straight into
the caller's room.

This is how a procedure returns a resource, or a
[share](resources.md#what-a-result-depends-on), without it outliving the
scope it was made in.

C compilers do the same for a returned struct. Like the cell, the return
context is removed wherever the compiler can do without it.

## Raw: the C layout

`Raw<T>` is `T` with no hidden cell: exactly the bytes C would have.
`Raw<Varg>` is C's `...` in a C signature
([Variable arguments](procedure.md#variable-arguments)). There is no
`Raw<union>`: mark the union [`@(.untag)`](union.md#leaving-the-tag-out)
for the C layout.

```hen
Raw<^void> p;           # -- a plain C pointer
Raw<%^void> q;          # -- a plain C pointer, and still a resource
Raw<%sint> fd;          # -- a plain number, and still a resource
```

The compiler **still tracks** a `Raw` value while compiling, as it does
any other. It only has nothing to check while running. So anything the
compiler cannot prove about a `Raw` value is a compile error, where the
high-level type would have been checked while running:

```hen
Raw<%sint> x = sopen();
if ready then sclose(x);    # -- compile error: x is uncertain, and Raw has no cell
```

`Raw(...)` converts a value to its C layout. The tracking goes on:

```hen
Raw<%^void> r = Raw(foo());    # -- still a resource, still to be released
```

### Where Raw is required

`Raw` is written where the layout is a contract with code outside Hen:

| Where | Example |
|-------|---------|
| an exported signature | `proc bar as () Raw<%^void>` |
| a struct whose layout is fixed: exported, used by C, or `.pack` | `Raw<^Node> next;` |
| a [foreign procedure](resources.md#foreign-procedures)'s signature | `# import label "free": proc c_free as (Raw<%^void> p);` |

A high-level type in any of them is a compile error. To export a
procedure written with high-level types, wrap it in one written with
`Raw`:

```hen
proc foo as () %^void { ... }

proc bar as () Raw<%^void> {
    return Raw(foo());
}

# export label bar;
```

An exported signature is generated exactly as written. Inside the module,
the compiler is free to drop cells and return contexts from every other
call.

## Other high-level types

Some high-level types have no C form:

| Type | Is |
|------|----|
| `Error` | an error, with a hidden "was returned" flag; see [Error Handling](error_handling.md) |
| `Anything` | a pointer to a value of any type, with the name of that type; see [Anything](#anything) |

A [coroutine](procedure.md#coroutines) is a high-level procedure.

### Anything

An `Anything` holds a pointer to a value of any type, and a **type id**
for that type. Use `^Anything` where C
would use `void *` for "whatever implements this": the type is erased for
the code in between, but not lost.

```hen
type Writer as struct {
    ^Anything self;
    proc<(^Anything, @(.ro) ^[? data]) sint> write;
};

proc file_write as (^Anything self, @(.ro) ^[? data] text) sint {
    ^File f = cast(self);    # -- checked while running: self must hold a File
    ...
}

Anything i = {ptrof(log_file)};    # -- the type id of File is filled in
Writer w = {ptrof(i), file_write};
```

The type id is a hash of the type's [full name](module.md#naming-a-project),
the name [`strof`](compile_time.md#strof) gives, worked out while
compiling. Only the number is kept, a few bytes; the name itself is not
stored in the program. The compiler fills the id in, and it cannot be
written by hand.

Getting the value back is always a cast you write. The cast compares the
id of the type asked for with the one recorded, a single comparison of
two numbers, and aborts if they differ. No `.trust` is needed: it is
checked.

Code in another binary, such as a plugin loaded while the program runs,
gets the same id for a type when it is built from the same declaration:
it imports the module that declares the type. Hen does not protect a
program from a plugin it should not trust: load only plugins you have
verified.

A resource, or a value that holds one, does not go into an `Anything`:
convert it to `Raw<>` first, and own the risk.

A number or an `Anything` is an address with no length, so casting it to
`^[n T]` or `^[? T]` is a compile error. Only `Raw<^[? T]>`, wrapped in
`Raw`, may be made from a number or an `Anything` for unknown-length
memory, with the programmer owning the risk.

## var

`var` infers the exact type of the value. A pointer or a resource is
high-level by default, so `var` gives the high-level type, with its
cell; a `Raw` value stays `Raw`:

```hen
var p = ptrof(x);     # -- ^sint: high-level, with its cell
var r = Raw(p);       # -- Raw<^sint>
```

## Choosing

| | High-level (default) | `Raw` |
|-|----------------------|-------|
| Size | the value, plus a cell where needed | exactly the value |
| Checked while compiling | yes | yes |
| Checked while running | where the compiler could not prove it | never: unprovable is a compile error |
| Best for | everything inside Hen | exports, foreign procedures, fixed layouts |

:::{seealso}
- [Resources and Ownership](resources.md)
- [Pointers](pointer.md)
- [Static Arrays](array.md#exporting-an-array)
- [Variables](variable.md#type-inference)
- [Working with C](foreign.md)
:::

:::{admonition} To be written
:class: todo

- The settings the long forms take.
- The full list of high-level types.
:::
