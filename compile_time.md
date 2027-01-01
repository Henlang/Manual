# Compile-Time Code

Some work happens while the program **compiles**, not while it runs. It
costs nothing in the finished program.

| Task | Tool |
|------|------|
| Name constants and types | [`as`](variable.md#constants), [`type`](variable.md#type-names) |
| Ask about a type or a value | [`sizeof`, `typeof`, `alignof`, `countof`, `offsetof`](#asking-about-types) |
| Test a type | [`is`](#testing-types-is) |
| Run logic and choose code | [`# run` and `# code`](#generating-code-code) |
| Give several procedures one name | [Procedure Automations](automation.md) |
| Test code, and check it with `assert` | [Tests and Asserts](testing.md) |

## Asking about types

| Keyword | Gives |
|---------|-------|
| `sizeof(x)` | the size of a type or value, in bytes, with its [hidden cell](high_level_types.md#under-the-hood) |
| `typeof(x)` | the type of a value |
| `alignof(T)` | the alignment of a type, in bytes |
| `countof(x)` | the number of elements in an array |
| `countof<d032>(x)` | the same, counted in elements of `d032` |
| `offsetof(T.m)` | the byte offset of a member or element |
| `strof(x)` | the name of a type or variable, as a string |

### offsetof

`offsetof` gives the **byte offset** of a member or element from the start
of its type or variable, as C's `offsetof` does.

```hen
type Foo as struct {
    sint a;
    real b;
    sint c;
};

main {
    offsetof(Foo.a);       # -- 0

    [10 sint] a;
    offsetof(a.[3]);       # -- 3 * sizeof(sint)
}
```

Members (`.name`), elements (`.[3]`) and inherited types (`.Pos`) chain as
far as needed:

```hen
type Bar as struct {
    sint id;
    Foo foo;
    [8 sint] list;
};

main {
    offsetof(Bar.foo.c);       # -- c inside the member foo
    offsetof(Bar.list.[5]);    # -- element 5 of the member list
    offsetof(Dim.Pos.x);       # -- x, through the inherited Pos
}
```

`offsetof` is worked out while compiling and gives a `u064`, in bytes. For
a member with a [hidden cell](high_level_types.md#under-the-hood), it is
where the value is, after the cell.
An element's index must be known while compiling, and inside the array.
A bit field that does not start on a byte has no byte offset: asking for
one is a compile error.

`offsetof` gives a number. [`ptr_offset`](pointer.md#pointer-arithmetic)
gives a pointer.

### strof

`strof` gives the name of a type or a variable as a string, worked out
while compiling. A built-in type lives under the owner `hen`, so
`strof(sint)` gives `"hen.sint"`. Anything you declare gives its
[full name](module.md#naming-a-project): its owner, the
project, the module, then the name, so that two things named alike in
different places never match:

```hen
type Apple as struct {};

main {
    sint x;
    Apple a;

    strof(sint);     # -- "hen.sint"
    strof(Apple);    # -- "com.example.graphics.shapes.Apple"
    strof(x);        # -- "com.example.graphics.shapes.x"
    strof(a);        # -- "com.example.graphics.shapes.a"
}
```

A string from `strof` carries the `.strof` attribute. Only `strof` can
give it: writing `.strof` by hand is a compile error. An
[`Anything`](high_level_types.md#anything) records a hash of this name
as its type id.

## Testing types: is

`is` asks **what type** something is. It always tests a type: a type's
name, a template placeholder, or `typeof(x)` for a value. Values are
compared with `==`; `is` is only for types.

```hen
sint x;
sint y as 5;

typeof(x) is sint;        # -- true
typeof(y) is sint;        # -- true: whether y is a constant is an attribute
```

Whether a value is a constant is not part of its type: ask
[`attrof`](#attributes-attrof-and-consistof).

A type name that is not [distinct](variable.md#distinct-types) is only
another name, so it matches what it names, both ways. A distinct type
matches only itself:

```hen
type Point3 as Vec3;
@(.distinct) type Meters as r064;

main {
    Point3 p;
    Meters m;

    typeof(p) is Vec3;        # -- true: Point3 is Vec3
    typeof(m) is Meters;      # -- true
    typeof(m) is r064;        # -- false: Meters is distinct
}
```

[Type defaults](platform.md#type-defaults) are names too: where `sint` is
`s032`, `typeof(x) is s032` is true for a `sint`. Test the default,
`typeof(x) is sint`, for an answer that is the same on every platform.

### Kinds of types

A type is tested against a [kind of type](template.md#kinds-of-types)
as in a template: an attribute in front of `type`. Plain `type` matches
every type; with an attribute, only that kind:

```hen
typeof(x) is type;               # -- true: every type
typeof(x) is @(.sint) type;      # -- true
typeof(x) is @(.res) type;       # -- false
typeof(b) is @(.proc) type;      # -- true for a procedure b
sint is @(.num) type;            # -- true: a type's own name
```

`.atomic`, `.volatile`, `.mutex` and `.thread` are asked in the same way.
They do not make another type, so the plain type matches too:

```hen
@(.atomic) u032 ticks;

typeof(ticks) is @(.atomic) type;    # -- true
typeof(ticks) is u032;               # -- true
```

Inside a template, that lets one body do different things for different
kinds:

```hen
proc vec_clear as <type T> (@(.share_rw) Vec<T> v) {
    # run if T is @(.res) type {
        # code `for v.items^ -> T x { release(x); }`;
    }
    v.len = 0;
}
```

### Whether a name exists: declareof and defineof

Both ask about a name **where they are written**: only names visible in
that scope count.

| Asks | True for |
|------|----------|
| `declareof(x)` | anything named `x` that is visible here: declared in this module, [imported](module.md), or a [`--define`](platform.md#a-command-file) from the build |
| `defineof(x)` | only an `x` defined in this module, not imported; a `--define` counts too, since it is defined for the whole project |

```hen
# import module "io" as io;

proc foo as () {
    sint y;
    declareof(y);         # -- true
}

main {
    sint x;

    declareof(x);             # -- true
    defineof(x);              # -- true: x is defined here
    declareof(io.print);      # -- true: imported
    defineof(io.print);       # -- false: defined in another module
    defineof(LOG);            # -- true when the build has --define LOG
    not declareof(w);         # -- true: there is no w
    declareof(y);             # -- false: y is not visible here
}
```

### Attributes: attrof and consistof

`attrof(x)` gives the attributes of `x`, filled in ones included, and
`consistof` asks whether a list holds something. Together they ask about
anything an attribute says. A constant, bound with `as`, carries
`.const`:

```hen
sint x;
sint y as 5;

consistof(attrof(x), ".const");    # -- false: x can change
consistof(attrof(y), ".const");    # -- true
```

An attribute that comes with a named type is there too:

```hen
type Tick as @(.atomic) u032;

main {
    Tick t;

    consistof(attrof(t), ".atomic");   # -- true
}
```

In short:

| Ask | To know |
|-----|---------|
| `typeof(x) is u032` | which type it is |
| `typeof(x) is @(.atomic) type` | what kind of type it is |
| `consistof(attrof(x), ".ro")` | whether an attribute is on `x`, written or filled in |

`which` tests types and kinds with `when is`:

```hen
which typeof(x)
when is sint {}
when is real {};
```

`is` is answered while compiling, with one exception: which member a
[tagged union](union.md#which-member-it-holds) holds,
`typeof(v) is Value.sint`, is read from its tag while the program runs.
`typeof(v)` itself is always the union's type.

## Running code: run

`# run` runs any logic while compiling. The block is not part of the
syntax: `# run` simply goes in front of the code, whether a call, an
expression, an `if`, a `which` or a `loop`:

```hen
# run bar();
# run foo();

sint x = # run foo();    # -- foo runs while compiling
sint y = foo();          # -- compile error at the top of a module

# run if declareof(x) {
    # code `x = 5;`;
} else {
    # code `sint x;`;
}

# run which MODE
    when FAST { # code `sint level = 0;`; }
    else      { # code `sint level = 2;`; }
```

At the top of a module, values must be known while compiling, so `# run`
is the only way to set a module variable with a procedure. The procedure
must be one the compiler can resolve completely. `# run` is a demand.
Without it, the compiler may still run a simple procedure while compiling,
on its own.

## Generating code: code

`# code` inserts any code string into the current source during compile
time, where it is written. The code is a
[code string](literal.md#code-strings), a `cdstr`: written between
backticks, or held in a `cdstr` known while compiling.

```hen
# code `sint x = 40;`;

cdstr s = `x += 2;`;
# code s;
```

On its own, `# code` always inserts. To choose which code goes in, run
an `if` or a `which` while compiling, and put `# code` inside it:

```hen
# run if declareof(x) {
    # code `x = 5;`;
} else {
    # code `sint x;`;
}
```

A compile-time `if` runs while compiling; only the code on the path taken
is inserted. A branch not taken is dropped, as if it had never been
written. The branch is read, so a typo in it is still an error, but it is
not checked any further: it may name things that do not exist on this
platform. As in Zig, the compiler works out compile-time code whenever it
is needed, in whatever order that takes.

The `if` **disappears**, braces and all. What is left is the `# code` of
the branch taken, inserted where the `# run if` stood. So anything the
chosen code declares is still visible afterwards, unlike in a regular
[`if` block](control_flow.md#scope). The example above, with `x` not yet
declared, leaves only:

```hen
sint x;
```

The condition of a compile-time `if` must be something the compiler can
resolve completely: a constant, a [feature enum](platform.md#feature-enums),
an [`is` test](#testing-types-is), or a procedure it can run. Tests
combine with `and` and `not`, and generated code mixes freely with regular
code:

```hen
sint a = 1;
sint b = 2;
sint c = 3;

# run if declareof(y) {
    # code `a = b * y + c;`;
} else {
    # code `sint y = 0;`;
}

y += a;    # -- the y declared above

# run if declareof(b) and not declareof(z) {
    # code `sint z = a * b * c * y;`;
} else {
    # error "unable to define z";
}
```

A compile-time `loop` must say how many times it may go round at most,
with `.limit`; going past it is a compile error, so a mistake cannot keep
the compiler running forever:

```hen
# run .limit 25 loop x < 20 {
    # code `sum += x;`;
    x++;
}
```

`which` works the same way, with the same `when` and `else` as a regular
[`which`](control_flow.md#which-and-when):

```hen
# run which MODE
    when FAST { # code `sint level = 0;`; }
    else      { # code `sint level = 2;`; }
```

Several lines of code go in a block code string:

````hen
# run if HAS_LOG {
    # code ```
        sint level = 2;
        log_start(level);
    ```;
}
````

### Format code strings

`# code` inserts only a whole statement, declaration, expression or block.
A partial placement, such as `5 # code op 4`, is a parse error.

To build code from pieces, use a **format code string**: `\f` before a
code string, with `{expr}` holes whose values are compile-time `cdstr`s:

```hen
proc pick_op as (bool plus) cdstr {
    if plus then return `+`;
    return `-`;
}

var PLUS as true;
cdstr op = # run pick_op(PLUS);
sint x = # code \f`5 {op} 4`;    # -- 5 + 4
```

The block form is `\f` followed by three backticks. In a format code string
every `{` starts a hole; write `\{` and `\}` for literal braces (they are
not hole starts). Text outside holes is kept as written.
`# code <format code string>` works as a statement, as an expression
(`sint x = # code \f`...`;`), and at the top of a module.

### Converting a value to code: cdstr

`cdstr(v)` makes a code string from a value known while compiling:

- integer: decimal text (`cdstr(100)` is `` `100` ``, `cdstr(-7)` is `` `-7` ``);
- real: the shortest text that reads back the same (`cdstr(2.5)` is `` `2.5` ``);
- bool: `cdstr(true)` is `` `true` ``;
- cdstr: returned unchanged (`cdstr(op)` where `op` is a `cdstr`);
- string or any other value: compile error (write the code text in
  backticks, e.g. `` `"hello"` ``, instead);
- a value not known while compiling, such as a procedure parameter: a
  compile error.

`cdstr(x)` converts `x`'s **value** (`var x as 100; cdstr(x)` is `` `100` ``);
to splice the name `x`, write `` `x` ``.

```hen
var x as 100;
cdstr s = \f`{cdstr(x)} + 1`;    # -- 100 + 1
sint y = # code \f`{`x`} = {s};`;    # -- x = 100 + 1
```

### Safer than the C preprocessor

`# code` works on Hen code, not on text. Generated code is checked like any
other code: its syntax, its types and its names.

| C preprocessor trap | `# code` |
|---------------------|----------|
| A misspelt name in `#if` is quietly `0` | an unknown name is a compile error; test for it with `declareof(x)` |
| The condition knows no types: `#if sizeof(int) == 4` does not work | the condition is a Hen expression, with types, `sizeof` and procedures |
| Code is pasted as text, so `2 * X` with `#define X 1 + 1` gives `3` | code is parsed before it is placed, so it keeps its meaning |
| A macro with two statements breaks an `if` without braces | a code string is parsed where it is placed, as one piece |
| Macro names ignore scopes and collide with ordinary names | a `cdstr` is a variable, with a scope like any other |
| Errors point at the expanded text, with the wrong line | errors point at the code that was written |
| Half-written code is only noticed after expansion, if at all | every branch is parsed, even the one that is dropped |

:::{seealso}
- [Compiler Instructions](compiler_instructions.md) for every instruction.
- [Platforms and Features](platform.md#feature-enums) for testing what the
  platform has.
:::
