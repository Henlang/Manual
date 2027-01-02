# Keywords and Symbols

A quick reference to every reserved word and symbol in this manual.

## Keywords

| Keyword | Used for | See |
|---------|----------|-----|
| `alignof` | alignment of a type | [Compile-Time Code](compile_time.md#asking-about-types) |
| `attrof` | the attributes of a name, filled in ones included | [Compile-Time Code](compile_time.md#attributes-attrof-and-consistof) |
| `and`    | both conditions | [Operators](operator.md#logic) |
| `assert` | check a condition: while compiling if it can, while running otherwise | [Tests and Asserts](testing.md#assert) |
| `as` | bind a constant, name a module | [Variables and Constants](variable.md#constants) |
| `break`  | leave a loop, a `when`, or a labelled block | [Loops](loop.md#break-and-continue) |
| `cdstr` | the type of a code string | [Literals](literal.md#code-strings) |
| `cast`   | convert a value, map a struct, or describe unknown memory | [Casting](cast.md) |
| `consistof` | whether a list holds something: `consistof(attrof(x), ".const")` | [Compile-Time Code](compile_time.md#attributes-attrof-and-consistof) |
| `continue` | go on with the next pass of a loop | [Loops](loop.md#break-and-continue) |
| `coroutine` | procedure that keeps its state between calls | [Procedures](procedure.md#coroutines) |
| `countof` | number of elements in an array | [Compile-Time Code](compile_time.md#asking-about-types) |
| `declareof` | whether a name is visible here: declared or imported | [Compile-Time Code](compile_time.md#whether-a-name-exists-declareof-and-defineof) |
| `defineof` | whether a name visible here is defined in this module, or by `--define`; not imported | [Compile-Time Code](compile_time.md#whether-a-name-exists-declareof-and-defineof) |
| `defer`  | run at the end of the procedure, or of a labelled block | [Procedures](procedure.md#defer) |
| `else`   | the other branch | [Control Flow](control_flow.md#if) |
| `enum`   | set of allowed values | [Enums](enum.md) |
| `for`    | loop over a range or an array | [Loops](loop.md#for) |
| `goto`   | jump to a label | [Loops](loop.md#labels) |
| `if`     | branch on a condition | [Control Flow](control_flow.md#if) |
| `is`, `is not` | test a type, or a kind of type: `typeof(x) is sint` | [Compile-Time Code](compile_time.md#testing-types-is), [Templates](template.md#limiting-a-placeholder) |
| `label`  | name a place, a loop or a block | [Loops](loop.md#labels) |
| `loop`   | loop while a condition holds, or forever | [Loops](loop.md#loop) |
| `mtx_lock`, `mtx_unlock` | mark where a lock written in Hen is taken and given back | [Threads and Locks](threads.md#a-lock-written-in-hen) |
| `not` | negate a condition | [Operators](operator.md#logic) |
| `offsetof` | byte offset of a member or element | [Compile-Time Code](compile_time.md#offsetof) |
| `or`     | either condition; in an enum, join a label and a literal | [Enums](enum.md#labels-and-literals-together) |
| `proc`   | declare a procedure | [Procedures](procedure.md#naming-a-procedure) |
| `ptr_isnull` | mark a pointer as null, on your word | [Pointers](pointer.md#null) |
| `ptr_notnull` | mark a pointer as not null, on your word | [Pointers](pointer.md#null) |
| `ptr_offset` | move a pointer; into an array or struct through `ptrof` | [Pointers](pointer.md#pointer-arithmetic) |
| `ptrof`  | address of a variable or value | [Pointers](pointer.md) |
| `return` | return a value from a procedure | [Procedures](procedure.md#when-return-is-needed) |
| `rsrc_acquire` | mark a number as a new resource | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_active` | whether a name holds a resource | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_leak` | mark a resource as never released, on purpose | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_release` | mark a resource as released, giving back its plain number | [Resources](resources.md#acquiring-and-releasing) |
| `rsrc_share_ro` | share a resource, to read | [Resources](resources.md#sharing) |
| `rsrc_share_rw` | share a resource, to read and write | [Resources](resources.md#sharing) |
| `rsrc_share_ro_thread`, `rsrc_share_rw_thread` | share a resource with a thread | [Threads and Locks](threads.md#what-is-lent) |
| `rsrc_share_rw_releasable` | share a resource with a foreign procedure that may release it | [Resources](resources.md#when-c-may-or-may-not-release-it) |
| `set`    | the value chosen by `which` or a `try` block | [Control Flow](control_flow.md#choosing-a-value-set) |
| `sizeof` | size of a type or value | [Compile-Time Code](compile_time.md#asking-about-types) |
| `strof` | the name of a type or variable, as a string | [Compile-Time Code](compile_time.md#strof) |
| `struct` | group of members | [Structs](struct.md) |
| `then`   | single statement `if`, `loop`, `for` or procedure | [Control Flow](control_flow.md#single-statement-form) |
| `true`, `false` | boolean literals | [Primitive Types](primitive_types.md#booleans) |
| `try`    | handle an error | [Error Handling](error_handling.md#handling-an-error-try) |
| `type` | declare a type name | [Variables and Constants](variable.md#type-names) |
| `typeof` | type of a value | [Compile-Time Code](compile_time.md#asking-about-types) |
| `union`  | members sharing storage | [Unions](union.md) |
| `uptr`, `%uptr` | an unsigned integer as big as a pointer; `%uptr` owns what it points at | [Primitive Types](primitive_types.md#the-size-of-an-address-uptr) |
| `var`    | infer the exact type | [Variables](variable.md#type-inference) |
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
| `Varg` | any number of arguments, with their count and types | [Procedures](procedure.md#variable-arguments) |
| `Raw<Varg>` | C's `...` in a C declaration; the values without their count | [Procedures](procedure.md#variable-arguments) |
| `proc`, `proc<()>` | procedure pointer | [Procedures](procedure.md#procedure-pointers) |
| `Error` | built-in error struct (high-level) | [Error Handling](error_handling.md#the-error-type) |
| `<type T>`, `Box<sint>` | template | [Templates](template.md) |
| `&Error` | may return an error | [Error Handling](error_handling.md#returning-an-error) |
| `sint`, `uint`, `real`, `bool`, `data` | type defaults (not built in) | [Platforms and Features](platform.md#type-defaults) |
| `[10 sint]`, `[_ sint]`, `[? sint]`, `[sint]` | static array | [Static Arrays](array.md) |
| `^sint`, `^void` | pointer | [Pointers](pointer.md) |
| `IS_ENDIAN_LITTLE`, `IS_ENDIAN_BIG` | predefined: the platform's byte order | [Platforms](platform.md#predefined-values) |
| `^^[data]` | pointer to a pointer | [Pointers](pointer.md#pointer-to-a-pointer) |
| `Raw<T>` | a type in C's layout, with no hidden cell | [High-Level Types](high_level_types.md#raw-the-c-layout) |
| `%sint`, `%^void` | resource: must be released | [Resources](resources.md#marking-a-resource-) |
| `Anything`, `^Anything` | a pointer to any type, with that type's name; cast back, checked | [High-Level Types](high_level_types.md#anything) |

## Compiler instructions

| Instruction | Meaning | See |
|-------------|---------|-----|
| `# --` | comment | [Comments](comment.md) |
| `# -- !` | documentation comment | [Comments](comment.md#documentation-comments) |
| `# import module` | use a module, whole or only chosen labels: `{ sin; cos as cosine; }` | [Modules](module.md#choosing-what-to-import) |
| `# import file` | insert a source file | [Compiler Instructions](compiler_instructions.md#import-file) |
| `# embed` | a file's contents as data | [Compiler Instructions](compiler_instructions.md#embed) |
| `# code` | insert any code string during compile time | [Compile-Time Code](compile_time.md#generating-code-code) |
| `# test` | a test, built apart from the program; `in "suite"` groups it | [Tests and Asserts](testing.md) |
| `# line set` | set the line number | [Compiler Instructions](compiler_instructions.md#line) |
| `# feature` | request a feature | [Platforms and Features](platform.md#features) |
| `# interrupt off begin;`, `# interrupt off end;` | no interrupt handler runs in between | [Compiler Instructions](compiler_instructions.md#interrupt) |
| `# print` | print while compiling | [Compiler Instructions](compiler_instructions.md#print) |
| `# error` | stop compilation | [Compiler Instructions](compiler_instructions.md#error) |
| `# unused` | a parameter or variable left unused on purpose | [Compiler Instructions](compiler_instructions.md#unused) |
| `# address` | literal memory address | [Compiler Instructions](compiler_instructions.md#address) |
| `# import label` | a label from an external binary | [Compiler Instructions](compiler_instructions.md#import-label) |
| `# export` | send labels out of the module, optionally under another name with `as` | [Compiler Instructions](compiler_instructions.md#export) |
| `# run` | run any logic while compiling; choose code with `# code` | [Compile-Time Code](compile_time.md#running-code-run) |
| `# inherit` | place another struct's members inside this one | [Structs](struct.md#inheriting-a-struct) |
| `# macro procedure` | procedure automation: one name, several procedures | [Procedure Automations](automation.md) |
| `# macro object` | object automation: data, its procedures, and its states | [Object Automations](object.md) |
| `# .state` | an object's `.init` and its `.quit` | [Object Automations](object.md#states-init-and-quit) |
| `# .public` | a field or procedure of an object that outside code may use | [Object Automations](object.md#public-and-private) |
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
| `.init` `.quit` | in a `# .state`: an object's initializer and quitter | [Object Automations](object.md#states-init-and-quit) |
| `# .procedure` | in an object: a macro procedure member | [Object Automations](object.md#macro-procedures-in-an-object) |
| `::` | attach a label to a loop or block | [Loops](loop.md#naming-a-loop) |
| `.x=4` in a call | set a parameter by name | [Procedures](procedure.md#default-values) |
| `@( )` | attributes | [Attributes](attribute.md) |
| `!( )` | context, after a parameter or return type | [Attributes](attribute.md#context) |
| `void {}` | no value: a variable left unset, a tagged union that holds nothing | [Variables](variable.md#uninitialized-variables), [Unions](union.md#a-value-that-may-be-missing) |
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
| `Pos(d)`, `sint(5)` | convert to a type | [Casting](cast.md#converting-with-a-type) |
| `Pos{1, 2}` | initializer: a value from its parts | [Casting](cast.md#brackets) |
| `() {}` | procedure | [Procedures](procedure.md#the-core-procedure) |
| `$0` `$1` `$-1` | return value, parameter, error, by position | [Procedures](procedure.md#reaching-values-by-number) |
| `\|` | pipe, between pure procedures | [Procedures](procedure.md#piping) |
| `_` as a member | unnamed member, or skip when destructuring | [Destructuring](destructuring.md) |
| `var { }` `var ${ }` | destructuring, by order and by name | [Destructuring](destructuring.md) |
| `` `+` `` | code string | [Literals](literal.md#code-strings) |
| `"text" 0` | a terminating zero, marked `.nullterm` | [Static Arrays](array.md#strings-in-arrays) |
| `?` in array brackets | length unknown | [Pointers](pointer.md#arrays-of-unknown-length) |
| `5e10` | real with an exponent | [Literals](literal.md#exponents) |
