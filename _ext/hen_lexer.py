"""Pygments syntax highlighter for the Hen programming language.

Used by the manual for ```hen code blocks. Registered in conf.py.

When the language grows, this is the only file to touch:
  * new keyword        -> add it to one of the word lists below
  * new primitive type -> PRIMITIVE_TYPE pattern or SPECIAL_TYPES
  * new literal form   -> the "literals" section of the root state
"""

import re

from pygments.lexer import RegexLexer, bygroups, include, words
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
KEYWORDS = ('if', 'then', 'else', 'struct', 'union', 'enum', 'proc', 'return',
            'coroutine', 'yield', 'defer', 'try', 'which', 'when', 'set',
            'for', 'loop', 'break', 'continue', 'label', 'goto', 'assert')

# Keywords that introduce a name.
DECLARATION_KEYWORDS = ('type', 'var')

# Keywords that behave like operators.
WORD_OPERATORS = ('is', 'sizeof', 'typeof', 'declareof', 'defineof', 'attrof', 'consistof', 'alignof', 'offsetof', 'countof', 'ptrof', 'strof', 'rsrc_share_rw_releasable', 'rsrc_share_rw_thread', 'rsrc_share_ro_thread', 'rsrc_share_rw', 'rsrc_share_ro', 'rsrc_acquire', 'rsrc_release', 'rsrc_leak', 'rsrc_active', 'mtx_lock', 'mtx_unlock',
                  'cast', 'as', 'and', 'or', 'xor', 'not',
                  'ptr_offset', 'ptr_notnull', 'ptr_isnull')

CONSTANTS = ('true', 'false')

SPECIAL_TYPES = ('void', 'Varg', 'cdstr', 'uptr')

# Built-in modules: always there, no import needed. Coloured as built-ins,
# and the procedure after the dot as a procedure, so that asm.and does not
# look like the logical keyword and.
BUILTIN_MODULES = ('asm',)

# Compiler type defaults: weakly defined per platform, not built in.
# Highlighted the same as the built-in types.
TYPE_DEFAULTS = ('sint', 'uint', 'real', 'bool', 'data')

# High-level types: built-in equivalents of the low-level types.
HIGH_LEVEL_TYPES = ('ArrayView', 'Anything', 'Error', 'Abort', 'Raw')

# Feature words of a compiler instruction: # import module, # line set ...
INSTRUCTION_SUBWORDS = ('module', 'file', 'data', 'binary', 'label',
                        'set', 'procedure', 'object', 'off', 'begin', 'end')

# s032, u008, b001, r064, d128 ... one letter + a three digit bit width.
PRIMITIVE_TYPE = r'\b[subrd]\d{3}\b'

# "# --" opens every comment. Spaces around the dashes are tolerated.
_C = r'#[ \t]*--[ \t]*'

# Compiler instructions are commands, not comments. Keyword.Namespace gives
# them their own colour (see _static/custom.css).
Command = Keyword.Namespace

# \c[65], \c[0uff,0ufe] : a character from an escape sequence, in a string.
_NUMERIC_ESCAPE = r'\\c\[[^\]"\n]*\]'


