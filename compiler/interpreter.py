"""
MemeLang Interpreter
A tree-walking interpreter that executes the AST produced by the parser.
"""

import random
import math
import re

from .ast_nodes import (
    Program, NumberLiteral, StringLiteral, BooleanLiteral, NullLiteral,
    Identifier, VarDeclaration, ConstDeclaration, Assignment,
    BinaryOp, UnaryOp, IfStatement, WhileLoop,
    FunctionDecl, FunctionCall, ReturnStatement, YapCall,
    SkillIssue, GGStatement, ArrayLiteral, IndexAccess,
    # v2.0 nodes
    ForLoop, BreakStatement, ContinueStatement, AssertStatement,
    PassStatement, ImportStatement, TryCatchStatement,
    IncrementStatement, DecrementStatement, MainCharacterBlock,
    BussinCall, DeluluCall, DictLiteral, DictAccess,
    PipeExpression, AugmentedAssign,
)
from .errors import (
    MemeRuntimeError, MemeNameError, MemeTypeError, MemeConstError,
    MemeGGExit, MemeReturnSignal, MemeLangError,
    MemeAssertionError, MemeBreakSignal, MemeContinueSignal,
)

# Maximum iterations for a loop (prevents infinite loops)
MAX_LOOP_ITERATIONS = 10000


class Environment:
    """Scoped variable environment with parent chain."""

    def __init__(self, parent=None):
        self.variables = {}
        self.constants = set()  # Track which names are constants
        self.functions = {}
        self.parent = parent

    def get(self, name, line=None):
        """Look up a variable by name, checking parent scopes."""
        if name in self.variables:
            return self.variables[name]
        if name in self.functions:
            return self.functions[name]
        if self.parent:
            return self.parent.get(name, line)
        raise MemeNameError(name, line=line)

    def set_var(self, name, value, line=None):
        """Set a variable value; error if it's a constant."""
        # Check if it's a constant in any scope
        env = self
        while env:
            if name in env.constants:
                raise MemeConstError(name, line=line)
            env = env.parent
        self.variables[name] = value

    def set_const(self, name, value, line=None):
        """Set a constant value."""
        if name in self.constants:
            raise MemeConstError(name, line=line)
        self.variables[name] = value
        self.constants.add(name)

    def set_func(self, name, func_node):
        """Register a function."""
        self.functions[name] = func_node

    def has(self, name):
        """Check if variable exists in any scope."""
        if name in self.variables or name in self.functions:
            return True
        if self.parent:
            return self.parent.has(name)
        return False

    def update(self, name, value, line=None):
        """Update an existing variable in the scope where it was defined."""
        if name in self.variables:
            if name in self.constants:
                raise MemeConstError(name, line=line)
            self.variables[name] = value
            return
        if self.parent:
            self.parent.update(name, value, line)
            return
        # If not found anywhere, set in current scope
        self.variables[name] = value


