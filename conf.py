# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys

# Local extensions (the Hen syntax highlighter) live in _ext/.
sys.path.insert(0, os.path.abspath('_ext'))

# -- Project information -----------------------------------------------------

project = 'Hen Programming Language'
copyright = '2026, Alrick Grandison (Algodal). See the License page'
author = 'Alrick Grandison'
version = '0.1'
release = '0.1.0'

# -- General configuration ---------------------------------------------------

extensions = [
    'myst_parser',          # write pages in Markdown
    'sphinx_design',        # cards, grids, tabs, badges
    'sphinx_copybutton',    # copy button on code blocks
]

source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}

myst_enable_extensions = [
    'colon_fence',    # ::: directive syntax
    'deflist',        # definition lists
    'tasklist',       # - [ ] checkboxes
    'attrs_inline',   # `code`{l=hen} inline highlighting
]

myst_heading_anchors = 3  # auto-generate anchors for h1-h3 so [text](#heading) links work

templates_path = ['_templates']

# concept_designs.md is the scratch pad for reviews and new designs: it is not
# part of the book. Write ideas there, then fold them into the real pages.
exclude_patterns = [
    '_build', 'Thumbs.db', '.DS_Store',
    'concept_designs.md', 'README.md', 'LICENSE.md', '.github',
]

# -- Options for HTML output -------------------------------------------------

html_theme = 'furo'
html_title = 'The Hen Manual'
html_static_path = ['_static']
html_css_files = ['custom.css']

pygments_style = 'friendly'
pygments_dark_style = 'monokai'

html_theme_options = {
    'light_css_variables': {
        'color-brand-primary': '#b4521a',
        'color-brand-content': '#b4521a',
    },
    'dark_css_variables': {
        'color-brand-primary': '#f0a35e',
        'color-brand-content': '#f0a35e',
    },
}


# -- Hen syntax highlighting -------------------------------------------------

def setup(app):
    from hen_lexer import HenLexer

    app.add_lexer('hen', HenLexer)
