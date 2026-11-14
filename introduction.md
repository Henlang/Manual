# Introduction

## What is Hen?

Hen is a simple, modern, safe, low-level programming language. Its primary
purpose is writing drivers and native applications. It can be compared to the
C programming language.

Simple
: Syntax that is easy to read and easy to write.

Modern
: Modern features are part of the language, not bolted on.

Safe
: Multiple safety features help make sure safe code is written.

Low-level
: Direct memory management when you need it, and other low-level access.

## What can Hen be used for?

Everything C has been used for, and more. To name a few:

- Drivers
- Libraries
- Apps
- Games

## A first look

```hen
# -- Variables start at zero unless you say otherwise.
s032 count;

# -- Types say exactly how big they are: s032 is a signed 32-bit integer.
u008 flags = 0b1010;

if count == 0 then
    count = 10;
end
```

:::{seealso}
- [Comments](comment.md) for the `# --` syntax.
- [Primitive Types](primitive_types.md) for how type names like `s032` are built.
- [Variables](variable.md) for initialization rules.
:::

## How to read this manual

Each page covers one part of the language. Colored boxes carry the same
meaning everywhere:

:::{note}
Extra detail that is useful but not essential.
:::

:::{tip}
A recommended way of doing something.
:::

:::{warning}
Something that can cause bugs or surprise you.
:::

:::{admonition} Design note
:class: design

A part of the language that is still being decided. The details are in
[Design Notes](design_notes.md).
:::
