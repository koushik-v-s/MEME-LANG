"""
MemeLang Parser
Uses PLY Yacc to parse tokens into an Abstract Syntax Tree (AST).
"""

import ply.yacc as yacc
from .lexer import tokens, build_lexer, preprocess_source  # noqa: F401  (tokens must be importable)
from .ast_nodes import (
    Program, NumberLiteral, StringLiteral, BooleanLiteral, NullLiteral,
    Identifier, VarDeclaration, ConstDeclaration, Assignment,
    BinaryOp, UnaryOp, IfStatement, ElifBranch, WhileLoop,
    FunctionDecl, FunctionCall, ReturnStatement, YapCall,
    SkillIssue, GGStatement, ArrayLiteral, IndexAccess,
    # v2.0 nodes
    ForLoop, BreakStatement, ContinueStatement, AssertStatement,
    PassStatement, ImportStatement, TryCatchStatement,
    IncrementStatement, DecrementStatement, MainCharacterBlock,
    BussinCall, DeluluCall, DictLiteral, DictAccess,
    PipeExpression, AugmentedAssign,
)
from .errors import MemeSyntaxError


# ─── Operator Precedence (lowest → highest) ─────────────────
precedence = (
    ('left', 'ORNAH'),
    ('left', 'PLUSRATIO'),
    ('right', 'SUS'),
    ('nonassoc', 'BE', 'NOBE', 'LT', 'GT', 'LTE', 'GTE'),
    ('left', 'ATE'),
    ('left', 'SLAPS'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'MODULO'),
    ('right', 'UMINUS'),
)


# ─── Program ────────────────────────────────────────────────
def p_program(p):
    '''program : statement_list'''
    p[0] = Program(body=p[1])


def p_statement_list(p):
    '''statement_list : statement_list statement
                      | statement'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]


# ─── Statements ─────────────────────────────────────────────
def p_statement(p):
    '''statement : var_declaration
                 | const_declaration
                 | assignment
                 | if_statement
                 | while_statement
                 | for_statement
                 | function_declaration
                 | return_statement
                 | yap_statement
                 | skill_issue_statement
                 | gg_statement
                 | break_statement
                 | continue_statement
                 | pass_statement
                 | assert_statement
                 | import_statement
                 | try_catch_statement
                 | increment_statement
                 | decrement_statement
                 | main_character_statement
                 | augmented_assign_statement
                 | expression_statement'''
    p[0] = p[1]


# ─── Variable Declaration: lowkey x = 10 ────────────────────
def p_var_declaration(p):
    '''var_declaration : LOWKEY IDENTIFIER ASSIGN expression'''
    p[0] = VarDeclaration(name=p[2], value=p[4], line=p.lineno(1))


# ─── Constant Declaration: lockedIn MAX = 100 ───────────────
def p_const_declaration(p):
    '''const_declaration : LOCKEDIN IDENTIFIER ASSIGN expression'''
    p[0] = ConstDeclaration(name=p[2], value=p[4], line=p.lineno(1))


# ─── Assignment: x = 20 ─────────────────────────────────────
def p_assignment(p):
    '''assignment : IDENTIFIER ASSIGN expression'''
    p[0] = Assignment(name=p[1], value=p[3], line=p.lineno(1))


# ─── Augmented Assignment: lowkey lowkey x + 5 ──────────────
def p_augmented_assign_statement(p):
    '''augmented_assign_statement : LOWKEYLOWKEY IDENTIFIER PLUS expression
                                 | LOWKEYLOWKEY IDENTIFIER MINUS expression
                                 | LOWKEYLOWKEY IDENTIFIER TIMES expression
                                 | LOWKEYLOWKEY IDENTIFIER DIVIDE expression
                                 | LOWKEYLOWKEY IDENTIFIER MODULO expression'''
    p[0] = AugmentedAssign(name=p[2], op=p[3], value=p[4], line=p.lineno(1))


# ─── If / Else If / Else ────────────────────────────────────
def p_if_statement(p):
    '''if_statement : VIBECHECK LPAREN expression RPAREN LBRACE statement_list RBRACE elif_list else_block
                    | VIBECHECK LPAREN expression RPAREN LBRACE statement_list RBRACE elif_list
                    | VIBECHECK LPAREN expression RPAREN LBRACE statement_list RBRACE else_block
                    | VIBECHECK LPAREN expression RPAREN LBRACE statement_list RBRACE'''
    condition = p[3]
    body = p[6]
    elif_branches = []
    else_body = []

    if len(p) == 10:
        elif_branches = p[8]
        else_body = p[9]
    elif len(p) == 9:
        if isinstance(p[8], list) and len(p[8]) > 0 and isinstance(p[8][0], ElifBranch):
            elif_branches = p[8]
        else:
            else_body = p[8]
    
    p[0] = IfStatement(
        condition=condition, body=body,
        elif_branches=elif_branches, else_body=else_body,
        line=p.lineno(1)
    )


def p_elif_list(p):
    '''elif_list : elif_list elif_block
                 | elif_block'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]


