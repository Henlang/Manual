# `# include`

Rename `# include` to `# import`

---

Noted the space inbetween `#` and the command is optional.

```
# include
#include
#     include
```

are all OK

---

# Literals

Numbers can have underscore for readability

0b1_000_000
4_000_000_000

Underscore can be anywhere inbetween digits

## Character

0c"😀" can act like a an array of numbers since it must support utf-8.
utf-8 can go up to 4 bytes for unicode and more for graphemes. Incase it can not fit in a single integer and array of integer must be used for storage and comparison.

```
s032 a = 0c"😀";
```

### Block Strings

This uses 3 double quotes and stores text as is including literal newline 

```
"""
3-double quotes create a block string.
That reads text newlines
to allow strings to break
like this.
"""

"""3-double quotes create a block string.
That reads text newlines
to allow strings to break
like this."""

"""\
3-double quotes create a block string.
That reads text newlines
to allow strings to break
like this.\
"""
```

Backslash ignore literal newline

```
"""One the Same line""" # -- same as a regular newline but whats the point 🤷
```

## Raw Strings

Escape sequences are ignored. if you want a string to be a simple text representation and ignore all special symbols then use a raw string via \r

```
\r"This is a raw string. Blackslash \ means nothing here likewise curly brace {}";
\r"C:\\paths\" #-- useful for representing paths
```

## Hex and Unicode in Normal/Format Strings Strings

```
"Hello, I am \c0xffeedd\e years old";
"I am \c0uddee1100\e years old";
"\c65\elrick is my name";
```

uses \e to terminate.

---

## Ranges

Ranges creates a sequence of values without explicitly listing out the values. It uses `..` in between two numeric values. Ranges are inclusive.

`1..20; # -- 1 to 20 inclusive`

A range value is a series of items. can be use initialize an array. can be used in a for loop.

```
1..20; # -- 1 to 20 inclusive
0..20 of(.iterate (.next =.current + 2)); # -- verbose? need to be concise?
```

`of` gives the context of the preceeding expression.
in the above we a updating the iterate call back
to tell it to skip every second number in the series

```
1..20 == 1..=20; # == range stops at exactly 20 ( or less or first greater if it has a custom iterate logic that doesn't land exactly on 20)
1..<20 # -- range stops less than 20
1..>20 # -- range stops at first greater than 20
```

---

type defaults should have the same syntax highlight as types

---

`# import if ` is really a `#import` feature where it imports code selected from through logic choice mostly `if`. not a if feature.

---

compiler command should have a command like syntax highlight. comment can remain the same.

---

# Compiler instructions

We have `# import` and it has several features `file`, `module`, `code` etc