class HenLexer(RegexLexer):
    name = 'Hen'
    aliases = ['hen']
    filenames = ['*.hen', '*.henx']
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
            # The space after "#" is optional: "#import" == "#   import".
            # "# import module", "# line set": the feature words
            # that follow the command are part of the command.
            (r'(#)([ \t]*)([A-Za-z_]\w*)((?:[ \t]+(?:'
             + '|'.join(INSTRUCTION_SUBWORDS) + r')\b)+)',
             bygroups(Command, Whitespace, Command, Command)),
            (r'(#)([ \t]*)([A-Za-z_]\w*)',
             bygroups(Command, Whitespace, Command)),
            # "# .handler", "# .event", "# .match": parts of an allocator or enum.
            (r'(#)([ \t]*)(\.[A-Za-z_]\w*)',
             bygroups(Command, Whitespace, Command)),

            # -- attributes: @(.volatile, .free="sfree") ------------------
            (r'@\(', Name.Decorator, 'attribute'),
            (r'!\(', Name.Decorator, 'attribute'),     # context: !(.from=x)

            # -- literals ---------------------------------------------------
            # Block forms first: \r""" and \f""" before \r" and \f".
            (r'(\\r)(""")', bygroups(String.Affix, String.Double),
             'raw-block-string'),
            (r'(\\f)(""")', bygroups(String.Affix, String.Double),
             'format-block-string'),
            (r'"""', String.Double, 'block-string'),
            (r'(\\r)("[^"\n]*")', bygroups(String.Affix, String.Double)),
            (r'\\f"', String.Affix, 'format-string'),
            (r'(0c)(")', bygroups(String.Affix, String.Char), 'string'),
            (r'"', String.Double, 'string'),
            (r'(?s)(\\f)(```.*?```)', bygroups(String.Affix, String.Backtick)),  # format block code string
            (r'(\\f)(`[^`\n]*`)', bygroups(String.Affix, String.Backtick)),    # format code string
            (r'(?s)```.*?```', String.Backtick),  # block code string
            (r'`[^`\n]*`', String.Backtick),     # code string: `+`
            (r'0x[0-9A-Fa-f_]+', Number.Hex),
            (r'0b[01_]+', Number.Bin),
            (r'0o[0-7_]+', Number.Oct),
            (r'0u[0-9A-Fa-f_]+', Number.Hex),
            # Reals: 5.0  5.  5e10  5.e+10  5.0e-10  9E5
            # "1..20" is a range, so a dot followed by a dot is not a real.
            (r'\d[\d_]*\.(?!\.)(?:\d[\d_]*)?(?:[eE][+-]?\d+)?', Number.Float),
            (r'\d[\d_]*[eE][+-]?\d+', Number.Float),
            (r'\d[\d_]*', Number.Integer),

            # -- words ------------------------------------------------------
            (r'\b(' + '|'.join(BUILTIN_MODULES) + r')(\.)([A-Za-z_]\w*)',
             bygroups(Name.Builtin, Punctuation, Name.Function)),
            (PRIMITIVE_TYPE, Keyword.Type),
            (words(SPECIAL_TYPES, prefix=r'\b', suffix=r'\b'), Keyword.Type),
            (words(TYPE_DEFAULTS, prefix=r'\b', suffix=r'\b'), Keyword.Type),
            (words(HIGH_LEVEL_TYPES, prefix=r'\b', suffix=r'\b'), Keyword.Type),
            (words(DECLARATION_KEYWORDS, prefix=r'\b', suffix=r'\b'),
             Keyword.Declaration),
            (words(KEYWORDS, prefix=r'\b', suffix=r'\b'), Keyword),
            (words(WORD_OPERATORS, prefix=r'\b', suffix=r'\b'), Operator.Word),
            (words(CONSTANTS, prefix=r'\b', suffix=r'\b'), Keyword.Constant),
            (r'[A-Za-z_]\w*(?=\s*\()', Name.Function),
            (r'[A-Za-z_]\w*', Name),

            # -- symbols ----------------------------------------------------
            (r'\$\$', Name.Variable.Magic),          # $$: the value given to a parameter
            (r'\$-?\d+', Name.Variable.Magic),   # $-1 error, $0 return, $1 parameter
            (r'\$(?=\{)', Punctuation),       # var ${ }: targeted destructuring
            (r'\$', Name.Variable.Magic),           # $ in a pipe step: where the value goes
            (r'\.\.\.', Operator),              # rest of an array: ...
            (r'\.\.[=<>]?', Operator),          # ranges: ..  ..=  ..<  ..>
            (r'!=|[-+*/%&|^~<>=]=?', Operator),   # a lone ! is not an operator
            (r"[{}()\[\];,.:?']", Punctuation),     # ' divides the parts of a loop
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

        # Attribute values are ordinary code: numbers, strings, even a
        # procedure for .iter. Parentheses nest.
        'attribute': [
            (r'\)', Name.Decorator, '#pop'),
            (r'\(', Punctuation, 'attribute-value'),
            (r'\.[A-Za-z_]\w*', Name.Decorator),
            include('root'),
        ],

        'attribute-value': [
            (r'\)', Punctuation, '#pop'),
            (r'\(', Punctuation, '#push'),
            include('root'),
        ],

        'string': [
            (r'"', String.Double, '#pop'),
            (_NUMERIC_ESCAPE, String.Escape),
            (r'\\.', String.Escape),
            (r'[^"\\]+', String.Double),
        ],

        # """ ... """ keeps its line breaks; a trailing backslash removes one.
        'block-string': [
            (r'"""', String.Double, '#pop'),
            (_NUMERIC_ESCAPE, String.Escape),
            (r'\\\n', String.Escape),
            (r'\\.', String.Escape),
            (r'[^"\\]+', String.Double),
            (r'"', String.Double),
        ],

        # \r""" ... """ : nothing is special except the closing quotes.
        'raw-block-string': [
            (r'"""', String.Double, '#pop'),
            (r'[^"]+', String.Double),
            (r'"', String.Double),
        ],

        # \f""" ... """ : a block string with { } replacement.
        'format-block-string': [
            (r'"""', String.Double, '#pop'),
            (_NUMERIC_ESCAPE, String.Escape),
            (r'\\\n', String.Escape),
            (r'\\.', String.Escape),
            (r'\{[^}"]*\}', String.Interpol),
            (r'[^"\\{]+', String.Double),
            (r'[{"]', String.Double),
        ],

        'format-string': [
            (r'"', String.Affix, '#pop'),
            (_NUMERIC_ESCAPE, String.Escape),
            (r'\\.', String.Escape),
            (r'\{[^}"]*\}', String.Interpol),
            (r'[^"\\{]+', String.Double),
            (r'\{', String.Double),
        ],
    }
