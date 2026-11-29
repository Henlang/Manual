# Keywords and Symbols

A quick reference to every reserved word and symbol in this manual.

## Keywords

| Keyword  | Used for | See |
|----------|----------|-----|
| `alignof` | alignment of a type | [Macro Programming](macro.md#macro-keywords) |
| `and`    | both conditions | [Operators](operator.md#logic) |
| `as`     | bind a constant, name a module | [Macro Programming](macro.md#constants-and-type-aliases) |
| `break`  | leave a loop, a `when`, or a labelled block | [Loops](loop.md#break-and-continue) |
| `cast`   | convert a value, map a struct, or describe unknown memory | [Casting](cast.md) |
| `coroutine` | procedure that keeps its state between calls | [Procedures](procedure.md#coroutines) |
| `continue` | go on with the next pass of a loop | [Loops](loop.md#break-and-continue) |
| `countof` | number of elements in an array | [Macro Programming](macro.md#macro-keywords) |
| `else`   | the other branch | [Control Flow](control_flow.md#if) |
| `defer`  | run at the end of the procedure, or of a labelled block | [Procedures](procedure.md#defer) |
| `enum`   | set of allowed values | [Enums](enum.md) |
| `for`    | loop over a range or an array | [Loops](loop.md#for) |
| `goto`   | jump to a label | [Loops](loop.md#labels) |
| `if`     | branch on a condition | [Control Flow](control_flow.md#if) |
| `is`, `is not` | test the kind or type of a name; `x is _` tests that it exists | [Macro Programming](macro.md#testing-names-is) |
| `label`  | name a place, a loop or a block | [Loops](loop.md#labels) |
| `loop`   | loop while a condition holds, or forever | [Loops](loop.md#loop) |
| `ptr_offset` | move a pointer, or point into an array or struct | [Pointers](pointer.md#pointer-arithmetic) |
| `offsetof` | byte offset of a member or element | [Macro Programming](macro.md#byte-offsets-offsetof) |
| `or`     | either condition; in an enum, join a label and a literal | [Enums](enum.md#labels-and-literals-together) |
| `proc`   | declare a procedure | [Procedures](procedure.md#naming-a-procedure) |
| `ptrof`  | address of a variable or value | [Pointers](pointer.md) |
| `rsrc_borrow` | lend a resource without giving it away | [Memory Safety](memory_safety.md#moving-and-borrowing) |
| `return` | return a value from a procedure | [Procedures](procedure.md#when-return-is-needed) |
| `not`    | negate a condition; `!` also works | [Operators](operator.md#logic) |
| `set`    | the value chosen by `which` or a `try` block | [Control Flow](control_flow.md#choosing-a-value-set) |
| `sizeof` | size of a type or value | [Macro Programming](macro.md#macro-keywords) |
| `struct` | group of members | [Complex Types](struct.md) |
| `try`    | handle an error | [Error Handling](error_handling.md#handling-an-error-try) |
| `then`   | single statement `if`, `loop`, `for` or procedure | [Control Flow](control_flow.md#single-statement-form) |
| `type`   | declare a type name | [Macro Programming](macro.md#constants-and-type-aliases) |
| `typeof` | type of a value | [Macro Programming](macro.md#macro-keywords) |
| `union`  | members sharing storage | [Unions](union.md) |
| `var`    | infer the exact type | [Variables](variable.md#type-inference) |
| `which`, `when` | choose by value, like `switch` | [Control Flow](control_flow.md#which-and-when) |
| `xor`    | exactly one condition | [Operators](operator.md#logic) |
| `Var`    | infer the high-level type | [High-Level Types](high_level_types.md#var-and-var) |
| `yield`  | hand back a value and save the coroutine's state | [Procedures](procedure.md#coroutines) |

:::{note}
Removed keywords: `none` (use `void(_)`), `def` and `isdef` (now `x is _`), `begin`,
`end`, `errn` (use [`Error`](error_handling.md)) and the `rsrc` type (use [`@(.rsrc)`](attribute.md#tracking-resources)). `.track` is now `.rsrc`.
`macro` is gone: `macro foo();` is now `# run foo();`. `# run if` and
`# import if` are now [`# code`](compiler_instructions.md#code). `# automation` is now `# macro object`.
`# include` is now `# import`, and `# import file data` is now
`# import binary`. `of` is gone: `0..20 of (.step=2)` is now
`@(.step=2) 0..20`. `# redefine` is gone: type defaults are changed on the
[command line](platform.md#changing-a-type-default). `__varg` is now `varg`.
A pointer is followed with `p^`; pointers no longer dereference
automatically unless declared `^sint p^`. `p:`, `ptrval`, `:=` and `:as` are gone.
:::

:::{note}
Words that belong to one compiler instruction are part of its syntax, not
keywords. `from` in [`# import label`](compiler_instructions.md#import-label)
is one: it can still be used as a name.
:::

:::{note}
`SELF` is not a keyword. It is predefined inside every automation: its
[internal struct](automation.md#self).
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
| `void` | no type and no size | [void](void.md) |
| `varg` | any number of arguments | [Procedures](procedure.md#variable-arguments) |
| `proc`, `proc(())` | procedure pointer | [Procedures](procedure.md#procedure-pointers) |
| `Error` | built-in error struct (high-level) | [Error Handling](error_handling.md#the-error-type) |
| `ArrayView` | a view into an array | [High-Level Types](high_level_types.md) |
| `<type T>`, `Box<sint>` | template | [Templates](template.md) |
| `&Error` | may return an error | [Error Handling](error_handling.md#returning-an-error) |
| `sint`, `uint`, `real`, `bool`, `data` | type defaults (not built in) | [Platforms and Features](platform.md#type-defaults) |
| `[10 sint]`, `[_ sint]`, `[? sint]`, `[sint]` | static array | [Static Arrays](array.md) |
| `^sint`, `^void` | pointer | [Pointers](pointer.md) |
| `IS_ENDIAN_LITTLE`, `IS_ENDIAN_BIG` | predefined: the platform's byte order | [Platforms](platform.md#predefined-values) |
| `^^[data]` | pointer to a pointer | [Pointers](pointer.md#pointer-to-a-pointer) |
| `Array<T>`, `Pointer<T>` | high-level types | [High-Level Types](high_level_types.md) |
| `Object` | pointer to a value of any type, checked while running | [High-Level Types](high_level_types.md#object-a-pointer-to-any-type) |
| `Allocator`, `HeapAllocator`, `StackAllocator`, `HeapArenaAllocator` | built-in allocators | [Allocators](allocator.md) |

## Compiler instructions

| Instruction | Meaning | See |
|-------------|---------|-----|
| `# --` | comment | [Comments](comment.md) |
| `# -- !` | documentation comment | [Comments](comment.md#documentation-comments) |
| `# import module` | use a module | [Modules](module.md) |
| `# import file` | insert a source file | [Compiler Instructions](compiler_instructions.md#import-file) |
| `# import data` | embed a string as data | [Compiler Instructions](compiler_instructions.md#import-data) |
| `# import binary` | embed a file as data | [Compiler Instructions](compiler_instructions.md#import-binary) |
| `# code` | generate code when a condition holds | [Compiler Instructions](compiler_instructions.md#code) |
| `# resource` | state whether a resource was released | [Compiler Instructions](compiler_instructions.md#resource) |
| `# line set` | set the line number | [Compiler Instructions](compiler_instructions.md#line) |
| `# feature` | request a feature | [Platforms and Features](platform.md#features) |
| `# print` | print while compiling | [Compiler Instructions](compiler_instructions.md#print) |
| `# error` | stop compilation | [Compiler Instructions](compiler_instructions.md#error) |
| `# address` | literal memory address | [Compiler Instructions](compiler_instructions.md#address) |
| `# import label` | a label from an external binary | [Compiler Instructions](compiler_instructions.md#import-label) |
| `# export label` | send labels out of the module | [Compiler Instructions](compiler_instructions.md#export) |
| `# run` | run code while compiling | [Macro Programming](macro.md#running-logic-at-compile-time) |
| `# inherit` | place another struct's members inside this one | [Complex Types](struct.md#inheriting-a-struct) |
| `# macro object` | object automation: data with its methods | [Automations](automation.md#object-automations) |
| `# macro proc` | procedure automation: one name, several procedures | [Automations](automation.md#procedure-automations) |
| `# macro interface` | the procedures an automation must have to be used through it | [Automations](automation.md#interfaces) |
| `# .init`, `# .quit` | start and stop an automation | [Automations](automation.md#starting-and-stopping) |
| `# .method` | something an automation can call | [Automations](automation.md#methods) |
| `# .copy`, `# .move` | how copying an automation treats its resources | [Automations](automation.md#copying) |
| `# .own`, `# .leak` | free or keep one resource in `# .quit` | [Automations](automation.md#owning-resources) |
| `# .field` | a member reachable from outside | [Automations](automation.md#data-is-private) |
| `# .operator` | what an operator does for an automation | [Automations](automation.md#operators) |
| `# .handler` | the procedure that does an allocator's job | [Allocators](allocator.md#handlers-what-does-the-work) |
| `# .event` | what an allocator does when something happens | [Allocators](allocator.md#events-what-happens-when) |
| `# .match` | how an enum compares its values | [Enums](enum.md#enums-of-other-types) |
| `# .call` | the procedures behind a procedure automation | [Automations](automation.md#procedure-automations) |

## Symbols

| Symbol | Meaning | See |
|--------|---------|-----|
| `{ }` | block | [Control Flow](control_flow.md#block-form) |
| `+ - * /` | arithmetic | [Operators](operator.md#arithmetic) |
| `++` `--` | add or subtract one | [Operators](operator.md#adding-or-subtracting-one) |
| `+=` `-=` `*=` `/=` | do it to the same variable | [Operators](operator.md#doing-it-to-the-same-variable) |
| `==` `!=` `<` `>` `<=` `>=` | comparison | [Operators](operator.md#comparison) |
| `!` | not | [Operators](operator.md#logic) |
| `c ? a : b` | ternary: choose a value, as in C | [Operators](operator.md#choosing-a-value) |
| `-x` | negate | [Operators](operator.md#arithmetic) |
| `[10 [20 data]]` | array of arrays | [Static Arrays](array.md#arrays-of-arrays) |
| `->` | the variable of a `for` loop | [Loops](loop.md#for) |
| `.init` `.cond` `.next` | the named parts of a `loop` | [Loops](loop.md#setup-condition-and-step-named-parts) |
| `::` | attach a label to a loop or block | [Loops](loop.md#naming-a-loop) |
| `.x=4` in a call | set a parameter by name | [Procedures](procedure.md#default-values) |
| `@( )` | attributes | [Attributes](attribute.md) |
| `void(_)` | uninitialized value | [Variables](variable.md#uninitialized-variables) |
| `0x` `0b` `0o` `0u` | number prefixes | [Literals](literal.md) |
| `0c"A"`, `0c(s008)"AB"` | text as numbers | [Literals](literal.md#text-as-numbers-0c) |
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
| `p^`, `pp^^` | the value a pointer points to, one `^` per level | [Pointers](pointer.md#the-pointer-and-its-value) |
| `^sint p^` | a pointer that dereferences automatically | [Pointers](pointer.md#automatic-dereference) |
| `ptrof(x) ^(10)` | give a pointer its address, then set the value | [Pointers](pointer.md#setting-the-value-at-the-same-time) |
| `(sint as f)` | constant parameter | [Procedures](procedure.md#constant-and-read-only-parameters) |
| `Pos(d)` | type cast | [Casting](cast.md#type-casts) |
| `() {}` | procedure | [Procedures](procedure.md#the-core-procedure) |
| `$0` `$1` `$-1` | return value, parameter, error, by position | [Procedures](procedure.md#reaching-values-by-number) |
| `\|` | pipe, between pure procedures | [Procedures](procedure.md#piping) |
| `_` as a member | unnamed member, or skip when destructuring | [Destructuring](destructuring.md) |
| `var { }` `var ${ }` | destructuring, by order and by name | [Destructuring](destructuring.md) |
| `` `+` `` | code string | [Literals](literal.md#code-strings) |
| `"text" 0` | room for a terminating zero | [Static Arrays](array.md#strings-in-arrays) |
| `?` in array brackets | length unknown | [Pointers](pointer.md#arrays-of-unknown-length) |
| `5e10` | real with an exponent | [Literals](literal.md#exponents) |
