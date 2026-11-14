# Design Notes

Hen is still being designed. This page records decisions that were made, why
they were made, and the questions that are still open.

:::{note}
Decisions marked **Recommended** were proposed while tidying the manual. They
are what the rest of the manual documents, but they are not final until you
confirm them.
:::

## Decisions

### macro if blocks

**Status:** Recommended

**Decision:** `macro if` uses `begin ... else ... end`, and the block never
has scope.

```hen
macro if x == 40 begin
sint a = 20;
else
sint a = 5;
end
```

**Why:** A `macro if` inserts source code. If it had scope, a declaration it
inserted would vanish at the end of the block, which defeats the purpose.
`begin` and `end` do not look like braces, so nobody expects a scope from
them.

**Rejected alternatives:**

| Idea | Problem |
|------|---------|
| Scopeless block `#{ ... #}` | A second kind of block to learn, used in only one place. Easy to confuse with `{ ... }`. |
| Braces are scopeless, double braces `{{ ... }}` add scope | One extra character silently changes scoping. `{ }` would mean "scope" in regular code and "no scope" after `macro`, the opposite meaning in the same file. |

**Follow-up:** if scoped code is wanted inside a `macro if`, the simplest
rule is to write an ordinary scoped block inside the `begin ... end`. No
special syntax is needed.

### as versus =

**Status:** Settled (from the drafts)

**Decision:** `as` binds a constant, `=` binds something that can change. The
same rule applies to `type` and to `var`.

**Why:** One rule to learn, and the reader can tell from a single word
whether a name can ever be rebound.

### Closing a documentation block

**Status:** Settled (from the drafts)

**Decision:** The `!` or `!<` marker is optional on the closing line of a
multiline documentation comment. `# -- ]]` closes any multiline comment.

### Comments always use `# --`

**Status:** Recommended

**Decision:** A bare `#` is never a comment. One draft example used
`# integers...` as a comment; it has been changed to `# --`.

**Why:** `#` followed by a word is a compiler instruction. Allowing bare `#`
comments would make `# include this later` ambiguous.

## Open questions

These need an answer before the pages that mention them can be finished.

1. **One-line `if`.** The drafts use both `if c == 3 then b *= 4;` and
   `if x < 20 then ... end`. With both, the compiler cannot tell where an `if`
   stops without looking at line breaks.
   *Recommendation:* always require `end`, so the one-liner becomes
   `if c == 3 then b *= 4; end`.

2. **Scope of a regular `if`.** The manual says a regular `if` block has its
   own scope and can shadow outer variables. This was read from the draft
   example that declares `sint z` inside an `if`. Is that the intent, and
   should shadowing be allowed at all? Many safe languages warn on it.

3. **`else if` chains.** How is a chain written for `if` and for `macro if`?

4. **`void y = none;`** What does a variable of type `void` mean, given
   `void` has no size?

5. **Using a variable before it is declared.** A draft example wrote
   `var x = y;` one line *before* `s032 y = 5;`. Is declaration order
   meant to be free, or was that a slip? The manual currently shows `y`
   declared first.

6. **Naming complex types.** The drafts show only anonymous `struct`,
   `union` and `enum`. `type point as struct { ... };` would follow naturally
   from the `as` rule. Is that the plan?

7. **Pointers and arrays.** `^[u008] x = "Hello World";` appears once. What
   are the rules for `^` and `[ ]`? Does `[u008]` carry a length?

8. **Booleans from integers.** Signed integers convert to boolean
   automatically. Do unsigned integers convert as well?

9. **Attribute meanings.** `.volatile` and `.register` are documented with
   their usual C meanings. Confirm, and list the other attributes.

10. **`# line` labels.** In the `macro if` example, `# error` refers to the
    label `aa`, which is defined in the branch that was *not* taken. Can a
    discarded branch still define a label?

11. **`0u` literals.** `0u00A9` is documented as an integer holding a
    unicode code point. Should it be `data` instead, like `0c"A"`?
