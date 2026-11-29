# Compiler Instructions

A compiler instruction starts with `#` and talks to the compiler directly.
Instructions are carried out during compilation.

## The instructions

| Instruction  | Purpose | Features |
|--------------|---------|----------|
| `# --`       | [comment](comment.md) | |
| [`# import`](#import)     | bring in something from outside the current code | `module`, `file`, `data`, `binary`, `label` |
| [`# export`](#export)     | send labels out of the module | `label` |
| [`# line`](#line)         | line management | `set` |
| [`# feature`](#feature)   | request a [feature](platform.md#features) | |
| [`# print`](#print)       | print a message while compiling | |
| [`# error`](#error)       | stop compilation with a message | |
| [`# address`](#address)   | mark a number as a literal memory address | |
| [`# run`](#run)           | run code while compiling | |
| [`# code`](#code)         | generate code only when a condition holds | |
| [`# resource`](#resource) | state whether a resource was released | |
| [`# inherit`](#inherit)   | place another struct's members inside this one | |
| [`# macro`](#macro)       | declare an [automation](automation.md) | `object`, `proc`, `interface` |

Inside an object automation, instructions that start with a dot describe
its parts: `# .init`, `# .quit`, `# .method`, `# .field`, `# .operator`,
`# .copy`, `# .move`, `# .own` and `# .leak`. A procedure
automation uses `# .call`. See [Automations](automation.md).

Some instructions have **features**: a second word that picks what the
instruction does. Each of those has its own table below.

### Features of import

| Written as        | Brings in |
|-------------------|-----------|
| [`# import module`](#import-module) | a [module](module.md), under a local name |
| [`# import file`](#import-file)     | the contents of another source file |
| [`# import data`](#import-data)     | a string, as data |
| [`# import binary`](#import-binary) | the contents of a file, as data |
| [`# import label`](#import-label)   | one label from an external binary |

### Features of line

| Written as   | Does |
|--------------|------|
| [`# line set`](#line) | sets the line number the compiler counts from |

## Writing an instruction

### Spacing

The space between `#` and the command is optional. These are all the same
instruction:

```hen
# import module "math" as math;
#import module "math" as math;
#     import module "math" as math;
```

:::{note}
This manual writes one space after the `#`.
:::

### Ending

An instruction ends with `;`, like a statement.

```hen
# import module "math" as math;
# line set 40;
```

Comments are the exception. A `# --` comment ends at the end of the line.

:::{admonition} Design note
:class: design

Ending every instruction with `;` is a recommendation, not yet confirmed. See
[Design Notes](design_notes.md#compiler-instructions-end-with-a-semicolon).
:::

## import

`# import` brings in everything that comes from outside the current code. It
has several [features](#features-of-import), named by the word that follows
it.

### import module

Makes a module available under a local name. See [Modules](module.md).

```hen
# import module "math" as math;
```

### import file

Inserts another source file, exactly as if its contents were written here.

```hen
# import file "logic.henx";
```

### import data

Embeds a string as data.

```hen
# import data "Hello World";    # -- embeds a string data
```

### import binary

Embeds the contents of a file as data. It works on text files and binary
files alike, and acts like `#embed` in C.

```hen
# import binary "mydata.dat";
```

:::{note}
An earlier long form, `# import file data`, has been removed.
`# import binary` is the only spelling.
:::

### import label

Brings in one label from an external binary, such as a library written in
another language. The string is the label's name in the binary. After the
colon comes how Hen sees it.

```hen
# import label "x": sint x;
# import label "foo": proc foo as (sint);
```

The general form is:

```text
# import label <name in the binary> : <declaration>;
```

The binary to look in can be named with `from`:

```hen
# import label "foo" from "math.lib": proc foo as (sint) sint;
```

:::{note}
`from` is **not a keyword**. It is part of the syntax of
`# import label`, and means nothing anywhere else, so it can still be used
as a name. The same goes for every word that belongs to one compiler
instruction.
:::

:::{warning}
The compiler cannot see inside the binary. The declaration after the colon
is what it believes, so make sure it matches the real label.
:::

## export

`# export label` makes labels of this module available outside it, to
other modules and to C.

```hen
sint x;
proc foo as () {};

# export label x;
# export label foo;
```

Several labels can go in one list:

```hen
# export label {
    foo;
    x;
};
```

Types and labels that an exported label depends on are exported with it.
To export only a type, export an empty label of it. The empty label is
dropped, and the type is kept:

```hen
type My as struct {};

# export label {
    My _;
};
```

When an exported feature has no C equivalent, such as a procedure that can
return an [error](error_handling.md), Hen generates wrapper structs for C.

:::{seealso}
[import label](#import-label), the other direction.
:::

## line

Line management. It has one [feature](#features-of-line) so far.

`# line set` changes the line number the compiler counts from, which keeps error messages pointing at the right place when the code
was translated from something else.

```hen
# line set 40;
# -- line numbering is now 40
```

## feature

Requests a feature that is not on by default.

```hen
# feature USE_R080_TYPE;
```

See [Platforms and Features](platform.md#features).

## address

Marks a number as a literal memory address. It is written inside an
expression, in front of the number.

```hen
^void p = # address 0x5588ff55;
```

This is most useful in embedded programming, where hardware registers sit at
fixed addresses.

:::{warning}
The compiler cannot know what is at a fixed address. Make sure the address
is right for the device you are compiling for.
:::

See [Pointers](pointer.md#pointing-at-a-fixed-address).

## run

Runs code while compiling.

```hen
# run foo();
```

See [Macro Programming](macro.md#running-logic-at-compile-time).

:::{note}
`# run if` is gone. Use [`# code`](#code):
`# code foo() then # print "hello";`.
:::

## code

`# code` **optionally generates code**. When its condition is true while
compiling, the code after it becomes part of the program. When it is
false, the code is dropped, as if it had never been written.

```text
# code <condition> <code>
```

```hen
# code true { return 20; }
# code true then yield 5;
# code foo() then # print "hello";
```

The condition is worked out while compiling, so it must be something the
compiler can resolve completely: a constant, a [feature enum](platform.md#feature-enums),
an [`is` test](macro.md#testing-names-is), or a procedure it can run.

`# code` can be placed **anywhere** in Hen code: among statements, at the
top of a module, or in the middle of an expression.

### Choosing between two codes: if

With `if`, an `else` gives the code to generate when the condition is
false:

```hen
# code if x is _ {
    x = 5;      # -- this code is being generated, not run
} else {
    sint x;     # -- same
};
```

:::{important}
`# code if` is not a kind of `if`. It does not branch while the program
runs. It selects source code.

Because the code is generated, **its braces have no scope**. Anything the
chosen code declares is still visible afterwards. This is the opposite of
a regular [`if` block](control_flow.md#scope).
:::

Tests combine with `and` and `not`. Generated code mixes freely with
regular code:

```hen
sint a = 1;
sint b = 2;
sint c = 3;

if c == 3 then b *= 4;

# code if y is _ {
    a = b * y + c;
} else {
    sint y = 0;
};

y += a;

# code if b is _ and z is not _ {
    sint z = a * b * c * y;
} else {
    # error "unable to define z";
};
```

Reading it from the top:

1. `y` does not exist, so the first `# code` generates `sint y = 0;`.
2. Because the braces have no scope, `y += a;` can use that `y`.
3. `b` exists and `z` does not, so the second `# code` generates the
   declaration of `z`.

### Choosing by value: which

`which` works too, with the same `when`, `else` and
[`set`](control_flow.md#choosing-a-value-set) as a regular
[`which`](control_flow.md#which-and-when). The chosen code is generated,
then compiled as usual.

```hen
sint x = # code which VAL
    when true then set 0;
    else then set 1;
```

If `VAL` is `true` while compiling, only `set 0` is generated, and `x`
is `0`. Nothing is left to decide while the program runs.

### Part of an expression

A [code string](literal.md#code-strings) lets `# code` generate **part**
of a statement, such as an operator:

```hen
sint x = 5
    # code if PLUS then `+` else then `-`
    4;    # -- 5 + 4 when PLUS is true, 5 - 4 otherwise
```

### Safer than the C preprocessor

`# code` works on Hen code, not on text. The generated code is checked like
any other code: its syntax, its types and its names. It avoids the usual
traps of C's `#if` and `#define`:

| C preprocessor trap | `# code` |
|---------------------|----------|
| A misspelt name in `#if` is quietly `0` | an unknown name is a compile error; test for it with `x is _` |
| The condition knows no types: `#if sizeof(int) == 4` does not work | the condition is a Hen expression, with types, `sizeof` and procedures |
| Code is pasted as text, so `2 * X` with `#define X 1 + 1` gives `3` | code is parsed before it is placed, so it keeps its own meaning |
| A macro with two statements breaks an `if` without braces, hence `do { } while (0)` | generated code is whole statements or a block |
| Macro names ignore scopes and collide with ordinary names (`min`, `max`) | `# code` has no names of its own to collide |
| Errors point at the expanded text, with the wrong line | errors point at the Hen code that was written |
| Unbalanced or half-written code is only noticed after expansion, if at all | every branch is parsed, even the one that is dropped |

:::{admonition} Design note
:class: design

Open: whether the dropped branch is **type** checked as well as parsed,
when the code ends, and in which pass `# code` is resolved. See
[Design Notes](design_notes.md#the-code-instruction).
:::

## resource

States what happened to a [resource](memory_safety.md#resources) when the
compiler cannot know, such as after a foreign procedure marked
`.maybe_rel`.

```hen
# resource x released;
# resource x active;
# resource x result == 1 ? released : active;
```

`# resource` generates code that runs with the program: the state does not
have to be known while compiling, and the
[ternary operator](operator.md#choosing-a-value) can choose it.

See [Foreign procedures](memory_safety.md#foreign-procedures).

## inherit

Inside a struct, places the members of another struct directly in this one.

```hen
struct {
    # inherit Pos;
    sint w;
    sint h;
} size;
```

See [Complex Types](struct.md#inheriting-a-struct).

## macro

Declares an [automation](automation.md). It has three features.

| Written as | Declares |
|------------|----------|
| `# macro object` | an [object automation](automation.md#object-automations): data with its methods |
| `# macro proc` | a [procedure automation](automation.md#procedure-automations): one name for several procedures |
| `# macro interface` | an [interface](automation.md#interfaces): procedures an object automation must have |

```hen
# macro object Coloring
{
    Color c;
    # .init () { c = {.a = 1}; }
    # .method proc white as () { c.r = 1; c.g = 1; c.b = 1; }
}

# macro proc bar # .call {bar1, bar2, bar3};
```

## print

Prints a message while compiling.

```hen
# code foo() then # print "hello";
```

## error

Stops compilation and reports a message.

```hen
# error "unable to define z";
```

:::{tip}
Pair `# error` with [`# code`](#code) to reject a configuration you do not
support, with a clear message, at build time.
:::

:::{seealso}
- [Comments](comment.md)
- [Macro Programming](macro.md)
- [Modules](module.md)
- [Automations](automation.md)
:::
