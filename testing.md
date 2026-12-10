# Tests and Asserts

Tests are written next to the code they test, with `# test`. `assert`
checks that something holds, in a test or anywhere else.

## Writing a test

```hen
proc add as (sint a, sint b) sint { return a + b; }

# test "add" {
    assert(add(2, 3) == 5);
}
```

A test has a name and a block. It sees everything in its module, private
labels too.

Tests are never part of the program. The compiler takes them out of the
source and builds them as a separate unit, named after the file they came
from: the tests in `op.hen` become the unit `op.test`. Nothing is written
into your source folder, and the program built from `op.hen` has no trace
of them.

## assert

`assert` checks a condition. A message can be given as well:

```hen
assert(count > 0);
assert(count > 0, "count must be positive");
assert(false, "always fails");
```

It is checked as early as possible:

| The compiler can prove | Result |
|------------------------|--------|
| the `assert` is reached and fails | a compile error, with the message |
| the `assert` holds | nothing is left in the program |
| neither | a check while the program runs: it aborts if the condition is false |

A compile error needs both: the `assert` is always reached, and it always
fails. An `assert` that may not be reached is left for the program to
check:

```hen
assert(sizeof(sint) == 8);       # -- known while compiling: checked now

proc pick as (bool c) {
    if c then assert(false, "c must be false");    # -- reached only if c: checked while running
}
```

`assert` is not only for tests. It stays in the program in every build,
release builds too, as the other checks Hen adds do.

:::{admonition} Design note
:class: design

New. Open: how tests are run and reported, and whether a release build
can be told to leave `assert` out. See
[Design Notes](design_notes.md#tests-and-asserts).
:::

:::{seealso}
- [Compiler Instructions](compiler_instructions.md#test)
- [Compile-Time Code](compile_time.md)
:::
