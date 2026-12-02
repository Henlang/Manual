# Glossary

The words this manual uses, and what each one means.

## Time

Compile time
: While the compiler is turning source code into a program.
  [Compile-time code](compile_time.md) and
  [compiler instructions](compiler_instructions.md) happen here.

Runtime
: While the compiled program is running. The compiler is no longer involved.

Dynamically
: At runtime. Something that happens dynamically happens while the program
  runs.

## Types

Built-in type
: A sized type the language defines, such as `s032` or `r064`. See
  [Primitive Types](primitive_types.md).

Command file
: A file that lists compiler options, one per line, given to the compiler
  as `hen @build.txt`. See [Platforms](platform.md#a-command-file).

Type default
: A name such as `sint` or `real` that the compiler maps to a built-in type
  for the platform. See [Platforms and Features](platform.md#type-defaults).

Low-level type
: A type that is exactly its data and nothing more, like its C equivalent.
  `[10 sint]` and `^sint` are low-level types.

High-level type
: A built-in type that keeps, inside the compiled program, the information
  the compiler tracked about a low-level type. `Array` and `Pointer` are
  high-level types. See [High-Level Types](high_level_types.md).

High-level equivalent
: The high-level type that matches a low-level type. `Array<sint>` is the
  high-level equivalent of `[sint]`.

Equivalent types
: A low-level type and its high-level equivalent. The compiler converts
  between them automatically.

Re-declaration cast
: `Resource: x;` or `Var: x;`: the same variable as its high-level type
  until the end of the scope, cast back automatically. Only ever goes up
  to the high-level type, never down. See
  [Casting](cast.md#re-declaration-cast).

Initializer
: A type's name and braces, `sint{5}`: a value of that type made from what
  is in the braces. With one value of a related type, it converts it, like
  a cast. See [Casting](cast.md#initializing-with-a-type).

Base type
: The struct written after `as` in `type MyError as Error { }`. It is
  inherited as if `# inherit` were the first member. See
  [Structs](struct.md#naming-a-base-type).

Bit field
: A struct member smaller than a byte. The compiler packs neighbouring ones
  into as few bytes as it can. See
  [Structs](struct.md#bit-fields).

Wrap
: On overflow, carry on from the other end of the type's range. Asked for
  on a `Number` with `@(.wrap)`. See
  [Operators](operator.md#integer-overflow).

Inherit
: Place the members of one struct directly inside another, with
  `# inherit`. Nothing happens at runtime. See
  [Structs](struct.md#inheriting-a-struct).

Automation
: Glue code the compiler writes for you, declared with `# macro`. See
  [Macro Automations](automation.md).

Object automation
: Data tied to the procedures that act on it, with how to start and stop
  it. Declared with `# macro object`.

Procedure automation
: One name for several procedures with different parameters. Declared with
  `# macro procedure`.

Method
: A procedure that is called on an object automation, as `value.method()`.

Destructuring
: Taking a struct apart into separate variables, by order with `var { }` or
  by name with `var ${ }`. See [Destructuring](destructuring.md).

Match procedure
: The pure procedure an enum of a non-integer type uses to compare its
  values. See [Enums](enum.md#enums-of-other-types).

Tagged union
: A union with a hidden field recording which member is in use. Hen unions
  are tagged unless marked `@(.untag)`.

Template
: A type or procedure with a placeholder, such as `<type T>`, filled in
  where it is used. See [Templates](template.md).

## Errors

Error
: The built-in struct for errors, holding one 32-bit `code`. See
  [Error Handling](error_handling.md).

Abort
: Stopping the program at once, when it meets something it cannot carry on
  from, such as an unhandled error or an index outside an array. Nothing is
  cleaned up. See
  [Error Handling](error_handling.md#aborts).

## Memory

Byte order
: The order a number's bytes are stored in. **Little endian** puts the
  lowest byte first, **big endian** the highest. See
  [Platforms](platform.md#predefined-values).

Static array
: An array whose size is fixed when it is declared. See
  [Static Arrays](array.md).

Storage array
: A static array declared in the top scope of a module. It lives in the
  program's storage (`.bss` or `.data`).

Stack array
: A static array declared in a procedure. It lives on the stack.

Unit
: A single value, as opposed to an array of values.

Pointer
: An address to something else. See [Pointers](pointer.md).

Dereference
: Reach the value a pointer points to, written `px^`. A pointer declared
  `^sint px^` dereferences **automatically**: its name means the value.
  See [Pointers](pointer.md#automatic-dereference).

Resource
: A number with an action behind it: something acquired that must be
  released, such as heap memory or an open file. Written `%sint`, or
  `Resource<sint>` to keep its state at runtime. See
  [Resources and Ownership](resources.md).

Owner, borrower
: The one name that releases a resource, and a name it is lent to for a
  while. Assigning or passing moves ownership; `rsrc_borrow` lends to
  readers, `rsrc_share` to one writer. See
  [Owners and moves](resources.md#owners-and-moves) and
  [Borrowing and sharing](resources.md#borrowing-and-sharing).

Allocator
: An object automation that hands out memory and reacts to what happens to
  it, through handlers and events. See [Allocators](allocator.md).

Constant
: A name bound with `as`: its value never changes. A pointer bound with
  `as` always points at the same place. See
  [Variables](variable.md#constants).

Read-only
: Data that cannot be changed through a pointer marked `@(.ro)`. See
  [Pointers](pointer.md#constant-pointers-and-read-only-data).

Information loss
: Passing a value somewhere that cannot hold everything the compiler knows
  about it. The compiler reports it unless it is made explicit with
`@(.reduce) cast`.
  See [Memory Safety](memory_safety.md#losing-information).

Source of truth
: Whoever the compiler believes about a value. Normally the compiler itself;
  after `@(.trust) cast`, you. See [Pointers](pointer.md#pointer-to-void).

## Control

Loop
: Code that runs again and again: `for` over a known range, `loop` while a
  condition holds. See [Loops](loop.md).

Label
: In code, a name for a place, a loop or a block, used by `goto`, `break`,
  `continue` and `defer`. See [Loops](loop.md#labels). Not the same as a
  label in `# import label`, which is a name in a binary.

## Procedures

Procedure
: A small block of code that can be run, written `() {}`. See
  [Procedures](procedure.md).

Regular procedure
: A procedure with no restrictions. It can reach global state and call any
  procedure.

Seal procedure
: A procedure that reaches global variables only through its parameters.
  Marked `@(.seal)`.

Pure procedure
: A procedure that behaves like a mathematical function: same parameters,
  same result, nothing else changed. Marked `@(.pure)`.

Procedure pointer
: A variable that holds a procedure's address. `proc` itself is one. See
  [Procedures](procedure.md#procedure-pointers).

Procedure table
: A struct of procedure pointers. Drivers fill one in so the rest of the
  system can call them without knowing which driver it is.

Variable arguments
: Any number of arguments of any type, taken with `varg`, like C's `...`.

Coroutine
: A procedure that saves its state at each `yield` and carries on from
  there on the next call. It is a high-level procedure.

## Text

Code string
: Hen code written between backticks, such as `` `+` ``: a token, some
  syntax or a full procedure. Only used where the compiler asks for one. See
  [Literals](literal.md#code-strings).

Character
: One symbol of text. Hen has no character type or literal: `0c"A"` turns
  text into numbers. See [Literals](literal.md#text-as-numbers-0c).

Grapheme
: What a reader sees as one symbol. It can be made of several unicode code
  points.

:::{seealso}
[Keywords and Symbols](keywords.md) for the words and symbols of the
language itself.
:::
