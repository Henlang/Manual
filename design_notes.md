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
- `0c"..."` is a UTF-8 character. Officially it is `data`, and it can be cast
  to an integer. When it does not fit in one integer it acts as an array of
  integers.
- `0u00A9` is a number, like the other numeric literals.
- Reals can carry an exponent, `XeY`. `X` is an integer, an integer with a
  trailing point, or a real. `Y` is an integer with an optional sign. `e`
  and `E` are the same.
- A character literal is a string with a single-character rule enforced.
- `"""` makes a block string that keeps its line breaks. A backslash at the
  end of a line removes that line break.
- `\r"..."` is a raw string: no escapes, no `{ }` replacement.
- `\r` and `\f` work on block strings too.
- `\c[65]` inserts a character from an escape sequence inside a string. A
  grapheme lists its numbers: `\c[0uff,0ufe]`. This replaces the earlier
  `\c65\e` form.

### Ranges

**Status:** Settled

**Decision:** `a..b` is an inclusive range. `..=` is the same, `..<` stops
before the end, `..>` stops at the first value past the end. `of ( ... )`
gives context to the expression before it. `of (.step=2)` is the shortcut
for a fixed step, and `of(.iterate ( ... ))` is the explicit form.

### Static arrays

**Status:** Settled

**Decision:** `[10 sint]` is a static array of fixed size. `[_ sint]` and
`[sint]` take their size from the values. Values go in `{ }`, with `.[n]=`
to pick an element, `.[a..b]=` to pick several and `...value` for all the
remaining ones. Declared at the top of a module it is a storage array;
declared in a procedure it is a stack array. A single unit and a one-element
array are equivalent.

### Equivalent types

**Status:** Settled

**Decision:** Low-level types (`[sint]`, `^sint`) are exactly their data, as
in C, and are tracked by the compiler at compile time only. Each has a
built-in dynamic equivalent (`Array<sint>`, `Pointer<sint>`) that keeps the
tracked information in the compiled program. The two convert automatically.
Exporting a low-level type is allowed, and then the programmer is
responsible for it.

**Why:** What you see is what you get. A low-level type never grows hidden
fields, and safety across an export is something you opt into by choosing
the dynamic type.

### Pointers

**Status:** Settled

**Decision:** `^T` is a pointer to `T`, `ptrof(x)` takes an address, and
`^void` points to something unknown. A pointer is a resource. The compiler
tracks the pointed-to type and rejects assigning a pointer of one type to a
pointer of another.

### Pointer assignment passes the address

**Status:** Recommended

**The question:** Should `pi = pr;` pass the pointer value (the address),
with a separate spelling for the value pointed to? Or should plain
assignment dereference automatically, with a separate spelling for passing
the address?

**Decision:** Plain assignment passes the address. Reaching the value is
always written out.

**Why:**

- A pointer variable holds an address. `pi = pr;` copying what the variable
  holds is the same rule as every other variable. Automatic dereference
  would make pointers the one exception.
- What you see is what you get. A dereference reads or writes other memory.
  That is the risky part, so it should be the visible part.
- With automatic dereference, the type error you already designed
  (`pi = pr;` is a compiler error) would silently become a value conversion
  instead. The explicit form keeps that check.
- It matches what C programmers expect, and they are the audience.

**Spelling of dereference:** `pi.^` is recommended over `pi:`.

| | `pi:` | `pi.^` |
|-|-------|--------|
| Easy to see | no, one small mark that looks like punctuation | yes |
| Echoes the type | no | yes, `^sint` is declared with the same `^` |
| Chains | unclear: `p:.field` | `p.^.field` |
| Keeps `:` free | no | yes, for labels, struct fields or slices later |
| Fits the style of Hen | | yes, like `.[4]` and `.step` |

The manual shows `pi:` until this is confirmed.

### Embedding a file uses import binary

**Status:** Recommended

**The question:** `# import binary "f"` or `# import file data "f"`?

**Decision:** Keep `# import binary` only, and drop `# import file data`.

**Why:**

- Every other import feature is one word (`module`, `file`, `data`, `if`).
  One two-word feature makes the grammar harder to describe and to parse.
- `file` alone means "source code" and `data` alone means "a string". Put
  together they mean a third thing, which the reader cannot work out from
  the parts.
- Two spellings for one job means every reader has to learn both.

**Trade-off:** `binary` also embeds text files, so the name is slightly
narrow. `# import embed` or `# import bytes` would avoid that if it bothers
you.

The manual documents both spellings for now, as in the concept design.

### Runtime and dynamic are different words

**Status:** Recommended

**The question:** "Dynamic" was being used for two things: what happens
while the program runs, and the dynamic equivalent types.

**Decision:**

| Meaning | Word |
|---------|------|
| while the compiler is working | compile time |
| while the compiled program is running | runtime |
| a type that carries tracked information into the program | dynamic type |
| the matching type for a low-level type | dynamic equivalent |
| a type that is exactly its data | low-level type |

"Dynamic" is never used to mean "at runtime". The [Glossary](glossary.md)
holds these definitions and the manual follows them.

**If you want the word "dynamic" gone completely:** "carrier type" says what
these types do, which is carry the compiler's information across the
compile boundary. `Array<sint>` would be "the carrier type of `[sint]`".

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

12. **"Arrays that can not change".** The manual reads this as "the size
    cannot change", since the examples assign to elements (`x[0] = 50;`).
    Confirm.

13. **Booleans from integers.** Signed integers convert to boolean
    automatically. Do unsigned integers convert as well?

14. **Attribute meanings.** `.volatile` and `.register` are documented with
    their usual C meanings. Confirm, and list the other attributes.

15. **`..=` with a custom step.** The concept design says `..=` stops "at
    exactly 20 (or less or first greater if it has a custom iterate logic
    that doesn't land exactly on 20)". Which is it when the step skips over
    20: stop below, or stop at the first value past it? As `..<` and `..>`
    already cover those two, the simplest rule is that `..` and `..=` never
    go past the end.

16. **`# import code`.** An earlier concept design listed `code` among the
    import features. What does it do, and is `if` written as
    `# import if ...` or `# import code if ...`?

17. **Quotes in raw strings.** The manual says a raw block string
    `\r"""..."""` can hold double quotes, since only `"""` ends it. Confirm.

18. **Casting a character.** A character is `data` that can be cast to an
    integer. Is `s032 a = 0c"😀";` an automatic cast, or should a cast be
    written out? And what happens when the character does not fit: a compile
    error, or must the variable be an array?

19. **Numbers in `\c[ ]`.** `\c[0xffeedd]` and `\c[0uddee1100]` are
    documented as written. Is each number a code point or raw UTF-8 bytes?

20. **Assigning a unit to a longer array.** `x = 44;` is shown for a
    one-element array. Is it an error for `[10 sint]`, or does it set every
    element?

21. **`# import module "io";` without `as`.** The array example imports a
    module with no local name. Is `as` optional, and what name is used then?

22. **Procedures.** `proc { ... }` and `proc Array<sint> { return x; }`
    appear without a name. How is a procedure named, and how are parameters
    written?

23. **Where does `^[data] x = "Hello World";` put the array?** It creates a
    static array and points at it. Is that array storage or stack when the
    line is inside a procedure?

24. **`# import data "Hello World";`** How is the embedded string reached
    afterwards? The example gives it no name.

25. **Conversion in the other direction.** A static array converts to
    `Array` automatically on export. Does an `Array` convert back to
    `[sint]` automatically, and what is checked when it does?
