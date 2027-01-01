# High-Level Types

Pointers, resources, and the containers that hold them are **high-level by
default**: what the compiler knows about them can travel with the value
into the running program, so safety is checked there too where the
compiler could not prove it. `Raw<T>` gives the same type in the plain
layout C uses.

Numbers, booleans, `data`, and structs made only of them, are plain:
exactly their bytes, as in C.

| Written | C layout |
|---------|----------|
| `^sint` | `Raw<^sint>` |
| `%sint` | `Raw<%sint>` |
| `^[? sint]` | `Raw<^[? sint]>` |
| `[10 sint]` | `Raw<[10 sint]>` |
| a struct holding any of them, `Hold` | `Raw<Hold>` |
| `sint` | `sint` is already plain |

Settings for a pointer or a resource, such as
`.ro`, `.align` or `.rel_proc`, are [attributes](attribute.md).

## The hidden cell

A high-level value has a **hidden cell**: a small piece of memory beside
it, managed by the compiler. It keeps what the compiler could not prove
while compiling:

- whether a [resource](resources.md) is held, has moved, or was released;
- the length of an array, and of an array that a pointer points at;
- what kind of memory a pointer points into: the stack, the binary or the
  heap;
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
- **It is part of the size.** `sizeof` counts it, and always gives the
  same number for a type.
- **It costs nothing where nobody else sees it.** The compiler leaves the
  cell out of a local, a parameter or a result when it sees every use, and
  leaves out every check it can prove is not needed.

An index through a `^[? sint]` is checked against the length in its cell.

## Under the hood

A high-level type is a real struct that the compiler writes. Its name is
hidden: it cannot be written in Hen. **The value always comes last**, and
the cell just before it, so an address is always the address of the value.

| Written | Is the hidden type | In memory |
|---------|--------------------|-----------|
| `%T` | `Resource<T>` | its state, then the value |
| a struct, union or object that holds a resource | `Resource<T>` | its state, then its members |
| `^T` | `Pointer<T>` | the kind of memory it points into, then the address |
| `[n T]` | `Array<T>` | the count, then the elements |
| `[n [m T]]` | `MultiArray<T>` | every count, then all the elements |
| `^[n T]`, `^[? T]` | `ArrayPointer<T>` | the kind, the count, then the address of the first element |
| `^[n [m T]]`, `^[? [m T]]` | `MultiArrayPointer<T>` | the kind, every count, then the address of the first element |
| a tagged union | `Tag<T>` | the tag, then the member |

The state and the kind are one byte, with room up to the alignment of the
value. A count is a `uptr`. On a 64-bit target:

```hen
sizeof(%sint);          # -- 8: the state, a sint
sizeof(^sint);          # -- 16: the kind, an address
sizeof(^[? sint]);      # -- 24: the kind, the count, an address
sizeof([10 sint]);      # -- 48: the count, ten sint
sizeof(Raw<%sint>);     # -- 4
sizeof(Raw<^sint>);     # -- 8
sizeof(Raw<[10 sint]>); # -- 40
```

:::{warning}
`sizeof(a)` of an array is more than its elements. To give C the size of a
buffer, count the elements: `countof(a) * sizeof(data)`.
:::

- **What a pointer points at is only the value.** `^[10 sint]` leads to
  ten `sint`, with no count before them, and heap memory for
  `%^[n sint]` is `n * sizeof(sint)` bytes. A struct on the heap is whole:
  its members keep their cells.
- **An element is only its elements.** In `[4 [8 data]]`, the counts are
  in front of the whole.
- **Whole where others see it:** in heap memory, in a struct, in an
  exported variable, in an exported signature, and in a procedure called
  through a pointer.
- **Slim where only the compiler does:** a local variable, or a procedure
  called only in its own file.
- The length of an array is in its type, so the count is never read back.
  A variable at the top of a module that starts all zero keeps a zero
  there, and takes no room in the file.

`Error`, `Anything`, `Varg` and coroutines have layouts of their own.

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

`Raw<T>` is `T` with no hidden cell, all the way through: exactly the
bytes C would have. `Raw<Varg>` is C's `...` in a C signature
([Variable arguments](procedure.md#variable-arguments)).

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

### Raw structs and unions

`Raw<struct> { ... }` and `Raw<union> { ... }` declare a type in the C
layout. Every member must be plain or `Raw`: a high-level member is a
compile error. A `Raw<union>` has no tag, as with
[`@(.untag)`](union.md#leaving-the-tag-out).

```hen
type Packet as Raw<struct> {
    u032 kind;
    Raw<[16 data]> name;    # -- char name[16]
    Raw<^void> user;        # -- void *user
};

type Reading as Raw<union> {
    s032 whole;
    r032 part;
};
```

`Raw<Hold>`, of a struct that exists, is a new struct with the same
members, each one `Raw`. `Raw(h)` makes one from `h`, member by member,
and moves the resources in it. `cast` turns it back:

```hen
type Hold as struct { sint n; %sint fd; };

main {
    Hold h = {1, sopen()};
    Raw<Hold> r = Raw(h);    # -- h.fd moved into r
    Hold back = cast(r);     # -- and back
}
```

A pointer to one layout does not become a pointer to the other. Memory
that C made is in the C layout: keep it `Raw`.

### Where Raw is required

`Raw` is written where the layout is a contract with code outside Hen:

| Where | Example |
|-------|---------|
| an exported signature | `proc bar as () Raw<%^void>` |
| a struct whose layout is fixed: used by C, written to a file, or the registers of a chip | `Raw<struct> { Raw<^Node> next; }` |
| a variable of C's | `# import label "table": Raw<[8 s032]> table;` |
| a [foreign procedure](resources.md#foreign-procedures)'s signature | `# import label "free": proc c_free as @(.callconv("C")) (Raw<%^void> p);` |

A high-level type in what goes to C is a compile error. To export a
procedure written with high-level types, wrap it in one written with
`Raw`:

```hen
proc foo as () %^void { ... }

proc bar as () Raw<%^void> {
    return Raw(foo());
}

# export bar;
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
| Size | the value and its cell | exactly the value |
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

