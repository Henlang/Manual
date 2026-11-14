# Writing This Manual

How the manual is put together, and a cheat sheet for adding to it.

## Building

```console
pip install -r requirements.txt
make html
```

Open `_build/html/index.html` in a browser.

## Adding a page

1. Create `my_page.md` with a single `# Title` at the top.
2. Add `my_page` to one of the `toctree` lists in `index.md`.

:::{tip}
Not ready to write a proper page? Put rough ideas in `draft.md` or
`lazyboy.md`. Those two files are scratch pads and are left out of the book.
:::

## Code blocks

Label Hen code with `hen` to get syntax highlighting:

````markdown
```hen
s032 x = 0xFF;    # -- highlighted
```
````

The highlighter lives in `_ext/hen_lexer.py`. When the language gains a
keyword or a literal form, add it to the lists at the top of that file.

## Boxes

````markdown
:::{note}
Extra detail.
:::

:::{tip}
A recommended way of doing something.
:::

:::{important}
A rule the reader must not miss.
:::

:::{warning}
Something that can cause bugs.
:::

:::{seealso}
- [Another page](variable.md)
:::

:::{admonition} Design note
:class: design

Something still being decided.
:::

:::{admonition} To be written
:class: todo

Content that is missing.
:::
````

## Links

````markdown
[Variables](variable.md)                      a page
[constants](variable.md#constants)            a heading on a page
````

Heading links use the heading text in lower case, with spaces turned into
dashes.

## Style

- One topic per page, one idea per section.
- Show a short example before a long explanation.
- Write type names and keywords as `code`.
- End each page with a `seealso` box pointing to related pages.
- Record unsettled syntax in [Design Notes](design_notes.md) and mark it with
  a **Design note** box where it appears.
