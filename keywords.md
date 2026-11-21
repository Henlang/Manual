# Keywords and Symbols

A quick reference to every reserved word and symbol in this manual.

## Keywords

| Keyword  | Used for | See |
|----------|----------|-----|
| `and`    | combine conditions | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `as`     | bind a constant, name a module | [Macro Programming](macro.md#constants-and-type-aliases) |
| `cast`   | convert a value, map a struct, or describe unknown memory | [Casting](cast.md) |
| `coroutine` | procedure that keeps its state between calls | [Procedures](procedure.md#coroutines) |
| `else`   | the other branch | [Control Flow](control_flow.md#if) |
| `defer`  | run at the end of the procedure | [Procedures](procedure.md#defer) |
| `enum`   | set of allowed values | [Enums](enum.md) |
| `from`   | name the binary in `# import label` | [Compiler Instructions](compiler_instructions.md#import-label) |
| `if`     | branch on a condition | [Control Flow](control_flow.md#if) |
| `isdef`  | test whether a name is defined | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `offset` | move a pointer, or reach into an array or struct | [Pointers](pointer.md#pointer-arithmetic) |
| `of`     | give context to the expression before it | [Ranges](range.md#changing-the-step-with-of) |
| `or`     | either condition; in an enum, join a label and a literal | [Enums](enum.md#labels-and-literals-together) |
| `proc`   | declare a procedure | [Procedures](procedure.md#naming-a-procedure) |
| `ptrof`  | address of a variable or value | [Pointers](pointer.md) |
| `return` | return a value from a procedure | [Procedures](procedure.md#when-return-is-needed) |
| `not`    | negate a condition | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `set`    | the value chosen by `which` or a `try` block | [Control Flow](control_flow.md#choosing-a-value-set) |
| `sizeof` | size of a type or value | [Macro Programming](macro.md#macro-keywords) |
| `struct` | group of members | [Complex Types](complex_types.md#struct) |
| `try`    | handle an error | [Error Handling](error_handling.md#handling-an-error-try) |
| `then`   | single statement `if` or procedure | [Control Flow](control_flow.md#single-statement-form) |
| `type`   | declare a type name | [Macro Programming](macro.md#constants-and-type-aliases) |
| `typeof` | type of a value | [Macro Programming](macro.md#macro-keywords) |
| `union`  | members sharing storage | [Complex Types](complex_types.md#union) |
| `var`    | infer the exact type | [Variables](variable.md#type-inference) |
| `which`, `when` | choose by value, like `switch` | [Control Flow](control_flow.md#which-and-when) |
| `Var`    | infer the high-level type | [High-Level Types](high_level_types.md#var-and-var) |
| `yield`  | hand back a value and save the coroutine's state | [Procedures](procedure.md#coroutines) |

:::{note}
Removed keywords: `none` (use `void(_)`), `def` (now `isdef`), `is`, `begin`,
`end`, `errn` (use [`Error`](error_handling.md)) and `rsrc` (use [`.track`](attribute.md#tracking-resources)).
`macro` is gone: `macro foo();` is now `# run foo();` and `macro if` is now
`# run if`. `# automation` is now `# macro object`.
`# include` is now `# import`, and `# import file data` is now
`# import binary`.
:::

:::{note}
`main` is not a keyword, but the label is treated specially, as in C. See
[Procedures](procedure.md#main).
:::

## Type names

| Name | Meaning | See |
|------|---------|-----|
| `sNNN` | signed integer, `NNN` bits wide | [Primitive Types](primitive_types.md#integers) |
| `uNNN` | unsigned integer | [Primitive Types](primitive_types.md#integers) |
| `bNNN` | boolean | [Primitive Types](primitive_types.md#booleans) |
| `rNNN` | real number | [Primitive Types](primitive_types.md#real-numbers) |
| `dNNN` | raw data | [Primitive Types](primitive_types.md#raw-data) |
| `void` | special type | [Special Types](other_types.md) |
| `Error` | built-in error struct (high-level) | [Error Handling](error_handling.md#the-error-type) |
| `ArrayView` | a view into an array | [High-Level Types](high_level_types.md) |
| `<type T>`, `Box<sint>` | template | [Templates](template.md) |
| `&Error` | may return an error | [Error Handling](error_handling.md#returning-an-error) |
| `sint`, `uint`, `real`, `bool`, `data` | type defaults (not built in) | [Platforms and Features](platform.md#type-defaults) |
| `[10 sint]`, `[_ sint]`, `[? sint]`, `[sint]` | static array | [Static Arrays](array.md) |
| `^sint`, `^void` | pointer | [Pointers](pointer.md) |
| `Array<T>`, `Pointer<T>`, `Allocator` | high-level types | [High-Level Types](high_level_types.md) |

## Compiler instructions

| Instruction | Meaning | See |
|-------------|---------|-----|
| `# --` | comment | [Comments](comment.md) |
| `# -- !` | documentation comment | [Comments](comment.md#documentation-comments) |
| `# import module` | use a module | [Modules](module.md) |
| `# import file` | insert a source file | [Compiler Instructions](compiler_instructions.md#import-file) |
| `# import data` | embed a string as data | [Compiler Instructions](compiler_instructions.md#import-data) |
| `# import binary` | embed a file as data | [Compiler Instructions](compiler_instructions.md#import-binary) |
| `# import if` | code generation | [Compiler Instructions](compiler_instructions.md#import-if-code-generation) |
| `# line set` | set the line number | [Compiler Instructions](compiler_instructions.md#line) |
| `# feature` | request a feature | [Platforms and Features](platform.md#features) |
| `# redefine` | redefine a type default | [Platforms and Features](platform.md#redefining-a-type-default) |
| `# print` | print while compiling | [Compiler Instructions](compiler_instructions.md#print) |
| `# error` | stop compilation | [Compiler Instructions](compiler_instructions.md#error) |
| `# address` | literal memory address | [Compiler Instructions](compiler_instructions.md#address) |
| `# import label` | a label from an external binary | [Compiler Instructions](compiler_instructions.md#import-label) |
| `# run`, `# run if` | run code while compiling | [Macro Programming](macro.md#running-logic-at-compile-time) |
| `# inherit` | place another struct's members inside this one | [Complex Types](complex_types.md#inheriting-a-struct) |
| `# macro object` | object automation: data with its methods | [Automations](automation.md#object-automations) |
| `# macro proc` | procedure automation: one name, several procedures | [Automations](automation.md#procedure-automations) |
| `# .init`, `# .quit` | start and stop an automation | [Automations](automation.md#starting-and-stopping) |
| `# .method` | something an automation can call | [Automations](automation.md#methods) |
| `# .public` | a member reachable from outside | [Automations](automation.md#data-is-private) |
| `# .match` | how an enum compares its values | [Enums](enum.md#enums-of-other-types) |
| `# .call` | the procedures behind a procedure automation | [Automations](automation.md#procedure-automations) |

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
| `{1, 2, 3}` | array values | [Static Arrays](array.md#declaring-and-initializing) |
| `.[4]=` | set one element (or a range of them) | [Static Arrays](array.md#picking-out-elements) |
| `...` | all the remaining elements | [Static Arrays](array.md#picking-out-elements) |
| `^` | pointer type | [Pointers](pointer.md) |
| `:` after a pointer | the pointer itself, not its value | [Pointers](pointer.md#the-pointer-and-its-value) |
| `Pos(d)` | type cast | [Casting](cast.md#type-casts) |
| `() {}` | procedure | [Procedures](procedure.md#the-core-procedure) |
| `$0` `$1` `$-1` | return value, parameter, error, by position | [Procedures](procedure.md#reaching-values-by-number) |
| `\|` | pipe, between pure procedures | [Procedures](procedure.md#piping) |
| `_` as a member | unnamed member, or skip when destructuring | [Destructuring](destructuring.md) |
| `var { }` `var ${ }` | destructuring, by order and by name | [Destructuring](destructuring.md) |
| `"text" 0` | room for a terminating zero | [Static Arrays](array.md#strings-in-arrays) |
| `?` in array brackets | length unknown | [Pointers](pointer.md#arrays-of-unknown-length) |
| `5e10` | real with an exponent | [Literals](literal.md#exponents) |
