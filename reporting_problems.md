# Reporting Problems

Hen is a work in progress, at version 0.1.0. Things will be wrong: a page
that says one thing while the compiler does another, an example that does
not compile, a link that goes nowhere, a sentence that is hard to follow.
Every report helps, however small.

**Report it on the manual's issue tracker:**
<https://github.com/Henlang/Manual/issues>

Choose **New issue**, then the form that fits:

| Form | For |
|------|-----|
| **Manual problem** | a mistake, a missing or unclear explanation, a broken example or link |
| **Compiler problem** | `henc`, `heni`, `hls` or CommonLibrary doing something wrong: a crash, a wrong error, wrong output |
| **Idea** | something Hen could do, or do better |

The compiler's source is not public yet, so compiler problems are reported
here too.

## What makes a good report

- **The version:** `henc --version`, and your operating system.
- **The smallest code** that shows it, as a ```` ```hen ```` block.
- **What happened,** with the compiler's full output pasted as text, not a
  picture.
- **What you expected,** and the manual page that says so, if there is one.

For a mistake in the manual, the page's address and a few words on what is
wrong are enough.

## Before you report

- Look through the [open issues](https://github.com/Henlang/Manual/issues):
  someone may have reported it already. Add what you know to that issue.
- Check [Current Limitations](limitations.md): some things are not done yet
  on purpose.

## Fixing it yourself

The manual's source is on GitHub, and a pull request with a fix is welcome.
See [Writing the Manual](writing_the_manual.md) for its style, and
[License](legal.md) for the terms a contribution is given under.

:::{seealso}
- [Current Limitations](limitations.md)
- [License](legal.md)
:::
