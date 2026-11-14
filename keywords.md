# Keywords and Symbols

A quick reference to every reserved word and symbol in this manual.

## Keywords

| Keyword  | Used for | See |
|----------|----------|-----|
| `and`    | combine conditions | [Macro Programming](macro.md#testing-whether-a-name-exists) |
| `as`     | bind a constant | [Macro Programming](macro.md#constants-and-type-aliases) |
| `begin`  | open a `macro if` block | [Macro Programming](macro.md#macro-if) |
| `def`    | test whether a name is defined | [Macro Programming](macro.md#testing-whether-a-name-exists) |
| `else`   | the other branch | [Macro Programming](macro.md#macro-if) |
| `end`    | close a block | [Control Flow](control_flow.md#if) |
| `enum`   | set of named values | [Complex Types](complex_types.md#enum) |
| `if`     | branch on a condition | [Control Flow](control_flow.md#if) |
| `is`     | test a type | [Macro Programming](macro.md#macro-keywords) |
| `macro`  | run a construct at compile time | [Macro Programming](macro.md) |
| `none`   | leave a variable uninitialized | [Variables](variable.md#uninitialized-variables) |
| `not`    | negate a condition | [Macro Programming](macro.md#testing-whether-a-name-exists) |
| `sizeof` | size of a type or value | [Macro Programming](macro.md#macro-keywords) |
| `struct` | group of members | [Complex Types](complex_types.md#struct) |
| `then`   | open an `if` block | [Control Flow](control_flow.md#if) |
| `type`   | declare a type name | [Macro Programming](macro.md#constants-and-type-aliases) |
| `typeof` | type of a value | [Macro Programming](macro.md#macro-keywords) |
| `union`  | members sharing storage | [Complex Types](complex_types.md#union) |
| `var`    | infer a type, or declare a constant | [Variables](variable.md#type-inference) |

## Type names

| Name | Meaning | See |
|------|---------|-----|
| `sNNN` | signed integer, `NNN` bits wide | [Primitive Types](primitive_types.md#integers) |
| `uNNN` | unsigned integer | [Primitive Types](primitive_types.md#integers) |
| `bNNN` | boolean | [Primitive Types](primitive_types.md#booleans) |
| `rNNN` | real number | [Primitive Types](primitive_types.md#real-numbers) |
| `dNNN` | raw data | [Primitive Types](primitive_types.md#raw-data) |
| `void`, `data`, `rsrc`, `errn` | special types | [Special Types](other_types.md) |

## Symbols

| Symbol | Meaning | See |
|--------|---------|-----|
| `# --` | comment | [Comments](comment.md) |
| `# -- !` | documentation comment | [Comments](comment.md#documentation-comments) |
| `# name` | compiler instruction | [Compiler Instructions](compiler_instructions.md) |
| `@( )` | attributes | [Attributes](attribute.md) |
| `0x` `0b` `0o` `0u` `0c` | literal prefixes | [Literals](literal.md) |
| `\f" "` | format string | [Literals](literal.md#format-strings) |
| `^` `[ ]` | pointer and array (under design) | [Special Types](other_types.md#pointers-and-arrays) |
