# Compiler Instructions

A compiler instruction starts with `#` and talks to the compiler directly.
This page lists every instruction. Most are explained in full on the page
for their topic, linked from each entry.

## The instructions

| Instruction  | Purpose | Features |
|--------------|---------|----------|
| `# --`       | [comment](comment.md) | |
| [`# import`](#import)     | bring in something from outside the current code | `module`, `file`, `label` |
| [`# export`](#export)     | send labels out of the module | |
| [`# embed`](#embed)       | a file's contents, as data | |
| [`# line`](#line)         | line management | `set` |
| [`# feature`](#feature)   | request a [feature](platform.md#features) | |
| [`# print`](#print)       | print a message while compiling | |
| [`# error`](#error)       | stop compilation with a message | |
| [`# unused`](#unused)     | say a parameter or variable is left unused on purpose | |
| [`# address`](#address)   | mark a number as a literal memory address | |
| [`# run`](#run)           | run code while compiling | |
| [`# code`](#code)         | insert a code string | |
| [`# test`](#test)         | a test, left out of the program | |
| [`# inherit`](#inherit)   | place another struct's members inside this one | |
| [`# macro`](#macro)       | declare a procedure automation or an object automation | `procedure`, `object` |
| [`# interrupt`](#interrupt) | turn interrupts off for a block of code | `off` |

Some instructions have **features**: a second word that picks what the
instruction does. Each of those has its own table below.

### Features of import

| Written as        | Brings in |
|-------------------|-----------|
| [`# import module`](#import-module) | a [module](module.md), under a local name |
| [`# import file`](#import-file)     | the contents of another source file |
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


### Ending

An instruction ends with `;`, like a statement.

```hen
# import module "math" as math;
# line set 40;
```

Comments are the exception. A `# --` comment ends at the end of the line.

Every instruction ends with `;`, except a comment and an instruction that
ends with a block, such as `# test "add" { }`.

## import

`# import` brings in everything that comes from outside the current code. It
has several [features](#features-of-import), named by the word that follows
it.

### import module

Makes a module available, whole or only the labels chosen, and with or
without a local name. See [Modules](module.md).

```hen
# import module "math" as math;                        # -- all of it, as math
# import module "math" { sin; tan; cos as cosine; };   # -- three labels
# import module "io" { read; } as io;                  # -- one label, as io.read
# import module "SDL_init" !(.unprefix="SDL_") as sdl;  # -- SDL_Init as sdl.Init
```

### import file

Inserts another source file, exactly as if its contents were written here.

```hen
# import file "logic.henx";
```

### import label

Brings in one label from an external binary, such as a library written in
another language. The string is the label's name in the binary. After the
colon comes how Hen sees it.

```hen
# import label "x": sint x;
# import label "foo": proc foo as @(.callconv("C")) (sint);
```

The general form is:

```text
# import label <name in the binary> : <declaration>;
```

The binary to look in can be named with `from`:

```hen
# import label "foo" from "math.lib": proc foo as @(.callconv("C")) (sint) sint;
```

`from`, like every word that belongs to one instruction, is not a keyword:
it can still be used as a name.

Imported procedures use Hen's calling convention (`"hen"`) unless marked
[`@(.callconv("C"))`](procedure.md#calling-conventions), the target C ABI.

:::{warning}
The compiler cannot see inside the binary. The declaration after the colon
is what it believes, so make sure it matches the real label.
:::

[Working with C](foreign.md) shows how to declare C functions, from one to
one to signatures with resources.


## embed

`# embed "file"` is the contents of a file, as data, read while compiling.
It works on text and binary files alike, like `#embed` in C. The path is
relative to the file that says it.

```hen
[_ data] logo = # embed "logo.png";    # -- the file's bytes; sizeof(logo) is its size
```

## export

`# export` makes labels of this module available outside it, to
other modules and to C.

```hen
sint x;
proc foo as () {};

# export x;
# export foo;
```

Several labels can go in one list:

```hen
# export {
    foo;
    x;
};
```

`as` exports a label under another name. Outside the module, and in the
binary, only the new name is seen:

```hen
# export foo as hen_foo;

# export {
    foo as hen_foo;
    x as counter;
};
```

This is the other direction of [`# import label`](#import-label), which
gives a label from a binary a Hen name.

Types and labels that an exported label depends on are exported with it.
To export only a type, export an empty label of it. The empty label is
dropped, and the type is kept:

```hen
type My as struct {};

# export {
    My _;
};
```

Exported procedures use Hen's calling convention (`"hen"`) unless marked
[`@(.callconv("C"))`](procedure.md#calling-conventions), the target C ABI.

When an exported feature has no C equivalent, such as a procedure that can
return an [error](error_handling.md), Hen generates wrapper structs for C.
See [Working with C](foreign.md#exporting-to-c) for what C sees, and the
way around each limit.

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

Requests a feature that is not on by default, written `# feature NAME;`.
Hen has no requested features at present.

Only some features come as a `USE_` request with a matching `HAS_` test;
not every feature has both.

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

Runs any logic while compiling, and can give a value. `# run` goes in
front of any code: a call, an expression, an `if`, a `which` or a `loop`.
Inside compile-time `if`/`which`/`loop`, `# code` chooses which code goes
into the program.

```hen
# run foo();
sint x = # run foo();

# run if HAS_LOG {
    # code `log_start(2);`;
}
```

See [Running code](compile_time.md#running-code-run).

## code

Inserts any [code string](literal.md#code-strings) into the current source
during compile time. Inside a `# run` `if` or `which`, only the branch
taken inserts.

```hen
# code `yield 5;`;

cdstr s = `sint x = 40;`;
# run if not declareof(x) {
    # code s;
}
```

See [Generating code](compile_time.md#generating-code-code).

## test

A test, written next to the code it tests. Tests are built as a separate
unit and are never part of the program.

```hen
# test "add" {
    assert(add(2, 3) == 5);
}

# test "add" in "calc" {
    assert(add(2, 3) == 5);
}
```

A test can be put in a suite with `in "name"`.

See [Tests and Asserts](testing.md).

## inherit

Inside a struct, places the members of another struct directly in this one.

```hen
struct {
    # inherit Pos;
    sint w;
    sint h;
} size;
```

See [Structs](struct.md#inheriting-a-struct).

## macro

It has two features.

| Written as | Declares |
|------------|----------|
| `# macro procedure` | a [procedure automation](automation.md): one name for several procedures |
| `# macro object` | an [object automation](object.md): data, its procedures, and how it is set up and taken down |

```hen
# macro procedure bar { bar1, bar2, bar3 };
```

## interrupt

`# interrupt off begin;` and `# interrupt off end;` mark a block that runs
with interrupts off, so an interrupt handler cannot run in the middle of
it. Code that touches a module variable shared with an interrupt handler
must be inside one, unless the variable is `@(.atomic)`.

```hen
# interrupt off begin;
presses = 0;
# interrupt off end;
```

Every `begin` needs its `end` on every path out of the block, and `end`
puts back the state from before `begin`. Where a program has no
interrupts, as on a PC or a phone, the block makes no code. See
[Interrupts](memory_safety.md#interrupts).

## print

Prints a message while compiling: the message alone, on its own line,
with no file, line or `note:` in front.

```hen
# run if foo() {
    # print "hello";
}
```

## error

Prints its message, as an error with its file, line and column, then
stops compilation there: nothing after it is compiled.

```hen
# error "unable to define z";
```

:::{tip}
Put `# error` inside a compile-time [`# run`](#run) `if` to reject a
configuration you do not support, with a clear message, at build time.
:::

`# error` is checked while compiling, wherever the compiler reaches it. An
ordinary `if` around it does not stop it: it runs only when the program
runs, so the build fails every time. To fail while the program runs,
report the problem and return.

## unused

Says a parameter or a local variable is left unused on purpose. Without
it, one that is never used is a compile error.

```hen
proc on_event as (sint id, ^Event e) {
    # unused e;              # -- every handler takes an Event; this one needs only id
    log(id);
}
```

A parameter can also be left [unnamed](procedure.md#unnamed-parameters):
then there is nothing to mark. `# unused` is for one whose name
still says something, or that is used on only some platforms. Using a
name marked `# unused` is a compile error.

Only reading a variable is using it. Setting it is not, so one that is set
and never read is unused too:

```hen
sint total = 0;
total = 5;                 # -- compile error: 'total' is never used
total++;                   # -- this only sets it too
```

Setting through a pointer (`^sint p^`), a share or a `.volatile` variable
is a use: something else sees it. So is `ptrof(total)`. A variable marked
`# unused` may still be set.

An [import](#import-module) that the module never uses gets a warning, not
an error. One that the module exports is used.

:::{seealso}
- [Comments](comment.md)
- [Compile-Time Code](compile_time.md)
- [Modules](module.md)
- [Procedure Automations](automation.md)
:::
