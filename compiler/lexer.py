"""
MemeLang Lexer (Tokenizer)
Uses PLY (Python Lex-Yacc) to scan MemeLang source code into tokens.
Multi-word tokens are handled via pre-processing before lexing.
"""

import ply.lex as lex
from .errors import MemeSyntaxError


# ─── Multi-word token pre-processing ────────────────────────
# These multi-word keywords are replaced with single internal tokens
# before lexing so PLY can handle them.
MULTI_WORD_REPLACEMENTS = {
    'main character': 'mainCharacter__',
    'lowkey lowkey': 'lowkeyLowkey__',
    'left on read': 'leftOnRead__',
    'no shot': 'noShot__',
    'no more W': 'noMoreW__',
}


def preprocess_source(source):
    """Replace multi-word tokens with single internal tokens."""
    for multi, single in MULTI_WORD_REPLACEMENTS.items():
        source = source.replace(multi, single)
    return source


# ─── Reserved Words ─────────────────────────────────────────
reserved = {
    # ── Original keywords ──
    'lowkey':       'LOWKEY',        # let
    'lockedIn':     'LOCKEDIN',      # const
    'yap':          'YAP',           # print
    'vibeCheck':    'VIBECHECK',     # if
    'nahBut':       'NAHBUT',        # else if
    'nah':          'NAH',           # else
    'letHimCook':   'LETHIMCOOK',    # while
    'mission':      'MISSION',       # func
    'itIsWhatItIs': 'ITISWHATITIS',  # return
    'skillIssue':   'SKILLISSUE',    # throw
    'gg':           'GG',            # exit
    'fr':           'FR',            # true
    'cap':          'CAP',           # false
    'ghosted':      'GHOSTED',       # null
    'plusRatio':     'PLUSRATIO',     # and
    'orNah':        'ORNAH',         # or
    'sus':          'SUS',           # not
    'be':           'BE',            # ==
    'noBe':         'NOBE',          # !=

    # ── New v2.0 keywords ──
    'ratio':        'RATIO',         # for
    'in':           'IN',            # in (for ratio loop)
    'range':        'RANGE',         # range() for ratio loop
    'slay':         'SLAY',          # break
    'periodt':      'PERIODT',       # continue
    'noCap':        'NOCAP',         # assert
    'mid':          'MID',           # pass
    'rizz':         'RIZZ',          # import
    'caught':       'CAUGHT',        # try
    'fumbled':      'FUMBLED',       # catch/except
    'sheesh':       'SHEESH',        # increment
    'ratiod':       'RATIOD',        # decrement
    'bussin':       'BUSSIN',        # string interpolation
    'delulu':       'DELULU',        # random
    'based':        'BASED',         # dict literal
    'slaps':        'SLAPS',         # dict access
    'ate':          'ATE',           # pipe operator

    # ── Multi-word internal tokens ──
    'mainCharacter__': 'MAINCHARACTER',   # main character
    'lowkeyLowkey__':  'LOWKEYLOWKEY',    # lowkey lowkey (augmented assign)

    # ── Aliases (map to same token as existing keywords) ──
    'spill':        'YAP',           # alias for yap
    'sigma':        'MISSION',       # alias for mission
    'quest':        'MISSION',       # alias for mission
    'vibe':         'VIBECHECK',     # alias for vibeCheck
    'cookBro':      'LETHIMCOOK',    # alias for letHimCook
    'deadass':      'FR',            # alias for fr (true)
    'W':            'FR',            # alias for fr (true)
    'lying':        'CAP',           # alias for cap (false)
    'L':            'CAP',           # alias for cap (false)
    'snatched':     'LOCKEDIN',      # alias for lockedIn
    'aura':         'LOCKEDIN',      # alias for lockedIn
    'npc':          'GHOSTED',       # alias for ghosted
    'cropOut':      'SKILLISSUE',    # alias for skillIssue

    # ── Multi-word aliases (internal tokens) ──
    'leftOnRead__': 'GHOSTED',       # left on read → ghosted
    'noShot__':     'CAP',           # no shot → cap (false)
    'noMoreW__':    'SKILLISSUE',    # no more W → skillIssue
}


# ─── Token List ─────────────────────────────────────────────
tokens = [
    # Literals
    'NUMBER',
    'STRING',
    'IDENTIFIER',
    
    # Operators
    'PLUS',
    'MINUS',
    'TIMES',
    'DIVIDE',
    'MODULO',
    'ASSIGN',
    
    # Comparison
    'LT',
    'GT',
    'LTE',
    'GTE',
    
    # Delimiters
    'LPAREN',
    'RPAREN',
    'LBRACE',
    'RBRACE',
    'LBRACKET',
    'RBRACKET',
    'COMMA',
    'COLON',
] + list(set(reserved.values()))  # Use set() to avoid duplicate token names


# ─── Simple Token Rules ─────────────────────────────────────
t_PLUS      = r'\+'
t_MINUS     = r'-'
t_TIMES     = r'\*'
t_DIVIDE    = r'/'
t_MODULO    = r'%'
t_ASSIGN    = r'='
t_LT        = r'<'
t_GT        = r'>'
t_LTE       = r'<='
t_GTE       = r'>='
t_LPAREN    = r'\('
t_RPAREN    = r'\)'
t_LBRACE    = r'\{'
t_RBRACE    = r'\}'
t_LBRACKET  = r'\['
t_RBRACKET  = r'\]'
t_COMMA     = r','
t_COLON     = r':'


# ─── Complex Token Rules ────────────────────────────────────

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    if '.' in t.value:
        t.value = float(t.value)
    else:
        t.value = int(t.value)
    return t


def t_STRING(t):
    r'(\"([^\\\"]|\\.)*\"|\'([^\\\']|\\.)*\')'
    # Remove surrounding quotes and handle escape sequences
    t.value = t.value[1:-1]
    t.value = t.value.replace('\\n', '\n')
    t.value = t.value.replace('\\t', '\t')
    t.value = t.value.replace('\\"', '"')
    t.value = t.value.replace("\\'", "'")
    t.value = t.value.replace('\\\\', '\\')
    return t


def t_IDENTIFIER(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'IDENTIFIER')
    return t


# ─── Comments (💀 and // and `understood`) ──────────────────
def t_COMMENT(t):
    r'💀[^\n]*'
    pass  # Discard comments

# Also support // as alternative comment syntax
def t_LINE_COMMENT(t):
    r'//[^\n]*'
    pass  # Discard comments


# ─── Whitespace & Newlines ──────────────────────────────────
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

t_ignore = ' \t\r'


# ─── Error Handling ─────────────────────────────────────────
def t_error(t):
    raise MemeSyntaxError(
        error_key="unexpected_token",
        line=t.lineno,
        detail=f"Unexpected character: '{t.value[0]}'"
    )


# ─── Build the Lexer ────────────────────────────────────────
def build_lexer():
    """Create and return a new lexer instance."""
    return lex.lex()


def tokenize(source_code):
    """Tokenize source code and return list of tokens.
    Applies multi-word pre-processing before lexing."""
    source_code = preprocess_source(source_code)
    lexer = build_lexer()
    lexer.input(source_code)
    tokens_list = []
    while True:
        tok = lexer.token()
        if not tok:
            break
        tokens_list.append(tok)
    return tokens_list
