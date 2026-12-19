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
:link: variable
:link-type: doc

Variables, constants, operators, control flow, loops and procedures.
:::

:::{grid-item-card} Memory
:link: memory_safety
:link-type: doc

Memory safety, resources and ownership, and allocators.
:::

:::{grid-item-card} Compile time
:link: compile_time
:link-type: doc

Constants, `is`, `# run` and `# code`: work done while compiling.
:::
::::

```{toctree}
:caption: Getting Started
:maxdepth: 2
:hidden:

introduction
```

```{toctree}
:caption: The Basics
:maxdepth: 2
:hidden:

comment
literal
variable
operator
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
array
pointer
struct
union
enum
destructuring
template
cast
high_level_types
```

```{toctree}
:caption: Memory
:maxdepth: 2
:hidden:

memory_safety
resources
allocator
```

```{toctree}
:caption: Compile Time
:maxdepth: 2
:hidden:

compile_time
automation
object
testing
module
foreign
heni
platform
```

```{toctree}
:caption: Samples
:maxdepth: 2
:hidden:

samples/general
samples/memory
samples/file
samples/automation
samples/complete
samples/raytracer
samples/stress
samples/showcase
```

```{toctree}
:caption: Under Consideration
:maxdepth: 2
:hidden:

todo/others
```

```{toctree}
:caption: Reference
:maxdepth: 2
:hidden:

compiler_instructions
attribute
keywords
declarations
glossary
quick_reference
design_notes
writing_the_manual
```
