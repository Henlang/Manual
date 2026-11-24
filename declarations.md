# Reading Declarations: C and Hen

C declarations are famous for being hard to read. There are whole articles,
and even rules with names (the "clockwise spiral rule", the "right-left
rule"), just for working out what a C declaration means. This page sets C
and Hen side by side.

## Why C is hard to read

In C, a declaration is written the way the variable is **used**. `int *p`
says "`*p` is an `int`", so `p` is a pointer to an `int`. The parts of the
type sit on **both sides** of the name, with different precedence:

- `*` (pointer to) goes on the left;
- `[ ]` (array of) and `( )` (function returning) go on the right, and
  bind more tightly than `*`;
- parentheses are needed to change that order.

To read one, you start at the name and spiral outwards, right before left,
stepping out of each pair of parentheses.

```c
int *a[10];       // array of 10 pointers to int
int (*a)[10];     // pointer to an array of 10 int
```

Only the parentheses tell those two apart.

## How Hen reads

In Hen the whole type comes **before** the name, and it reads **left to
right**, in plain words:

| Hen | Read it as |
|-----|------------|
| `^` | pointer to |
| `[10 ...]` | array of 10 |
| `proc((...) R)` | procedure taking `...` and returning `R` |
| `@(.ro) ^` | pointer to read-only |

```hen
[10 ^sint] a;     # -- array of 10 pointers to sint
^[10 sint] b;     # -- pointer to an array of 10 sint
```

There is no precedence to learn and no parentheses to count. The order you
read is the order you write.

Following a pointer is written **after** the name, one `^` per level, so
it never mixes with the type:

| Meaning | C | Hen |
|---------|---|-----|
| the value `p` points to | `*p` | `p^` |
| two levels down | `**pp` | `pp^^` |
| an element through a pointer to an array | `(*pa)[2]` | `pa^[2]` |

## Side by side

| Meaning | C | Hen |
|---------|---|-----|
| an integer | `int x;` | `sint x;` |
| pointer to an integer | `int *p;` | `^sint p;` |
| array of 10 integers | `int a[10];` | `[10 sint] a;` |
| array of 10 pointers to integers | `int *a[10];` | `[10 ^sint] a;` |
| pointer to an array of 10 integers | `int (*p)[10];` | `^[10 sint] p;` |
| pointer to a pointer to bytes | `char **argv;` | [`^^[? data] argv;`](pointer.md#pointer-to-a-pointer) |
| array of 3 arrays of 4 integers | `int m[3][4];` | `[3 [4 sint]] m;` |
| procedure returning a pointer | `int *f(void);` | `proc f as () ^sint;` |
| pointer to a procedure | `int (*fp)(int, int);` | `proc((sint, sint) sint) fp;` |
| array of 4 procedure pointers | `void (*handlers[4])(void);` | `[4 proc(())] handlers;` |
| procedure returning a procedure pointer | `int (*get(void))(int);` | `proc get as () proc((sint) sint);` |
| pointer to a procedure that returns a pointer to an array | `int (*(*fp)(int))[10];` | `proc((sint) ^[10 sint]) fp;` |
| pointer to an array of 5 procedure pointers, each returning a pointer to bytes | `char *(*(*x)[5])(void);` | `^[5 proc(() ^[? data])] x;` |

### The classic: signal

C's `signal` takes a signal number and a handler, and returns the old
handler. Its declaration is the usual example of how hard C can get:

```c
void (*signal(int sig, void (*func)(int)))(int);
```

The same in Hen:

```hen
proc signal as (sint sig, proc((sint)) func) proc((sint));
```

Read left to right: `signal` is a procedure taking a `sint` and a procedure
of `(sint)`, and returning a procedure of `(sint)`.

C programmers usually tame it with a `typedef`. Hen has the same tool,
`type`:

```c
typedef void (*handler_t)(int);
handler_t signal(int sig, handler_t func);
```

```hen
type Handler as proc((sint));
proc signal as (sint sig, Handler func) Handler;
```

## Bytes: one, or many?

`data` is a [type default](platform.md#type-defaults), usually `d008`: one
byte. So `^data` is a pointer to **one** byte. C's `char *` can point at
one character or a whole string, and the type does not say which. In Hen it
does:

| Meaning | C | Hen |
|---------|---|-----|
| one byte | `char *p;` | `^data p;` |
| bytes, length unknown | `char *p;` | `^[? data] p;`, or the short form `^[data] p;` |
| exactly 16 bytes | `char (*p)[16];` | `^[16 data] p;` |

## Constant and read-only

C's `const` changes meaning with its position: before the `*` it is about
the data, after it the pointer. Hen splits the two jobs:
[`as`](variable.md#constants) fixes the variable, and `@(.ro)` makes the
data read-only.

| Meaning | C | Hen |
|---------|---|-----|
| read-only data | `const char *p;` | `@(.ro) ^[data] p = text;` |
| constant pointer | `char *const p = buf;` | `^[data] p as buf;` |
| both | `const char *const p = buf;` | `@(.ro) ^[data] p as buf;` |
| a constant | `const int n = 10;` | `sint n as 10;` |

See [Constant pointers and read-only data](pointer.md#constant-pointers-and-read-only-data).

## How well does Hen do?

- **Types read left to right**, with no spiral and no precedence. Every row
  above is read in one pass.
- **Arrays and pointers nest the same way.** `[3 [4 sint]]` and `^^[data]`
  stack in the order they are read.
- **The name always comes last.** A long type never hides the name in the
  middle, as `signal` does in C.
- **Procedure types are the busiest part.** `proc((sint) sint)` needs two
  pairs of parentheses, one for `proc( )` and one for the parameters. With
  many of them, naming the signature with `type`, as above, reads best.

:::{seealso}
- [Pointers](pointer.md)
- [Static Arrays](array.md)
- [Procedure pointers](procedure.md#procedure-pointers)
- Further reading on C:
  [Untangling complex C declarations](https://medium.com/@bartobri/untangling-complex-c-declarations-9b6a0cf88c96)
  and [How to read C declarations](https://blog.parr.us/2014/12/29/how-to-read-c-declarations/).
:::
