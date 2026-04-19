"""
MemeLang AST Node Definitions
Every node in the Abstract Syntax Tree is defined here as a dataclass.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any


# ─── Base Node ───────────────────────────────────────────────
@dataclass
class ASTNode:
    """Base class for all AST nodes."""
    line: int = 0
    column: int = 0


# ─── Program (Root) ─────────────────────────────────────────
@dataclass
class Program(ASTNode):
    """The root node containing all statements."""
    body: List[ASTNode] = field(default_factory=list)


# ─── Literals ────────────────────────────────────────────────
@dataclass
class NumberLiteral(ASTNode):
    value: float = 0

@dataclass
class StringLiteral(ASTNode):
    value: str = ""

@dataclass
class BooleanLiteral(ASTNode):
    """fr = True, cap = False"""
    value: bool = True

@dataclass
class NullLiteral(ASTNode):
    """ghosted = None"""
    pass

@dataclass
class ArrayLiteral(ASTNode):
    elements: List[ASTNode] = field(default_factory=list)

@dataclass
class DictLiteral(ASTNode):
    """based { "key": value, "key2": value2 }"""
    pairs: List[tuple] = field(default_factory=list)  # list of (key_node, value_node)


# ─── Identifiers ────────────────────────────────────────────
@dataclass
class Identifier(ASTNode):
    name: str = ""


# ─── Variable / Constant Declarations ───────────────────────
@dataclass
class VarDeclaration(ASTNode):
    """lowkey x = 10"""
    name: str = ""
    value: Optional[ASTNode] = None

@dataclass
class ConstDeclaration(ASTNode):
    """lockedIn MAX = 100"""
    name: str = ""
    value: Optional[ASTNode] = None


# ─── Assignment ─────────────────────────────────────────────
@dataclass
class Assignment(ASTNode):
    name: str = ""
    value: Optional[ASTNode] = None

@dataclass
class AugmentedAssign(ASTNode):
    """lowkey lowkey x + 5  →  x += 5"""
    name: str = ""
    op: str = ""
    value: Optional[ASTNode] = None


# ─── Expressions ────────────────────────────────────────────
@dataclass
class BinaryOp(ASTNode):
    """Binary operations: +, -, *, /, %, be, noBe, <, >, <=, >=, plusRatio, orNah"""
    op: str = ""
    left: Optional[ASTNode] = None
    right: Optional[ASTNode] = None

@dataclass
class UnaryOp(ASTNode):
    """Unary operations: sus (not), - (negate)"""
    op: str = ""
    operand: Optional[ASTNode] = None

@dataclass
class ComparisonOp(ASTNode):
    """Comparison: be (==), noBe (!=), <, >, <=, >="""
    op: str = ""
    left: Optional[ASTNode] = None
    right: Optional[ASTNode] = None

@dataclass
class PipeExpression(ASTNode):
    """value ate func1 ate func2  →  pipeline operator"""
    value: Optional[ASTNode] = None
    func_name: str = ""

@dataclass
class DictAccess(ASTNode):
    """myDict slaps "key"  →  dict access"""
    obj: Optional[ASTNode] = None
    key: Optional[ASTNode] = None


# ─── Control Flow ───────────────────────────────────────────
@dataclass
class IfStatement(ASTNode):
    """
    vibeCheck (condition) { body }
    nahBut (condition) { body }
    nah { body }
    """
    condition: Optional[ASTNode] = None
    body: List[ASTNode] = field(default_factory=list)
    elif_branches: List['ElifBranch'] = field(default_factory=list)
    else_body: List[ASTNode] = field(default_factory=list)

@dataclass
class ElifBranch(ASTNode):
    """nahBut (condition) { body }"""
    condition: Optional[ASTNode] = None
    body: List[ASTNode] = field(default_factory=list)

@dataclass
class WhileLoop(ASTNode):
    """letHimCook (condition) { body }"""
    condition: Optional[ASTNode] = None
    body: List[ASTNode] = field(default_factory=list)

@dataclass
class ForLoop(ASTNode):
    """ratio i in range(start, end) { body }"""
    var_name: str = ""
    start: Optional[ASTNode] = None
    end: Optional[ASTNode] = None
    body: List[ASTNode] = field(default_factory=list)

@dataclass
class BreakStatement(ASTNode):
    """slay — break from loop"""
    pass

@dataclass
class ContinueStatement(ASTNode):
    """periodt — continue to next iteration"""
    pass

@dataclass
class PassStatement(ASTNode):
    """mid — no-op / pass"""
    pass


# ─── Error Handling ─────────────────────────────────────────
@dataclass
class TryCatchStatement(ASTNode):
    """caught { try_body } fumbled { catch_body }"""
    try_body: List[ASTNode] = field(default_factory=list)
    catch_body: List[ASTNode] = field(default_factory=list)

@dataclass
class AssertStatement(ASTNode):
    """noCap (condition) "message" """
    condition: Optional[ASTNode] = None
    message: Optional[ASTNode] = None


# ─── Functions ──────────────────────────────────────────────
@dataclass
class FunctionDecl(ASTNode):
    """mission greet(name) { body }"""
    name: str = ""
    params: List[str] = field(default_factory=list)
    body: List[ASTNode] = field(default_factory=list)

@dataclass
class FunctionCall(ASTNode):
    """greet("world")"""
    name: str = ""
    args: List[ASTNode] = field(default_factory=list)

@dataclass
class ReturnStatement(ASTNode):
    """itIsWhatItIs value"""
    value: Optional[ASTNode] = None

@dataclass
class MainCharacterBlock(ASTNode):
    """main character { body } — entry point"""
    body: List[ASTNode] = field(default_factory=list)


# ─── Built-in Statements ───────────────────────────────────
@dataclass
class YapCall(ASTNode):
    """yap("Hello!") — print statement"""
    args: List[ASTNode] = field(default_factory=list)

@dataclass
class SkillIssue(ASTNode):
    """skillIssue "error message" — throw error"""
    message: Optional[ASTNode] = None

@dataclass
class GGStatement(ASTNode):
    """gg — exit program"""
    pass

@dataclass
class ImportStatement(ASTNode):
    """rizz math — import module"""
    module_name: str = ""

@dataclass
class IncrementStatement(ASTNode):
    """sheesh x — x += 1"""
    name: str = ""

@dataclass
class DecrementStatement(ASTNode):
    """ratiod x — x -= 1"""
    name: str = ""


# ─── Built-in Function Calls ───────────────────────────────
@dataclass
class BussinCall(ASTNode):
    """bussin("Hello {name}") — string interpolation"""
    template: Optional[ASTNode] = None

@dataclass
class DeluluCall(ASTNode):
    """delulu(min, max) — random number"""
    min_val: Optional[ASTNode] = None
    max_val: Optional[ASTNode] = None


# ─── Index Access ───────────────────────────────────────────
@dataclass
class IndexAccess(ASTNode):
    """array[index]"""
    obj: Optional[ASTNode] = None
    index: Optional[ASTNode] = None
