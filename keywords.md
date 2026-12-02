# Keywords and Symbols

A quick reference to every reserved word and symbol in this manual.

## Keywords

| Keyword | Used for | See |
|---------|----------|-----|
| `alignof` | alignment of a type | [Compile-Time Code](compile_time.md#asking-about-types) |
| `and`    | both conditions | [Operators](operator.md#logic) |
| `as` | bind a constant, name a module | [Variables and Constants](variable.md#constants) |
| `break`  | leave a loop, a `when`, or a labelled block | [Loops](loop.md#break-and-continue) |
| `cast`   | convert a value, map a struct, or describe unknown memory | [Casting](cast.md) |
| `continue` | go on with the next pass of a loop | [Loops](loop.md#break-and-continue) |
| `coroutine` | procedure that keeps its state between calls | [Procedures](procedure.md#coroutines) |
| `countof` | number of elements in an array | [Compile-Time Code](compile_time.md#asking-about-types) |
| `defer`  | run at the end of the procedure, or of a labelled block | [Procedures](procedure.md#defer) |
| `else`   | the other branch | [Control Flow](control_flow.md#if) |
| `enum`   | set of allowed values | [Enums](enum.md) |
| `for`    | loop over a range or an array | [Loops](loop.md#for) |
| `goto`   | jump to a label | [Loops](loop.md#labels) |
| `if`     | branch on a condition | [Control Flow](control_flow.md#if) |
| `is`, `is not` | test the kind or type of a name; `x is _` tests that it exists | [Compile-Time Code](compile_time.md#testing-names-is) |
| `label`  | name a place, a loop or a block | [Loops](loop.md#labels) |
| `loop`   | loop while a condition holds, or forever | [Loops](loop.md#loop) |
| `not` | negate a condition | [Operators](operator.md#logic) |
| `offsetof` | byte offset of a member or element | [Compile-Time Code](compile_time.md#offsetof) |
| `or`     | either condition; in an enum, join a label and a literal | [Enums](enum.md#labels-and-literals-together) |
| `proc`   | declare a procedure | [Procedures](procedure.md#naming-a-procedure) |
| `ptr_offset` | move a pointer, or point into an array or struct | [Pointers](pointer.md#pointer-arithmetic) |
| `ptrof`  | address of a variable or value | [Pointers](pointer.md) |
| `return` | return a value from a procedure | [Procedures](procedure.md#when-return-is-needed) |
| `rsrc_acquire` | mark a number as a new resource | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_active` | whether a name holds a resource | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_borrow` | lend a resource to any number of readers | [Resources](resources.md#borrowing-and-sharing) |
| `rsrc_leak` | mark a resource as never released, on purpose | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_release` | mark a resource as released, giving back its plain number | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_share` | lend a resource to one user, who can change it | [Resources](resources.md#borrowing-and-sharing) |
| `rsrc_share_releasable` | lend a resource to a foreign procedure that may release it | [Resources](resources.md#when-c-may-or-may-not-release-it) |
| `self` | inside an automation: its internal struct | [Macro Automations](automation.md#self) |
| `set`    | the value chosen by `which` or a `try` block | [Control Flow](control_flow.md#choosing-a-value-set) |
| `sizeof` | size of a type or value | [Compile-Time Code](compile_time.md#asking-about-types) |
| `struct` | group of members | [Structs](struct.md) |
| `then`   | single statement `if`, `loop`, `for` or procedure | [Control Flow](control_flow.md#single-statement-form) |
| `try`    | handle an error | [Error Handling](error_handling.md#handling-an-error-try) |
| `type` | declare a type name | [Variables and Constants](variable.md#type-names) |
| `typeof` | type of a value | [Compile-Time Code](compile_time.md#asking-about-types) |
| `union`  | members sharing storage | [Unions](union.md) |
| `var`    | infer the exact type | [Variables](variable.md#type-inference) |
| `Var`    | infer the high-level type | [High-Level Types](high_level_types.md#var-and-var) |
| `which`, `when` | choose by value, like `switch` | [Control Flow](control_flow.md#which-and-when) |
| `xor`    | exactly one condition | [Operators](operator.md#logic) |
| `yield`  | hand back a value and save the coroutine's state | [Procedures](procedure.md#coroutines) |

### Words that are not keywords

- **Words inside one compiler instruction** are part of its syntax. `from`
  in [`# import label`](compiler_instructions.md#import-label) is one: it
  can still be used as a name.
- **`main`** is treated specially, as in C. See
  [Procedures](procedure.md#main).

## Type names

| Name | Meaning | See |
|------|---------|-----|
| `sNNN` | signed integer, `NNN` bits wide | [Primitive Types](primitive_types.md#integers) |
| `uNNN` | unsigned integer | [Primitive Types](primitive_types.md#integers) |
| `bNNN` | boolean | [Primitive Types](primitive_types.md#booleans) |
| `rNNN` | real number | [Primitive Types](primitive_types.md#real-numbers) |
| `dNNN` | raw data | [Primitive Types](primitive_types.md#raw-data) |
| `void` | no type and no size | [void](primitive_types.md#void) |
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
| `%sint`, `%^void` | resource: must be released | [Resources](resources.md#marking-a-resource-) |
| `Resource<T>` | resource with its state at runtime | [Resources](resources.md#runtime-state-resource) |
| `Resource: x;`, `Var: x;` | re-declaration cast: the high-level type until the end of the scope | [Casting](cast.md#re-declaration-cast) |
| `Anything` | pointer to a value of any type, checked while running | [High-Level Types](high_level_types.md#anything-a-pointer-to-any-type) |
| `Allocator`, `HeapAllocator`, `StackAllocator`, `HeapArenaAllocator` | built-in allocators | [Allocators](allocator.md) |

## Compiler instructions

| Instruction | Meaning | See |
|-------------|---------|-----|
| `# --` | comment | [Comments](comment.md) |
| `# -- !` | documentation comment | [Comments](comment.md#documentation-comments) |
| `# import module` | use a module, whole or only chosen labels: `{ sin; cos as cosine; }` | [Modules](module.md#choosing-what-to-import) |
| `# import file` | insert a source file | [Compiler Instructions](compiler_instructions.md#import-file) |
| `# import data` | embed a string as data | [Compiler Instructions](compiler_instructions.md#import-data) |
| `# import binary` | embed a file as data | [Compiler Instructions](compiler_instructions.md#import-binary) |
| `# code` | generate code when a condition holds | [Compile-Time Code](compile_time.md#generating-code-code) |
| `# line set` | set the line number | [Compiler Instructions](compiler_instructions.md#line) |
| `# feature` | request a feature | [Platforms and Features](platform.md#features) |
| `# print` | print while compiling | [Compiler Instructions](compiler_instructions.md#print) |
| `# error` | stop compilation | [Compiler Instructions](compiler_instructions.md#error) |
| `# address` | literal memory address | [Compiler Instructions](compiler_instructions.md#address) |
| `# import label` | a label from an external binary | [Compiler Instructions](compiler_instructions.md#import-label) |
| `# export label` | send labels out of the module, optionally under another name with `as` | [Compiler Instructions](compiler_instructions.md#export) |
| `# run` | run code while compiling | [Compile-Time Code](compile_time.md#running-a-procedure-run) |
| `# inherit` | place another struct's members inside this one | [Structs](struct.md#inheriting-a-struct) |
| `# macro object` | object automation: data with its methods | [Macro Automations](automation.md#object-automations) |
| `# macro procedure` | procedure automation: one name, several procedures | [Macro Automations](automation.md#procedure-automations) |
| `# macro allocator` | an allocator; work in progress | [Allocators](allocator.md) |
| `# macro interface` | interface automation: the procedures an automation must have to be used through it | [Macro Automations](automation.md#interface-automations) |
| `# .init`, `# .quit` | start and stop an automation | [Macro Automations](automation.md#starting-and-stopping) |
| `# .method` | something an automation can call | [Macro Automations](automation.md#methods) |
| `# .field` | a member reachable from outside | [Macro Automations](automation.md#data-is-private) |
| `# .handler` | the procedure that does an allocator's job | [Allocators](allocator.md#handlers-what-does-the-work) |
| `# .event` | what an allocator does when something happens | [Allocators](allocator.md#events-what-happens-when) |
| `# .match` | how an enum compares its values | [Enums](enum.md#enums-of-other-types) |

## Symbols

| Symbol | Meaning | See |
|--------|---------|-----|
| `{ }` | block | [Control Flow](control_flow.md#block-form) |
| `+ - * /` | arithmetic | [Operators](operator.md#arithmetic) |
| `++` `--` | add or subtract one | [Operators](operator.md#adding-or-subtracting-one) |
| `+=` `-=` `*=` `/=` | do it to the same variable | [Operators](operator.md#doing-it-to-the-same-variable) |
| `==` `!=` `<` `>` `<=` `>=` | comparison | [Operators](operator.md#comparison) |
| `c ? a : b` | ternary: choose a value, as in C | [Operators](operator.md#choosing-a-value) |
| `-x` | negate | [Operators](operator.md#arithmetic) |
| `[10 [20 data]]` | array of arrays | [Static Arrays](array.md#arrays-of-arrays) |
| `->` | the variable of a `for` loop | [Loops](loop.md#for) |
| `.init` `.cond` `.next` | the named parts of a `loop` | [Loops](loop.md#setup-condition-and-step-named-parts) |
| `::` | attach a label to a loop or block | [Loops](loop.md#naming-a-loop) |
| `.x=4` in a call | set a parameter by name | [Procedures](procedure.md#default-values) |
| `@( )` | attributes | [Attributes](attribute.md) |
| `void{_}` | uninitialized value | [Variables](variable.md#uninitialized-variables) |
| `0x` `0b` `0o` `0u` | number prefixes | [Literals](literal.md) |
| `0c"A"`, `0c(s008)"AB"` | text as numbers | [Literals](literal.md#text-as-numbers-0c) |
| `_` in a number | digit separator | [Literals](literal.md#underscores) |
| `""" """` | block string | [Literals](literal.md#block-strings) |
| `\r" "` | raw string | [Literals](literal.md#raw-strings) |
| `\f" "` | format string | [Literals](literal.md#format-strings) |
| `\c[ ]` | character from escape sequence, inside a string | [Literals](literal.md#character-from-escape-sequence) |
| `..` `..=` `..<` `..>` | range | [Ranges](loop.md#ranges) |
| `{1, 2, 3}` | array values | [Static Arrays](array.md#declaring-and-initializing) |
| `.[4]=` | set one element (or a range of them) | [Static Arrays](array.md#picking-out-elements) |
| `...` | all the remaining elements | [Static Arrays](array.md#picking-out-elements) |
| `^` | pointer type | [Pointers](pointer.md) |
| `%` | resource type | [Resources](resources.md) |
| `p^`, `pp^^` | the value a pointer points to, one `^` per level | [Pointers](pointer.md#the-pointer-and-its-value) |
| `^sint p^` | a pointer that dereferences automatically | [Pointers](pointer.md#automatic-dereference) |
| `ptrof(x) ^(10)` | give a pointer its address, then set the value | [Pointers](pointer.md#setting-the-value-at-the-same-time) |
| `(sint as f)` | constant parameter | [Procedures](procedure.md#constant-and-read-only-parameters) |
| `Pos{d}`, `sint{5}` | initializer, which can convert | [Casting](cast.md#initializing-with-a-type) |
| `() {}` | procedure | [Procedures](procedure.md#the-core-procedure) |
| `$0` `$1` `$-1` | return value, parameter, error, by position | [Procedures](procedure.md#reaching-values-by-number) |
| `\|` | pipe, between pure procedures | [Procedures](procedure.md#piping) |
| `_` as a member | unnamed member, or skip when destructuring | [Destructuring](destructuring.md) |
| `var { }` `var ${ }` | destructuring, by order and by name | [Destructuring](destructuring.md) |
| `` `+` `` | code string | [Literals](literal.md#code-strings) |
| `"text" 0` | room for a terminating zero | [Static Arrays](array.md#strings-in-arrays) |
| `?` in array brackets | length unknown | [Pointers](pointer.md#arrays-of-unknown-length) |
| `5e10` | real with an exponent | [Literals](literal.md#exponents) |
