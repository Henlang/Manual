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
labels too. A test stands at the top of a module, beside the code it
tests: a `# test` inside a procedure is a compile error.

The name is only text. `# test "add"` does not name the procedure `add`,
and a test may share its name with anything.

### Suites

Tests can be grouped into suites with `in "name"`:

```hen
# test "add" in "calc" {
    assert(add(2, 3) == 5);
}
```

A test without `in` is not in a suite. A suite can hold any number of
tests, and the suite name is stored with the test metadata.

Tests are never part of the program. The compiler takes them out of the
source and builds them as a separate unit, named after the file they came
from: the tests in `op.hen` become the unit `op.test`. Nothing is written
into your source folder, and the program built from `op.hen` has no trace
of them.

## Running tests

Tests run as in Zig. `henc test op.hen` builds the unit `op.test` and runs
every test in it, each on its own. It prints the name of each test that
fails, with the message of the `assert` that stopped it, and a summary of
how many passed. The command exits with `0` when all pass, and with a
failure code otherwise, so a build script can stop on it.

```console
henc test op.hen
henc test op.hen --filter "add"    # -- only the tests whose names contain "add"
```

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
proc pick as (bool c) {
    if c then assert(false, "c must be false");    # -- reached only if c: checked while running
}

main {
    assert(sizeof(sint) == 8);       # -- known while compiling: checked now
}
```

`assert` is not only for tests. It stays in the program in every build,
release builds too, as the other checks Hen adds do, unless the build is
told to leave it out with `--no-assert`.

:::{seealso}
- [Compiler Instructions](compiler_instructions.md#test)
- [Compile-Time Code](compile_time.md)
:::
