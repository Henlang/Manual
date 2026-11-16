# Design Notes

Hen is still being designed. This page records decisions that were made, why
they were made, and the questions that are still open.

:::{note}
**Settled** decisions come from the concept designs. **Recommended**
decisions were proposed while tidying the manual: they are what the manual
documents, but they are not final until you confirm them.
:::

## Decisions

### if has a block form and a single statement form

**Status:** Settled

**Decision:** `if condition { ... }` for a block, `if condition then ...;`
for exactly one statement. `else if` and `else` follow the same two forms.
The earlier `then ... end` form is gone.

**Why:** It is always clear where an `if` finishes. Braces close a block, and
`then` covers one statement.

### Code generation is an import feature

**Status:** Settled

**Decision:** `# import if condition { ... } else { ... };` imports code
chosen by a condition. Its braces have no scope.

**Why:** It is a feature of `# import`, not a kind of `if`: it imports code
selected through a logic choice, and `if` is the most common choice. Braces
after `# import` hold "the code to bring in", not a scope. This replaces
three earlier ideas: the scopeless block `#{ ... #}`, double braces
`{{ ... }}`, and `macro if ... begin ... end`.

:::{warning}
Braces mean "scope" after `if` and "no scope" after `# import if`. The manual
points this out wherever the two meet. It is worth keeping an eye on whether
it confuses people in practice.
:::

### macro means run at compile time

**Status:** Settled

**Decision:** `macro` in front of a construct (`macro if foo() then ...;`,
`macro bar();`) runs it during compilation. The procedures involved must be
fully resolvable at compile time. `macro` no longer generates code; that is
the job of `# import if`.

### Macro keyword changes

**Status:** Settled

**Decision:** `def` is renamed `isdef`. `is` is removed.

### Uninitialized variables use void(_)

**Status:** Settled

**Decision:** `s032 x = void(_);` leaves `x` uninitialized. The `none` keyword
is removed.

### import brings in everything from outside

**Status:** Settled

**Decision:** `# include` is renamed `# import`. It has several features:
`# import module`, `# import file`, `# import data` and `# import if`.
`# embed` is removed, and so is the original `import module "std::math" as
math;` statement.

**Why:** A module is not pasted in the way a file is, so "include" was the
wrong word for it. "Import" fits modules, files, data and selected code
alike.

### The space after `#` is optional

**Status:** Settled

**Decision:** `# import`, `#import` and `#     import` are the same
instruction. The manual writes one space.

### Compiler instructions end with a semicolon

**Status:** Recommended

**Decision:** Every compiler instruction ends with `;`. Comments are the only
exception.

**Why:**

- `# import if` spans several lines, so "an instruction ends at the end of
  the line" cannot be the rule.
- One rule for statements and instructions is easier to learn than two.
- An instruction can share a line with other code, as in
  `macro if foo() then # print "hello";`.

The concept designs wrote some instructions without `;` (`# line set 40`,
`# feature USE_R080_TYPE`, `# redefine sint=s032`). The manual adds it.

### Platform support: features, redefine and feature enums

**Status:** Settled

**Decision:** Core features plus requested features (`# feature`). An
unsupported feature is a compile error. Handle it with `--redefine` on the
command line (recommended) or by testing a `HAS_` feature enum in code. This
replaces the earlier `HAVE_` defines.

### Type defaults

**Status:** Settled

**Decision:** `sint`, `uint`, `real`, `bool` and `data` are weakly defined by
the compiler per platform. They can be redefined with `--redefine`
everywhere, or with `# redefine` per module. Code redefinition is only allowed
for type defaults, and labels that use it in their signature cannot be
exported.

### as versus =

**Status:** Settled

**Decision:** `as` binds a constant, `=` binds something that can change. The
same rule applies to `type`, to `var`, and to typed constants such as
`sint x as 10;`.

### Attributes go before the declaration

**Status:** Settled

**Decision:** `@( ... )` is written before the declaration. A separate line
is optional.

### Closing a documentation block

**Status:** Settled

**Decision:** The `!` or `!<` marker is optional on the closing line of a
multiline documentation comment. `# -- ]]` closes any multiline comment.

### Comments always use `# --`

**Status:** Recommended

**Decision:** A bare `#` is never a comment, because `#` followed by a word
is a compiler instruction.

### Literal additions

**Status:** Settled

**Decision:**

- Numbers may contain `_` anywhere between digits.
- `0c"..."` is a UTF-8 character as a number. When it does not fit in one
  integer it acts as an array of integers.
- `"""` makes a block string that keeps its line breaks. A backslash at the
  end of a line removes that line break.
