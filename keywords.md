# Keywords and Symbols

A quick reference to every reserved word and symbol in this manual.

## Keywords

| Keyword  | Used for | See |
|----------|----------|-----|
| `and`    | combine conditions | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `as`     | bind a constant, name a module | [Macro Programming](macro.md#constants-and-type-aliases) |
| `else`   | the other branch | [Control Flow](control_flow.md#if) |
| `enum`   | set of named values | [Complex Types](complex_types.md#enum) |
| `if`     | branch on a condition | [Control Flow](control_flow.md#if) |
| `isdef`  | test whether a name is defined | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `macro`  | run a construct at compile time | [Macro Programming](macro.md#running-logic-at-compile-time) |
| `of`     | give context to the expression before it | [Ranges](range.md#changing-the-step-with-of) |
| `not`    | negate a condition | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `sizeof` | size of a type or value | [Macro Programming](macro.md#macro-keywords) |
| `struct` | group of members | [Complex Types](complex_types.md#struct) |
| `then`   | single statement `if` | [Control Flow](control_flow.md#single-statement-form) |
| `type`   | declare a type name | [Macro Programming](macro.md#constants-and-type-aliases) |
| `typeof` | type of a value | [Macro Programming](macro.md#macro-keywords) |
| `union`  | members sharing storage | [Complex Types](complex_types.md#union) |
| `var`    | infer a type | [Variables](variable.md#type-inference) |

:::{note}
Removed keywords: `none` (use `void(_)`), `def` (now `isdef`), `is`, `begin`
and `end`. `# include` is now `# import`.
:::

## Type names

| Name | Meaning | See |
|------|---------|-----|
| `sNNN` | signed integer, `NNN` bits wide | [Primitive Types](primitive_types.md#integers) |
| `uNNN` | unsigned integer | [Primitive Types](primitive_types.md#integers) |
| `bNNN` | boolean | [Primitive Types](primitive_types.md#booleans) |
| `rNNN` | real number | [Primitive Types](primitive_types.md#real-numbers) |
| `dNNN` | raw data | [Primitive Types](primitive_types.md#raw-data) |
| `void`, `rsrc`, `errn` | special types | [Special Types](other_types.md) |
| `sint`, `uint`, `real`, `bool`, `data` | type defaults (not built in) | [Platforms and Features](platform.md#type-defaults) |

## Compiler instructions

| Instruction | Meaning | See |
|-------------|---------|-----|
| `# --` | comment | [Comments](comment.md) |
| `# -- !` | documentation comment | [Comments](comment.md#documentation-comments) |
| `# import module` | use a module | [Modules](module.md) |
| `# import file` | insert a source file | [Compiler Instructions](compiler_instructions.md#import-file) |
| `# import data` | insert raw data | [Compiler Instructions](compiler_instructions.md#import-data) |
| `# import if` | code generation | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `# line set` | set the line number | [Compiler Instructions](compiler_instructions.md#line) |
| `# feature` | request a feature | [Platforms and Features](platform.md#features) |
| `# redefine` | redefine a type default | [Platforms and Features](platform.md#redefining-a-type-default) |
| `# print` | print while compiling | [Compiler Instructions](compiler_instructions.md#print) |
| `# error` | stop compilation | [Compiler Instructions](compiler_instructions.md#error) |

## Symbols

| Symbol | Meaning | See |
|--------|---------|-----|
| `{ }` | block | [Control Flow](control_flow.md#block-form) |
| `@( )` | attributes | [Attributes](attribute.md) |
| `void(_)` | uninitialized value | [Variables](variable.md#uninitialized-variables) |
| `0x` `0b` `0o` `0u` `0c` | literal prefixes | [Literals](literal.md) |
| `_` in a number | digit separator | [Literals](literal.md#underscores) |
| `""" """` | block string | [Literals](literal.md#block-strings) |
| `\r" "` | raw string | [Literals](literal.md#raw-strings) |
| `\f" "` | format string | [Literals](literal.md#format-strings) |
| `\c[ ]` | character from escape sequence, inside a string | [Literals](literal.md#character-from-escape-sequence) |
| `..` `..=` `..<` `..>` | range | [Ranges](range.md) |
| `^` `[ ]` | pointer and array (under design) | [Special Types](other_types.md#pointers-and-arrays) |