def p_elif_block(p):
    '''elif_block : NAHBUT LPAREN expression RPAREN LBRACE statement_list RBRACE'''
    p[0] = ElifBranch(condition=p[3], body=p[6], line=p.lineno(1))


def p_else_block(p):
    '''else_block : NAH LBRACE statement_list RBRACE'''
    p[0] = p[3]


# ─── While Loop: letHimCook (condition) { body } ────────────
def p_while_statement(p):
    '''while_statement : LETHIMCOOK LPAREN expression RPAREN LBRACE statement_list RBRACE'''
    p[0] = WhileLoop(condition=p[3], body=p[6], line=p.lineno(1))


# ─── For Loop: ratio i in range(start, end) { body } ────────
def p_for_statement(p):
    '''for_statement : RATIO IDENTIFIER IN RANGE LPAREN expression COMMA expression RPAREN LBRACE statement_list RBRACE'''
    p[0] = ForLoop(var_name=p[2], start=p[6], end=p[8], body=p[11], line=p.lineno(1))


# ─── Break: slay ────────────────────────────────────────────
def p_break_statement(p):
    '''break_statement : SLAY'''
    p[0] = BreakStatement(line=p.lineno(1))


# ─── Continue: periodt ──────────────────────────────────────
def p_continue_statement(p):
    '''continue_statement : PERIODT'''
    p[0] = ContinueStatement(line=p.lineno(1))


# ─── Pass: mid ──────────────────────────────────────────────
def p_pass_statement(p):
    '''pass_statement : MID'''
    p[0] = PassStatement(line=p.lineno(1))


# ─── Assert: noCap (condition) "message" ────────────────────
def p_assert_statement(p):
    '''assert_statement : NOCAP LPAREN expression RPAREN expression'''
    p[0] = AssertStatement(condition=p[3], message=p[5], line=p.lineno(1))


# ─── Import: rizz math ─────────────────────────────────────
def p_import_statement(p):
    '''import_statement : RIZZ IDENTIFIER'''
    p[0] = ImportStatement(module_name=p[2], line=p.lineno(1))


# ─── Try/Catch: caught { } fumbled { } ─────────────────────
def p_try_catch_statement(p):
    '''try_catch_statement : CAUGHT LBRACE statement_list RBRACE FUMBLED LBRACE statement_list RBRACE'''
    p[0] = TryCatchStatement(try_body=p[3], catch_body=p[7], line=p.lineno(1))


# ─── Increment: sheesh x ────────────────────────────────────
def p_increment_statement(p):
    '''increment_statement : SHEESH IDENTIFIER'''
    p[0] = IncrementStatement(name=p[2], line=p.lineno(1))


# ─── Decrement: ratiod x ────────────────────────────────────
def p_decrement_statement(p):
    '''decrement_statement : RATIOD IDENTIFIER'''
    p[0] = DecrementStatement(name=p[2], line=p.lineno(1))