- `\r"..."` is a raw string: no escapes, no `{ }` replacement.
- `\c` number `\e` inserts a character by number inside a normal or format
  string.

### Ranges

**Status:** Settled

**Decision:** `a..b` is an inclusive range. `..=` is the same, `..<` stops
before the end, `..>` stops at the first value past the end. `of( ... )`
gives context to the expression before it, such as a custom `iterate`.

## Open questions

These need an answer before the pages that mention them can be finished.

1. **The feature enum example.** The concept design reads:

   ```hen
   if !HAS_R064_TYPE {
       r064 x = 40.5;
   }
   else
   {
       r032 x = 40.5;
   }
   ```

   Two things look like slips, and the manual changes both:

   - The `!` uses `r064` when the platform does *not* have it. The manual
     drops the `!`.
   - With a regular `if`, `x` is scoped to the braces and cannot be used
     afterwards. The manual uses `# import if`.

2. **`!` or `not`.** The example above uses `!`, while earlier examples use
   `not` (`not isdef z`). Are both allowed, or only one?

3. **`# line` labels.** An earlier draft had `# line aa:` to label a line and
   `{aa}` to refer to it in a message. The new design only shows
   `# line set 40`. The manual assumes labels are gone.

4. **`# error`.** It is not in the new concept designs, but it was not
   removed either. The manual keeps it.

5. **Feature names.** A feature is requested as `USE_R080_TYPE` and tested as
   `HAS_R064_TYPE`. Is the `USE_` / `HAS_` pairing the rule for every
   feature?

6. **`bool` default.** The example configuration lists `sint`, `uint`,
   `real` and `data`. What does `bool` map to by default?

7. **Scope of an `if` block.** The manual says a block has its own scope and
   can shadow outer variables. Is that the intent, and should shadowing be
   allowed at all? Many safe languages warn on it.

8. **`else then`.** In the single statement form the last branch is written
   `else then ...;`. Is `then` required after `else`, or optional?

9. **`macro if` with a block.** Only `macro if ... then ...;` is shown. Does
   `macro if ... { ... }` exist as well?

10. **Using a variable before it is declared.** An early draft wrote
    `var x = y;` one line *before* `s032 y = 5;`. Is declaration order meant
    to be free? The manual shows `y` declared first.

11. **Naming complex types.** Only anonymous `struct`, `union` and `enum`
    have been shown. `type point as struct { ... };` would follow naturally
    from the `as` rule. Is that the plan?

12. **Pointers and arrays.** `^[u008] x = "Hello World";` appears once. What
    are the rules for `^` and `[ ]`? Does `[u008]` carry a length?

13. **Booleans from integers.** Signed integers convert to boolean
    automatically. Do unsigned integers convert as well?

14. **Attribute meanings.** `.volatile` and `.register` are documented with
    their usual C meanings. Confirm, and list the other attributes.

15. **`0u` and `0c` literals.** Both are documented as numbers: `0u00A9`
    is a code point, `0c"A"` is the character's UTF-8 value. Confirm that
    `0c` is no longer `data`.

16. **A shorter step for ranges.** You asked whether
    `0..20 of(.iterate (.next = .current + 2))` is too verbose. For a fixed
    step, yes: the reader has to decode a callback to learn "count in twos".
    *Recommendation:* keep `.iterate` for unusual sequences and add a short
    form for the common case:

    ```hen
    0..20 of(.step = 2);
    ```

17. **`..=` with a custom step.** The concept design says `..=` stops "at
    exactly 20 (or less or first greater if it has a custom iterate logic
    that doesn't land exactly on 20)". Which is it when the step skips over
    20: stop below, or stop at the first value past it? As `..<` and `..>`
    already cover those two, the simplest rule is that `..` and `..=` never
    go past the end.

18. **Other `# import` features.** The concept design lists `file`,
    `module`, `code` "etc". What does `# import code` do, and is `if` written
    as `# import if ...` or `# import code if ...`? `# import data` is
    assumed to still exist.

19. **Quotes in raw strings.** Since backslash means nothing in `\r"..."`,
    a raw string cannot contain a double quote. Is there a way to write one,
    for example a raw block string `\r"""..."""`?

20. **Characters that do not fit.** `s032 a = 0c"😀";` fits in 32 bits.
    What happens when a character or grapheme is assigned to an integer that
    is too small: a compile error, or must the variable be an array?

21. **Numeric escapes.** `\c0xffeedd\e` and `\c0uddee1100\e` are
    documented as written. Is the number a code point or raw UTF-8 bytes?
