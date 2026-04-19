"""
MemeLang Custom Error Classes
Every error comes with a meme message, an error type, and a meme reference.
"""


class MemeLangError(Exception):
    """Base error class for all MemeLang errors."""
    def __init__(self, message, line=None, column=None, meme_type="generic"):
        self.message = message
        self.line = line
        self.column = column
        self.meme_type = meme_type
        super().__init__(self.format_message())

    def format_message(self):
        loc = f" (line {self.line})" if self.line else ""
        return f"💀 {self.message}{loc}"


class MemeSyntaxError(MemeLangError):
    """Syntax errors — triggered by bad grammar."""
    
    MESSAGES = {
        "unexpected_token": "Brother, what is this syntax? 💀",
        "missing_brace": "You opened a vibe but never closed it... { without }",
        "missing_paren": "Where's the other parenthesis? It ghosted you 👻",
        "missing_condition": "vibeCheck needs a condition, bestie",
        "invalid_expression": "This expression is giving... nothing. Literally nothing.",
        "unexpected_eof": "The code just... stopped. Mid-sentence. Dramatic much?",
        "invalid_for_syntax": "ratio loop needs: ratio i in range(start, end) { }",
        "invalid_assert_syntax": "noCap needs: noCap (condition) \"message\"",
        "invalid_dict_syntax": "based dict needs: based { \"key\": value }",
        "invalid_augmented_assign": "lowkey lowkey needs: lowkey lowkey x + 5",
    }

    def __init__(self, error_key="unexpected_token", line=None, column=None, detail=""):
        msg = self.MESSAGES.get(error_key, self.MESSAGES["unexpected_token"])
        if detail:
            msg += f"\n   ↳ {detail}"
        super().__init__(msg, line, column, meme_type="syntax_error")


class MemeRuntimeError(MemeLangError):
    """Runtime errors — when the code runs but vibes are off."""
    
    MESSAGES = {
        "division_by_zero": "Dividing by zero? That's a crime against mathematics 🚨",
        "infinite_loop": "You let him cook too long — kitchen's on fire 🔥",
        "stack_overflow": "Too much recursion. The stack said 'I'm out' 🏃",
        "index_out_of_range": "You reached too far, Icarus 🪽",
        "invalid_operation": "You can't do that, that's illegal (in this language at least)",
        "type_mismatch": "You can't mix these vibes, bestie",
        "skill_issue": "Skill Issue detected 🎯",
        "assertion_failed": "noCap violation! The assertion was cap 🧢",
        "unknown_module": "That module doesn't exist bestie, we only got 'math' rn 📐",
        "dict_key_error": "That key doesn't exist in the dict, fam 🔑",
        "not_callable": "You tried to call something that's not a function, bestie 📞",
        "break_outside_loop": "slay outside a loop? That's not how it works 💅",
        "continue_outside_loop": "periodt outside a loop? Nah bestie 🙅",
        "const_reassign": "That's lockedIn, you can't change it 🔒",
    }

    def __init__(self, error_key="invalid_operation", line=None, column=None, detail=""):
        msg = self.MESSAGES.get(error_key, self.MESSAGES["invalid_operation"])
        if detail:
            msg += f"\n   ↳ {detail}"
        super().__init__(msg, line, column, meme_type="runtime_error")


class MemeNameError(MemeLangError):
    """Name errors — undefined variables or functions."""
    
    def __init__(self, name, line=None, column=None):
        msg = f"Who invited '{name}'? (Variable/function not found) 🤔"
        super().__init__(msg, line, column, meme_type="name_error")


class MemeTypeError(MemeLangError):
    """Type errors — wrong types in operations."""
    
    def __init__(self, expected, got, line=None, column=None):
        msg = f"Expected {expected} energy but got {got} energy. Type mismatch! 😤"
        super().__init__(msg, line, column, meme_type="type_error")


class MemeConstError(MemeLangError):
    """Constant reassignment error."""
    
    def __init__(self, name, line=None, column=None):
        msg = f"Bro, '{name}' is lockedIn. You can't change it. It's over. 🔒"
        super().__init__(msg, line, column, meme_type="const_error")


class MemeAssertionError(MemeLangError):
    """Assertion failed — noCap violation."""
    
    def __init__(self, message="Assertion failed", line=None, column=None):
        msg = f"noCap violation! {message} 🧢"
        super().__init__(msg, line, column, meme_type="assertion_error")


class MemeGGExit(Exception):
    """Special exception for gg (program exit) — not really an error."""
    def __init__(self):
        super().__init__("gg — Program exited successfully 🎮")


class MemeReturnSignal(Exception):
    """Signal for function return — used internally by interpreter."""
    def __init__(self, value=None):
        self.value = value
        super().__init__("Return signal")


class MemeBreakSignal(Exception):
    """Signal for slay (break) — used internally by interpreter."""
    def __init__(self):
        super().__init__("Break signal")


class MemeContinueSignal(Exception):
    """Signal for periodt (continue) — used internally by interpreter."""
    def __init__(self):
        super().__init__("Continue signal")
