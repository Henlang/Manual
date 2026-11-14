"""Pygments syntax highlighter for the Hen programming language.

Used by the manual for ```hen code blocks. Registered in conf.py.

When the language grows, this is the only file to touch:
  * new keyword        -> add it to one of the word lists below
  * new primitive type -> PRIMITIVE_TYPE pattern or SPECIAL_TYPES
  * new literal form   -> the "literals" section of the root state
"""

import re

from pygments.lexer import RegexLexer, bygroups, words
from pygments.token import (
    Comment,
    Keyword,
    Name,
    Number,
    Operator,
    Punctuation,
    String,
    Text,
    Whitespace,
)

__all__ = ['HenLexer']

# Control flow and block structure.
KEYWORDS = ('if', 'then', 'else', 'begin', 'end', 'struct', 'union', 'enum')

# Keywords that introduce a name.
DECLARATION_KEYWORDS = ('type', 'var', 'macro')

# Keywords that behave like operators.
WORD_OPERATORS = ('def', 'sizeof', 'typeof', 'is', 'as', 'and', 'or', 'not')

CONSTANTS = ('none', 'true', 'false')

SPECIAL_TYPES = ('void', 'data', 'rsrc', 'errn')

# s032, u008, b001, r064, d128 ... one letter + a three digit bit width.
PRIMITIVE_TYPE = r'\b[subrd]\d{3}\b'

# "# --" opens every comment. Spaces around the dashes are tolerated.
_C = r'#[ \t]*--[ \t]*'


class HenLexer(RegexLexer):
    name = 'Hen'
    aliases = ['hen']
    filenames = ['*.hen']
    mimetypes = ['text/x-hen']
    flags = re.MULTILINE

    tokens = {
        'root': [
            (r'\s+', Whitespace),

            # -- comments ---------------------------------------------------
            # Order matters: documentation before plain, multiline before line.
            (_C + r'!<?[ \t]*\[\[', String.Doc, 'doc-block'),
            (_C + r'\[\[', Comment.Multiline, 'comment-block'),
            (_C + r'!<?.*?$', String.Doc),
            (_C + r'.*?$', Comment.Single),

            # -- compiler instructions --------------------------------------
            (r'#[{}]', Comment.Preproc),
            (r'(#)([ \t]*)([A-Za-z_]\w*)',
             bygroups(Comment.Preproc, Whitespace, Comment.Preproc)),

            # -- attributes: @(.volatile, .rsrcprof="...") ------------------
            (r'@\(', Name.Decorator, 'attribute'),

            # -- literals ---------------------------------------------------
            (r'\\f"', String.Affix, 'format-string'),
            (r'(0c)(")', bygroups(String.Affix, String.Char), 'string'),
            (r'"', String.Double, 'string'),
            (r'0x[0-9A-Fa-f_]+', Number.Hex),
            (r'0b[01_]+', Number.Bin),
            (r'0o[0-7_]+', Number.Oct),
            (r'0u[0-9A-Fa-f]+', String.Char),
            (r'\d[\d_]*\.\d[\d_]*', Number.Float),
            (r'\d[\d_]*', Number.Integer),

            # -- words ------------------------------------------------------
            (PRIMITIVE_TYPE, Keyword.Type),
            (words(SPECIAL_TYPES, prefix=r'\b', suffix=r'\b'), Keyword.Type),
            (words(DECLARATION_KEYWORDS, prefix=r'\b', suffix=r'\b'),
             Keyword.Declaration),
            (words(KEYWORDS, prefix=r'\b', suffix=r'\b'), Keyword),
            (words(WORD_OPERATORS, prefix=r'\b', suffix=r'\b'), Operator.Word),
            (words(CONSTANTS, prefix=r'\b', suffix=r'\b'), Keyword.Constant),
            (r'[A-Za-z_]\w*(?=\s*\()', Name.Function),
            (r'[A-Za-z_]\w*', Name),

            # -- symbols ----------------------------------------------------
            (r'[-+*/%&|^~<>=!]=?|<<=?|>>=?', Operator),
            (r'[{}()\[\];,.:]', Punctuation),
        ],

        'comment-block': [
            (_C + r'(!<?[ \t]*)?\]\]', Comment.Multiline, '#pop'),
            (r'[^#]+', Comment.Multiline),
            (r'#', Comment.Multiline),
        ],

        'doc-block': [
            (_C + r'(!<?[ \t]*)?\]\]', String.Doc, '#pop'),
            (r'[^#]+', String.Doc),
            (r'#', String.Doc),
        ],

        'attribute': [
            (r'\)', Name.Decorator, '#pop'),
            (r'\s+', Whitespace),
            (r'\.[A-Za-z_]\w*', Name.Decorator),
            (r'"', String.Double, 'string'),
            (r'[=,]', Punctuation),
            (r'[^\s).",=]+', Text),
        ],

        'string': [
            (r'"', String.Double, '#pop'),
            (r'\\.', String.Escape),
            (r'[^"\\]+', String.Double),
        ],

        'format-string': [
            (r'"', String.Affix, '#pop'),
            (r'\\.', String.Escape),
            (r'\{[^}"]*\}', String.Interpol),
            (r'[^"\\{]+', String.Double),
            (r'\{', String.Double),
        ],
    }