# ─── Main Character Block: main character { body } ──────────
def p_main_character_statement(p):
    '''main_character_statement : MAINCHARACTER LBRACE statement_list RBRACE'''
    p[0] = MainCharacterBlock(body=p[3], line=p.lineno(1))


# ─── Function Declaration: mission greet(name) { body } ─────
def p_function_declaration(p):
    '''function_declaration : MISSION IDENTIFIER LPAREN param_list RPAREN LBRACE statement_list RBRACE
                            | MISSION IDENTIFIER LPAREN RPAREN LBRACE statement_list RBRACE'''
    if len(p) == 9:
        p[0] = FunctionDecl(name=p[2], params=p[4], body=p[7], line=p.lineno(1))
    else:
        p[0] = FunctionDecl(name=p[2], params=[], body=p[6], line=p.lineno(1))


def p_param_list(p):
    '''param_list : param_list COMMA IDENTIFIER
                  | IDENTIFIER'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]


# ─── Return: itIsWhatItIs value ──────────────────────────────
def p_return_statement(p):
    '''return_statement : ITISWHATITIS expression
                        | ITISWHATITIS'''
    if len(p) == 3:
        p[0] = ReturnStatement(value=p[2], line=p.lineno(1))
    else:
        p[0] = ReturnStatement(value=None, line=p.lineno(1))


# ─── Yap (Print): yap("hello") ──────────────────────────────
def p_yap_statement(p):
    '''yap_statement : YAP LPAREN arg_list RPAREN
                     | YAP LPAREN RPAREN'''
    if len(p) == 5:
        p[0] = YapCall(args=p[3], line=p.lineno(1))
    else:
        p[0] = YapCall(args=[], line=p.lineno(1))


# ─── Skill Issue (Throw): skillIssue "message" ──────────────
def p_skill_issue_statement(p):
    '''skill_issue_statement : SKILLISSUE expression'''
    p[0] = SkillIssue(message=p[2], line=p.lineno(1))


# ─── GG (Exit) ──────────────────────────────────────────────
def p_gg_statement(p):
    '''gg_statement : GG'''
    p[0] = GGStatement(line=p.lineno(1))


# ─── Expression Statement (bare function calls etc.) ────────
def p_expression_statement(p):
    '''expression_statement : expression'''
    p[0] = p[1]


# ─── Expressions ────────────────────────────────────────────

# Binary operations
def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression
                  | expression MODULO expression'''
    p[0] = BinaryOp(op=p[2], left=p[1], right=p[3], line=p.lineno(2))


# Comparison operations
def p_expression_comparison(p):
    '''expression : expression BE expression
                  | expression NOBE expression
                  | expression LT expression
                  | expression GT expression
                  | expression LTE expression
                  | expression GTE expression'''
    p[0] = BinaryOp(op=p[2], left=p[1], right=p[3], line=p.lineno(2))


# Logical operations
def p_expression_logic(p):
    '''expression : expression PLUSRATIO expression
                  | expression ORNAH expression'''
    p[0] = BinaryOp(op=p[2], left=p[1], right=p[3], line=p.lineno(2))


# Unary NOT
def p_expression_not(p):
    '''expression : SUS expression'''
    p[0] = UnaryOp(op='sus', operand=p[2], line=p.lineno(1))


# Unary minus
def p_expression_uminus(p):
    '''expression : MINUS expression %prec UMINUS'''
    p[0] = UnaryOp(op='-', operand=p[2], line=p.lineno(1))


# Grouped expression
def p_expression_group(p):
    '''expression : LPAREN expression RPAREN'''
    p[0] = p[2]


# Pipe expression: value ate func
def p_expression_pipe(p):
    '''expression : expression ATE IDENTIFIER'''
    p[0] = PipeExpression(value=p[1], func_name=p[3], line=p.lineno(2))


