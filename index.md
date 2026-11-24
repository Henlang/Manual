# The Hen Programming Language

**A simple, modern, safe, low-level programming language.**

Hen is built for writing drivers, libraries and native applications: the work
C has always done, with a cleaner syntax and safety built into the compiler.

```hen
type Count as s032;   # -- Count is now another name for s032
var LIMIT as 100;     # -- compile-time constant

# -- ! Status register of the device.
@(.volatile)
u008 status;          # -- zero-initialized by default

if status < LIMIT {
    status += 1;
}
```

:::{warning}
Hen is still being designed. Syntax in this manual can change. Pages mark
unsettled areas with a purple **Design note** box, and every open question is
collected in [Design Notes](design_notes.md).
:::

## Where to start

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} New to Hen
:link: introduction
:link-type: doc

What Hen is, what it is for, and how it compares to C.
:::

:::{grid-item-card} The basics
:link: comment
:link-type: doc

Comments, literals, variables, attributes and procedures.
:::

:::{grid-item-card} Types
:link: primitive_types
:link-type: doc

Integers, booleans, reals, raw data, structs, arrays and pointers.
:::

:::{grid-item-card} Macro programming
:link: macro
:link-type: doc

Constants, type aliases, compile-time logic and code generation.
:::
::::

```{toctree}
:caption: Getting Started
:maxdepth: 2
:hidden:

introduction
memory_safety
```

```{toctree}
:caption: The Basics
:maxdepth: 2
:hidden:

comment
literal
range
variable
operator
attribute
control_flow
loop
procedure
error_handling
```

```{toctree}
:caption: Types
:maxdepth: 2
:hidden:

primitive_types
void
complex_types
struct
union
enum
destructuring
template
array
pointer
high_level_types
cast
platform
```

```{toctree}
:caption: Macro Programming
:maxdepth: 2
:hidden:

macro
compiler_instructions
automation
allocator
module
```

```{toctree}
:caption: Reference
:maxdepth: 2
:hidden:

keywords
declarations
glossary
quick_reference
design_notes
writing_the_manual
```
