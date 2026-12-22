# Enums

An enum is a set of allowed values. A variable of an enum type can only
hold one of the values the enum lists.

## Integer enums

With an integer type, an enum behaves like C. Values count up from `0`, or
from the last value set explicitly.

```hen
type Color as enum sint {
    RED = 0,
    BLUE,     # -- 1
    GREEN     # -- 2
};

type Feeling as enum sint {
    RED = 6,
    BLUE = 7,
    GREEN = 10
};
```

With no type, an enum is `sint`:

```hen
type Mode as enum { READ, WRITE };    # -- enum sint
```

## Using a value

| Written as | Form |
|------------|------|
| `Color c = RED;` | implicit: the compiler takes `RED` from the type being assigned to |
| `Color d = Color.BLUE;` | explicit |

```hen
Color c = RED;              # -- Color.RED
Feeling e = GREEN;          # -- Feeling.GREEN
Feeling f = Feeling.BLUE;
```

Two enums can use the same labels, as `Color` and `Feeling` do. The type on
the left decides which one is meant.

A label alone works wherever the type is known: a declaration, an
assignment, a call argument, a `return`, a comparison and a `when`:

```hen
bool warm = c == RED;       # -- c is a Color: Color.RED
paint(GREEN);               # -- proc paint as (Color c)
```

An enum from a module imported with
[`.unprefix`](module.md#unprefixing-names) has its labels named without the
prefixes.

## Casting to the base type

An enum is its base type. A cast converts an enum value to its base type,
and a value of the base type back to the enum, both while compiling and
while the program runs:

```hen
Color c = RED;
sint n = cast(c);     # -- the base type's number
Color d = cast(n);    # -- back to the enum
```

## Comparing

Two values of the same enum compare with `==` and `!=`, and with `<`, `>`,
`<=` and `>=` in the order of their base type's numbers. An enum compared
with an integer is a compile error unless the integer is a cast, or a
literal the enum lists (see [Enumerating literals](#enumerating-literals)):

```hen
Color c = RED;
bool same = c == Color.GREEN;           # -- ok: both Color
bool zero = c == 0;                     # -- compile error: cast it
bool also = cast<sint>(c) == 0;         # -- ok
```

## Enumerating literals

An enum can list plain values instead of labels.

```hen
type Size as enum s016 {
    8,
    16,
    32
};

Size s = 16;    # -- ok
Size t = 40;    # -- compile error: 40 is not in Size
```

## Labels and literals together

How labels and literals are combined matters.

**Listed separately**, a literal is a value of its own, even if a label has
the same number:

```hen
type Color as enum sint {
    RED = 0,
    BLUE,
    GREEN,
    0,    # -- a different value from RED
    1,
    2
};
```

:::{warning}
This is allowed, but it is bad practice. A reader has to know the rule to
tell `RED` and `0` apart.
:::

**Joined with `or`**, a label and a literal are the **same** value:

```hen
type Color as enum sint {
    RED or 0,
    BLUE or 1,
    GREEN or 2,
    PURPLE or,    # -- the number is filled in: 3
};

Color c = RED;
Color d = 0;    # -- the same as RED
Color e = 4;    # -- compile error
```

`RED or 0` sets `RED` to `0`, as `=` would, and also lets `0` be written
for it.

### No literal twice

A literal can appear only once in an enum, whether it is listed on its own
or joined to a label with `or`. Otherwise the compiler could not tell which
value `10` means. Labels set with `=` can share a number, because they do
not make the number a value of its own.

```hen
enum s032 {
    5,
    10,
    10        # -- compile error: 10 twice
} _;

enum s032 {
    A or 5,
    B or 10,
    10        # -- compile error: B or 10 already lists 10
} _;

enum s032 {
    A or 5,
    B or 10,
    C or 10   # -- compile error: 10 twice
} _;

enum s032 {
    A = 5,
    B = 10,
    C = 10    # -- ok: labels only
} _;

enum s032 {
    A or 5,
    B or 10,
    C = 10    # -- ok: C is a label for 10, not a second 10
} _;
```

## Enums of other types

An enum can hold values of any type, such as a struct. The compiler then
needs to know how to tell two values apart, so the enum must give a
**match procedure** with `# .match`.

```hen
type Book as struct {
    [20 data] name;
    sint id;
};

# -- ! Whether two names match exactly: the same length, the same bytes.
# -- ! A template, so each array keeps its length; none is passed apart.
proc compare as @(.pure) <@(.array) type A, @(.array) type B> (A a, B b) bool {
    if countof(a) != countof(b) then return false;
    for 0..<countof(a) -> u064 i {
        if a[i] != b[i] then return false;
    }
    return true;
}

type BookType as enum Book {
    # .match @(.pure) (Book, Book) bool {
        return compare($1.name, $2.name);
    }

    ALFRED = {"alfred", 1},
    FRANK  = {"frank", 2}
};
```

The match procedure:

- takes two values of the enum's type, or pointers to them,
- returns a `bool`,
- must be marked [`@(.pure)`](procedure.md#pure-procedures), so it cannot
  allocate resources or touch anything outside its parameters.

Because the match procedure is pure, the compiler runs it while
compiling on every pair of values: two values that match each other are a
compile error, as two equal values are in an integer enum.

:::{note}
Enums cannot be [templates](template.md).
:::

:::{seealso}
- [Control Flow](control_flow.md#which-and-when) for choosing by an enum
  value.
- [Structs](struct.md)
:::