# Dict access: dict slaps "key"
def p_expression_dict_access(p):
    '''expression : expression SLAPS expression'''
    p[0] = DictAccess(obj=p[1], key=p[3], line=p.lineno(2))


# Bussin (string interpolation): bussin("Hello {name}")
def p_expression_bussin(p):
    '''expression : BUSSIN LPAREN expression RPAREN'''
    p[0] = BussinCall(template=p[3], line=p.lineno(1))


# Delulu (random): delulu(min, max)
def p_expression_delulu(p):
    '''expression : DELULU LPAREN expression COMMA expression RPAREN'''
    p[0] = DeluluCall(min_val=p[3], max_val=p[5], line=p.lineno(1))


# Function call
def p_expression_function_call(p):
    '''expression : IDENTIFIER LPAREN arg_list RPAREN
                  | IDENTIFIER LPAREN RPAREN'''
    if len(p) == 5:
        p[0] = FunctionCall(name=p[1], args=p[3], line=p.lineno(1))
    else:
        p[0] = FunctionCall(name=p[1], args=[], line=p.lineno(1))


# Argument list
def p_arg_list(p):
    '''arg_list : arg_list COMMA expression
                | expression'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]


# Array literal
def p_expression_array(p):
    '''expression : LBRACKET arg_list RBRACKET
                  | LBRACKET RBRACKET'''
    if len(p) == 4:
        p[0] = ArrayLiteral(elements=p[2])
    else:
        p[0] = ArrayLiteral(elements=[])


# Dict literal: based { "key": value, "key2": value2 }
def p_expression_dict(p):
    '''expression : BASED LBRACE dict_pairs RBRACE
                  | BASED LBRACE RBRACE'''
    if len(p) == 5:
        p[0] = DictLiteral(pairs=p[3], line=p.lineno(1))
    else:
        p[0] = DictLiteral(pairs=[], line=p.lineno(1))


def p_dict_pairs(p):
    '''dict_pairs : dict_pairs COMMA dict_pair
                  | dict_pair'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]


def p_dict_pair(p):
    '''dict_pair : expression COLON expression'''
    p[0] = (p[1], p[3])


# Index access
def p_expression_index(p):
    '''expression : expression LBRACKET expression RBRACKET'''
    p[0] = IndexAccess(obj=p[1], index=p[3], line=p.lineno(2))


# ─── Literals ───────────────────────────────────────────────
def p_expression_number(p):
    '''expression : NUMBER'''
    p[0] = NumberLiteral(value=p[1], line=p.lineno(1))


def p_expression_string(p):
    '''expression : STRING'''
    p[0] = StringLiteral(value=p[1], line=p.lineno(1))


def p_expression_true(p):
    '''expression : FR'''
    p[0] = BooleanLiteral(value=True, line=p.lineno(1))


def p_expression_false(p):
    '''expression : CAP'''
    p[0] = BooleanLiteral(value=False, line=p.lineno(1))


def p_expression_null(p):
    '''expression : GHOSTED'''
    p[0] = NullLiteral(line=p.lineno(1))


def p_expression_identifier(p):
    '''expression : IDENTIFIER'''
    p[0] = Identifier(name=p[1], line=p.lineno(1))


# ─── Error Rule ─────────────────────────────────────────────
def p_error(p):
    if p:
        raise MemeSyntaxError(
            error_key="unexpected_token",
            line=p.lineno,
            detail=f"Unexpected token '{p.value}' of type {p.type}"
        )
    else:
        raise MemeSyntaxError(
            error_key="unexpected_eof",
            line=0,
            detail="Unexpected end of input"
        )


# ─── Build the Parser ───────────────────────────────────────
def build_parser():
    """Create and return a new parser instance."""
    return yacc.yacc(debug=False, write_tables=False)


def parse(source_code):
    """Parse source code and return the AST.
    Applies multi-word pre-processing before parsing."""
    source_code = preprocess_source(source_code)
    lexer = build_lexer()
    parser = build_parser()
    return parser.parse(source_code, lexer=lexer)
