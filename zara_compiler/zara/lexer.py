import re
from .common import Token

KEYWORDS = {
    "if", "else", "do", "while", "for",
    "class", "method", "return",
    "integer", "float", "string", "array", "stack"
}

OPERATORS = {
    "=", "*", "/", "-", ">", "==", "+", "<", ">=", "<=", "!="
}

PUNCT = {"(", ")", "{", "}", ";", ",", "[", "]"}

TOKEN_SPEC = [
    ("NUMBER",   r'\d+(\.\d+)?'),
    ("STRING",   r'"[^"\n]*"'),
    ("ID",       r'[A-Za-z_][A-Za-z0-9_]*'),
    ("OP",       r'==|>=|<=|!=|[=+\-*/><]'),
    ("PUNCT",    r'[()\{\};,\[\]]'),
    ("NEWLINE",  r'\n'),
    ("SKIP",     r'[ \t]+'),
    ("MISMATCH", r'.'),
]

master = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))

class Lexer:
    def __init__(self, errors):
        self.errors = errors

    def tokenize(self, text):
        line = 1
        col = 1
        for m in master.finditer(text):
            kind = m.lastgroup
            value = m.group()
            if kind == "NEWLINE":
                line += 1
                col = 1
                continue
            elif kind == "SKIP":
                col += len(value)
                continue
            elif kind == "ID":
                if value in KEYWORDS:
                    yield Token("KW", value, line, col)
                else:
                    yield Token("ID", value, line, col)
            elif kind == "NUMBER":
                yield Token("NUM", value, line, col)
            elif kind == "STRING":
                yield Token("STR", value[1:-1], line, col)
            elif kind == "OP":
                if value in OPERATORS:
                    yield Token("OP", value, line, col)
                else:
                    self.errors.lex(line, col, f"Unknown operator '{value}'")
            elif kind == "PUNCT":
                yield Token("PUNCT", value, line, col)
            elif kind == "MISMATCH":
                self.errors.lex(line, col, f"Unexpected character '{value}'")
            col += len(value)