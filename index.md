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

main {
    if status < LIMIT {
        status += 1;
    }
}
```

:::{warning}
Hen is still being designed: syntax in this manual can change. See
[Current Limitations](limitations.md) for what Hen does not do yet, and
[Design Notes](design_notes.md) for what is not settled.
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

:::{grid-item-card} Modules and C
:link: module
:link-type: doc

Modules, libraries, calling C and being called from it, and heni.
:::

:::{grid-item-card} Tools
:link: henc
:link-type: doc

henc, building with CMake, and CommonLibrary.
:::
::::

Get the binaries at [https://algodal.itch.io/hen-programming-language](https://algodal.itch.io/hen-programming-language)

```{toctree}
:caption: Getting Started
:maxdepth: 2
:hidden:

introduction
limitations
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
threads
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
platform
```

```{toctree}
:caption: Modules and C
:maxdepth: 2
:hidden:

module
libraries
foreign
heni
linker_script
```

```{toctree}
:caption: Tools
:maxdepth: 2
:hidden:

henc
building
common_library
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
:caption: Reference
:maxdepth: 2
:hidden:

compiler_instructions
attribute
keywords
declarations
glossary
quick_reference
how_hen_is_made
grammar
design_notes
writing_the_manual
```

```{toctree}
:caption: Under Consideration
:maxdepth: 2
:hidden:

todo/others
```

```{toctree}
:caption: Help
:maxdepth: 2
:hidden:

reporting_problems
legal
```
