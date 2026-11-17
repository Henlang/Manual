# Glossary

The manual uses each of these words for one thing only.

## Time

Compile time
: While the compiler is turning source code into a program.
  [Macro programming](macro.md) and
  [compiler instructions](compiler_instructions.md) happen here.

Runtime
: While the compiled program is running. The compiler is no longer involved.

## Types

Built-in type
: A sized type the language defines, such as `s032` or `r064`. See
  [Primitive Types](primitive_types.md).

Type default
: A name such as `sint` or `real` that the compiler maps to a built-in type
  for the platform. See [Platforms and Features](platform.md#type-defaults).

Low-level type
: A type that is exactly its data and nothing more, like its C equivalent.
  `[10 sint]` and `^sint` are low-level types.

Dynamic type
: A built-in type that keeps, inside the compiled program, the information
  the compiler tracked about a low-level type. `Array` and `Pointer` are
  dynamic types. See [Dynamic Types](dynamic_types.md).

Dynamic equivalent
: The dynamic type that matches a low-level type. `Array<sint>` is the
  dynamic equivalent of `[sint]`.

Equivalent types
: A low-level type and its dynamic equivalent. The compiler converts between
  them automatically.

:::{important}
"Dynamic" never means "at runtime" in this manual. It is used only for
dynamic types. For things that happen while the program runs, the word is
always "runtime".
:::

## Memory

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

Resource
: Something the compiler tracks for you during compilation, such as a
  pointer or a handle that must be released. See
  [Special Types](other_types.md#rsrc-resources).

## Text

Character
: One symbol of text, written `0c"A"`. It is a string with a
  single-character rule enforced.

Grapheme
: What a reader sees as one symbol. It can be made of several unicode code
  points.

:::{seealso}
[Keywords and Symbols](keywords.md) for the words and symbols of the
language itself.
:::