class Interpreter:
    """Tree-walking interpreter for MemeLang AST."""

    def __init__(self):
        self.global_env = Environment()
        self.output = []  # Captured yap() output
        self.events = []  # Events for the frontend (sounds, animations)
        self._register_builtins()

    def _register_builtins(self):
        """Register built-in functions as callable lambdas in the global env."""
        builtins = {
            'len': lambda args: len(args[0]) if args else 0,
            'str': lambda args: str(args[0]) if args else "",
            'num': lambda args: float(args[0]) if args else 0,
            'type': lambda args: type(args[0]).__name__ if args else "NoneType",
            'push': lambda args: self._builtin_push(args),
            'pop': lambda args: self._builtin_pop(args),
            'join': lambda args: self._builtin_join(args),
            'split': lambda args: self._builtin_split(args),
            'upper': lambda args: str(args[0]).upper() if args else "",
            'lower': lambda args: str(args[0]).lower() if args else "",
            'contains': lambda args: self._builtin_contains(args),
            'keys': lambda args: list(args[0].keys()) if args and isinstance(args[0], dict) else [],
            'values': lambda args: list(args[0].values()) if args and isinstance(args[0], dict) else [],
            'reverse': lambda args: list(reversed(args[0])) if args and isinstance(args[0], list) else str(args[0])[::-1] if args else "",
            'sort': lambda args: sorted(args[0]) if args and isinstance(args[0], list) else args[0] if args else [],
            'int': lambda args: int(args[0]) if args else 0,
        }
        for name, func in builtins.items():
            self.global_env.variables[name] = ('__builtin__', func)

    def _builtin_push(self, args):
        if len(args) >= 2 and isinstance(args[0], list):
            args[0].append(args[1])
            return args[0]
        return args[0] if args else []

    def _builtin_pop(self, args):
        if args and isinstance(args[0], list) and len(args[0]) > 0:
            return args[0].pop()
        return None

    def _builtin_join(self, args):
        if len(args) >= 2 and isinstance(args[0], list):
            return str(args[1]).join(str(x) for x in args[0])
        elif args and isinstance(args[0], list):
            return ", ".join(str(x) for x in args[0])
        return ""

    def _builtin_split(self, args):
        if len(args) >= 2:
            return str(args[0]).split(str(args[1]))
        elif args:
            return str(args[0]).split()
        return []

    def _builtin_contains(self, args):
        if len(args) >= 2:
            return args[1] in args[0]
        return False

    def interpret(self, ast):
        """Execute a Program AST node."""
        try:
            self._exec_block(ast.body, self.global_env)
        except MemeGGExit:
            self.events.append({"type": "gg", "message": "gg — Program exited successfully 🎮"})
        except MemeReturnSignal:
            pass  # Top-level return is ok
        except MemeBreakSignal:
            raise MemeRuntimeError("break_outside_loop", detail="slay used outside of a loop")
        except MemeContinueSignal:
            raise MemeRuntimeError("continue_outside_loop", detail="periodt used outside of a loop")
        except MemeLangError:
            raise  # Re-raise MemeLang errors as-is
        except Exception as e:
            raise MemeRuntimeError(
                "invalid_operation",
                detail=str(e)
            )

        return {
            "output": "\n".join(self.output),
            "events": self.events,
        }

    def _exec_block(self, statements, env):
        """Execute a list of statements."""
        result = None
        for stmt in statements:
            result = self._exec(stmt, env)
        return result

    def _exec(self, node, env):
        """Dispatch execution based on node type."""
        method_name = f"_exec_{type(node).__name__}"
        method = getattr(self, method_name, None)
        if method is None:
            raise MemeRuntimeError(
                "invalid_operation",
                detail=f"Unknown AST node: {type(node).__name__}"
            )
        return method(node, env)

    # ─── Literals ────────────────────────────────────────────
    def _exec_NumberLiteral(self, node, env):
        return node.value

    def _exec_StringLiteral(self, node, env):
        return node.value

    def _exec_BooleanLiteral(self, node, env):
        return node.value

    def _exec_NullLiteral(self, node, env):
        return None

    def _exec_ArrayLiteral(self, node, env):
        return [self._exec(el, env) for el in node.elements]

    def _exec_DictLiteral(self, node, env):
        """Execute based { "key": value } dict literal."""
        result = {}
        for key_node, val_node in node.pairs:
            key = self._exec(key_node, env)
            val = self._exec(val_node, env)
            result[key] = val
        self.events.append({"type": "based", "message": f"📦 based dict created ({len(result)} keys)"})
        return result

    # ─── Identifiers ────────────────────────────────────────
    def _exec_Identifier(self, node, env):
        return env.get(node.name, line=node.line)

    # ─── Declarations ───────────────────────────────────────
    def _exec_VarDeclaration(self, node, env):
        value = self._exec(node.value, env) if node.value else None
        # If variable already exists in any accessible scope, update it there
        # This prevents the bug where `lowkey x = x + 1` in a loop creates
        # a new shadowed variable instead of updating the existing one
        if env.has(node.name):
            env.update(node.name, value, line=node.line)
        else:
            env.set_var(node.name, value, line=node.line)
        return value

    def _exec_ConstDeclaration(self, node, env):
        value = self._exec(node.value, env) if node.value else None
        env.set_const(node.name, value, line=node.line)
        return value

    # ─── Assignment ──────────────────────────────────────────
    def _exec_Assignment(self, node, env):
        value = self._exec(node.value, env)
        env.update(node.name, value, line=node.line)
        return value

    # ─── Augmented Assignment ────────────────────────────────
    def _exec_AugmentedAssign(self, node, env):
        """lowkey lowkey x + 5  →  x = x + 5"""
        current = env.get(node.name, line=node.line)
        rhs = self._exec(node.value, env)
        op = node.op
        if op == '+':
            if isinstance(current, str) or isinstance(rhs, str):
                result = str(current) + str(rhs)
            else:
                result = current + rhs
        elif op == '-':
            result = current - rhs
        elif op == '*':
            result = current * rhs
        elif op == '/':
            if rhs == 0:
                raise MemeRuntimeError("division_by_zero", line=node.line)
            result = current / rhs
        elif op == '%':
            if rhs == 0:
                raise MemeRuntimeError("division_by_zero", line=node.line)
            result = current % rhs
        else:
            raise MemeRuntimeError("invalid_operation", line=node.line, detail=f"Unknown augmented op: {op}")
        env.update(node.name, result, line=node.line)
        return result

    # ─── Binary Operations ──────────────────────────────────
    def _exec_BinaryOp(self, node, env):
        left = self._exec(node.left, env)
        right = self._exec(node.right, env)
        op = node.op

        try:
            if op == '+':
                # Allow string concatenation
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            elif op == '-':
                return left - right
            elif op == '*':
                return left * right
            elif op == '/':
                if right == 0:
                    raise MemeRuntimeError("division_by_zero", line=node.line)
                return left / right
            elif op == '%':
                if right == 0:
                    raise MemeRuntimeError("division_by_zero", line=node.line)
                return left % right
            elif op == 'be':
                return left == right
            elif op == 'noBe':
                return left != right
            elif op == '<':
                return left < right
            elif op == '>':
                return left > right
            elif op == '<=':
                return left <= right
            elif op == '>=':
                return left >= right
            elif op == 'plusRatio':
                return bool(left) and bool(right)
            elif op == 'orNah':
                return bool(left) or bool(right)
            else:
                raise MemeRuntimeError(
                    "invalid_operation",
                    line=node.line,
                    detail=f"Unknown operator: {op}"
                )
        except MemeLangError:
            raise
        except TypeError:
            raise MemeTypeError(
                type(left).__name__, type(right).__name__,
                line=node.line
            )

    # ─── Unary Operations ───────────────────────────────────
    def _exec_UnaryOp(self, node, env):
        operand = self._exec(node.operand, env)
        if node.op == '-':
            return -operand
        elif node.op == 'sus':
            return not operand
        raise MemeRuntimeError(
            "invalid_operation",
            line=node.line,
            detail=f"Unknown unary operator: {node.op}"
        )

    # ─── Pipe Expression ────────────────────────────────────
    def _exec_PipeExpression(self, node, env):
        """value ate func  →  func(value)"""
        value = self._exec(node.value, env)
        func_name = node.func_name
        func = env.get(func_name, line=node.line)

        if isinstance(func, FunctionDecl):
            # Call user-defined function with value as single arg
            if len(func.params) != 1:
                raise MemeRuntimeError(
                    "invalid_operation", line=node.line,
                    detail=f"Piped function '{func_name}' must take exactly 1 parameter"
                )
            func_env = Environment(parent=env)
            func_env.set_var(func.params[0], value)
            try:
                self._exec_block(func.body, func_env)
            except MemeReturnSignal as ret:
                return ret.value
            return None
        elif isinstance(func, tuple) and func[0] == '__builtin__':
            return func[1]([value])
        elif callable(func):
            return func(value)
        else:
            raise MemeRuntimeError("not_callable", line=node.line, detail=f"'{func_name}' is not callable")

    # ─── Dict Access ────────────────────────────────────────
    def _exec_DictAccess(self, node, env):
        """dict slaps "key"  →  dict["key"]"""
        obj = self._exec(node.obj, env)
        key = self._exec(node.key, env)
        if not isinstance(obj, dict):
            raise MemeTypeError("dict", type(obj).__name__, line=node.line)
        if key not in obj:
            raise MemeRuntimeError("dict_key_error", line=node.line, detail=f"Key '{key}' not found")
        return obj[key]

    # ─── If Statement ───────────────────────────────────────
    def _exec_IfStatement(self, node, env):
        condition = self._exec(node.condition, env)
        if condition:
            return self._exec_block(node.body, Environment(parent=env))

        for elif_branch in node.elif_branches:
            elif_cond = self._exec(elif_branch.condition, env)
            if elif_cond:
                return self._exec_block(elif_branch.body, Environment(parent=env))

        if node.else_body:
            return self._exec_block(node.else_body, Environment(parent=env))
        return None

    # ─── While Loop ──────────────────────────────────────────
    def _exec_WhileLoop(self, node, env):
        iterations = 0
        self.events.append({"type": "loop_start", "message": "letHimCook 🍳 Loop started..."})

        # Use a persistent loop environment so variable updates persist
        # across iterations (fixes the overcooked bug)
        loop_env = Environment(parent=env)

        while self._exec(node.condition, loop_env):
            iterations += 1
            if iterations > MAX_LOOP_ITERATIONS:
                self.events.append({"type": "infinite_loop", "message": "🔥 Kitchen on fire!"})
                raise MemeRuntimeError("infinite_loop", line=node.line)
            try:
                self._exec_block(node.body, loop_env)
            except MemeBreakSignal:
                self.events.append({"type": "slay", "message": "💅 slay — broke out of loop"})
                break
            except MemeContinueSignal:
                continue

        self.events.append({"type": "loop_end", "message": f"🍳 Done cooking! ({iterations} iterations)"})
        return None

    # ─── For Loop (ratio) ────────────────────────────────────
    def _exec_ForLoop(self, node, env):
        start = int(self._exec(node.start, env))
        end = int(self._exec(node.end, env))
        self.events.append({"type": "ratio", "message": f"🔢 ratio {node.var_name} in range({start}, {end})"})

        loop_env = Environment(parent=env)

        for i in range(start, end):
            loop_env.set_var(node.var_name, i)
            try:
                self._exec_block(node.body, loop_env)
            except MemeBreakSignal:
                self.events.append({"type": "slay", "message": "💅 slay — broke out of ratio loop"})
                break
            except MemeContinueSignal:
                continue

        self.events.append({"type": "loop_end", "message": f"🔢 ratio loop done ({end - start} iterations)"})
        return None

    # ─── Break Statement ─────────────────────────────────────
    def _exec_BreakStatement(self, node, env):
        raise MemeBreakSignal()

    # ─── Continue Statement ──────────────────────────────────
    def _exec_ContinueStatement(self, node, env):
        raise MemeContinueSignal()

    # ─── Pass Statement ─────────────────────────────────────
    def _exec_PassStatement(self, node, env):
        return None

    # ─── Assert Statement ────────────────────────────────────
    def _exec_AssertStatement(self, node, env):
        condition = self._exec(node.condition, env)
        msg = self._exec(node.message, env) if node.message else "Assertion failed"
        if not condition:
            self.events.append({"type": "noCap_fail", "message": f"🧢 noCap FAILED: {msg}"})
            raise MemeAssertionError(str(msg), line=node.line)
        self.events.append({"type": "noCap_pass", "message": f"✅ noCap passed: {msg}"})
        return True

    # ─── Import Statement ────────────────────────────────────
    def _exec_ImportStatement(self, node, env):
        module = node.module_name
        if module == 'math':
            math_funcs = {
                'sqrt': lambda args: math.sqrt(args[0]) if args else 0,
                'abs': lambda args: abs(args[0]) if args else 0,
                'floor': lambda args: math.floor(args[0]) if args else 0,
                'ceil': lambda args: math.ceil(args[0]) if args else 0,
                'pow': lambda args: math.pow(args[0], args[1]) if len(args) >= 2 else 0,
                'max': lambda args: max(args[0], args[1]) if len(args) >= 2 else (args[0] if args else 0),
                'min': lambda args: min(args[0], args[1]) if len(args) >= 2 else (args[0] if args else 0),
                'round': lambda args: round(args[0]) if args else 0,
            }
            for name, func in math_funcs.items():
                env.variables[name] = ('__builtin__', func)
            self.events.append({"type": "rizz", "message": f"📐 rizz math — imported {len(math_funcs)} functions"})
        else:
            raise MemeRuntimeError("unknown_module", line=node.line, detail=f"Module '{module}' not found")
        return None

    # ─── Try/Catch ───────────────────────────────────────────
    def _exec_TryCatchStatement(self, node, env):
        self.events.append({"type": "caught", "message": "🛡️ caught block entered"})
        try:
            self._exec_block(node.try_body, Environment(parent=env))
        except MemeGGExit:
            raise  # Don't catch gg exits
        except MemeReturnSignal:
            raise  # Don't catch returns
        except MemeBreakSignal:
            raise  # Don't catch breaks
        except MemeContinueSignal:
            raise  # Don't catch continues
        except Exception as e:
            self.events.append({"type": "fumbled", "message": f"😬 fumbled — caught error: {e}"})
            catch_env = Environment(parent=env)
            # Bind the error to 'theW' in the catch scope
            catch_env.set_var('theW', str(e))
            self._exec_block(node.catch_body, catch_env)
        return None

    # ─── Increment ───────────────────────────────────────────
    def _exec_IncrementStatement(self, node, env):
        val = env.get(node.name, line=node.line)
        new_val = val + 1
        env.update(node.name, new_val, line=node.line)
        self.events.append({"type": "sheesh", "message": f"📈 sheesh {node.name} → {new_val}"})
        return new_val

    # ─── Decrement ───────────────────────────────────────────
    def _exec_DecrementStatement(self, node, env):
        val = env.get(node.name, line=node.line)
        new_val = val - 1
        env.update(node.name, new_val, line=node.line)
        self.events.append({"type": "ratiod", "message": f"📉 ratiod {node.name} → {new_val}"})
        return new_val

    # ─── Main Character Block ────────────────────────────────
    def _exec_MainCharacterBlock(self, node, env):
        self.events.append({"type": "main_character", "message": "🏆 Main character energy activated!"})
        return self._exec_block(node.body, Environment(parent=env))

    # ─── Bussin (String Interpolation) ───────────────────────
    def _exec_BussinCall(self, node, env):
        template = self._exec(node.template, env)
        if not isinstance(template, str):
            template = str(template)

        # Replace {identifier} with values from environment
        def replace_var(match):
            var_name = match.group(1)
            try:
                val = env.get(var_name)
                return self._format_value(val)
            except MemeNameError:
                return f"{{{var_name}}}"  # Leave unreplaced if not found

        result = re.sub(r'\{(\w+)\}', replace_var, template)
        self.events.append({"type": "bussin", "message": f"🔥 bussin interpolation"})
        return result

    # ─── Delulu (Random) ─────────────────────────────────────
    def _exec_DeluluCall(self, node, env):
        min_val = int(self._exec(node.min_val, env))
        max_val = int(self._exec(node.max_val, env))
        result = random.randint(min_val, max_val)
        self.events.append({"type": "delulu", "message": f"🎲 delulu({min_val}, {max_val}) → {result}"})
        return result

    # ─── Function Declaration ────────────────────────────────
    def _exec_FunctionDecl(self, node, env):
        env.set_func(node.name, node)
        return None

    # ─── Function Call ───────────────────────────────────────
    def _exec_FunctionCall(self, node, env):
        func = env.get(node.name, line=node.line)

        # Handle built-in functions (stored as tuples)
        if isinstance(func, tuple) and func[0] == '__builtin__':
            args = [self._exec(arg, env) for arg in node.args]
            return func[1](args)

        # Handle callable lambdas
        if callable(func) and not isinstance(func, FunctionDecl):
            args = [self._exec(arg, env) for arg in node.args]
            return func(args)

        if not isinstance(func, FunctionDecl):
            raise MemeRuntimeError(
                "not_callable",
                line=node.line,
                detail=f"'{node.name}' is not a mission (function)"
            )

        if len(node.args) != len(func.params):
            raise MemeRuntimeError(
                "invalid_operation",
                line=node.line,
                detail=f"mission '{node.name}' expects {len(func.params)} args, got {len(node.args)}"
            )

        # Create new environment for the function scope
        func_env = Environment(parent=env)
        for param_name, arg_node in zip(func.params, node.args):
            arg_value = self._exec(arg_node, env)
            func_env.set_var(param_name, arg_value)

        try:
            self._exec_block(func.body, func_env)
        except MemeReturnSignal as ret:
            return ret.value

        return None

    # ─── Return Statement ────────────────────────────────────
    def _exec_ReturnStatement(self, node, env):
        value = self._exec(node.value, env) if node.value else None
        raise MemeReturnSignal(value)

    # ─── Yap (Print) ────────────────────────────────────────
    def _exec_YapCall(self, node, env):
        values = [self._exec(arg, env) for arg in node.args]
        output_str = " ".join(self._format_value(v) for v in values)
        self.output.append(output_str)
        self.events.append({"type": "yap", "message": output_str})
        return None

    # ─── Skill Issue (Throw) ─────────────────────────────────
    def _exec_SkillIssue(self, node, env):
        message = self._exec(node.message, env) if node.message else "Unspecified skill issue"
        self.events.append({"type": "skill_issue", "message": str(message)})
        raise MemeRuntimeError(
            "skill_issue",
            line=node.line,
            detail=str(message)
        )

    # ─── GG (Exit) ──────────────────────────────────────────
    def _exec_GGStatement(self, node, env):
        self.events.append({"type": "gg", "message": "gg — Program exited successfully 🎮"})
        raise MemeGGExit()

    # ─── Index Access ────────────────────────────────────────
    def _exec_IndexAccess(self, node, env):
        obj = self._exec(node.obj, env)
        index = self._exec(node.index, env)
        try:
            if isinstance(obj, dict):
                return obj[index]
            return obj[int(index)]
        except (IndexError, KeyError):
            raise MemeRuntimeError("index_out_of_range", line=node.line)
        except TypeError:
            raise MemeTypeError("indexable", type(obj).__name__, line=node.line)

    # ─── Helpers ─────────────────────────────────────────────
    def _format_value(self, value):
        """Format a value for yap() output."""
        if value is None:
            return "ghosted"
        if isinstance(value, bool):
            return "fr" if value else "cap"
        if isinstance(value, list):
            return "[" + ", ".join(self._format_value(v) for v in value) + "]"
        if isinstance(value, dict):
            pairs = ", ".join(f"{self._format_value(k)}: {self._format_value(v)}" for k, v in value.items())
            return "{" + pairs + "}"
        return str(value)


def run(source_code):
    """Convenience function: parse and interpret MemeLang source code."""
    from .parser import parse
    ast = parse(source_code)
    interpreter = Interpreter()
    return interpreter.interpret(ast)
