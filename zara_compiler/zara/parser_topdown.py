from .common import ASTNode

class Cursor:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self, k=0):
        j = self.i + k
        return self.tokens[j] if j < len(self.tokens) else None

    def match(self, kind=None, value=None):
        t = self.peek()
        if not t:
            return None
        if kind and t.kind != kind:
            return None
        if value and t.value != value:
            return None
        self.i += 1
        return t

class TopDownParser:
    """
    Minimal recursive-descent parser for:
      program := (classDecl | methodDecl | stmt)*

      stmt := varDecl ';'
            | assign ';'
            | ifStmt
            | forStmt
            | doWhileStmt
            | block

      varDecl := type ID ('=' expr)?
      assign  := ID '=' expr
      expr    := term (('+'|'-') term)*
      term    := factor (('*'|'/') factor)*
      factor  := NUM | STR | ID | '(' expr ')'

      ifStmt  := 'if' '(' expr ')' block ('else' block)?
      forStmt := 'for' '(' assign ';' expr ';' assign ')' block
      doWhile := 'do' block 'while' '(' expr ')' ';'

      block   := '{' stmt* '}'
    """
    def __init__(self, errors):
        self.errors = errors

    def parse(self, tokens):
        self.cur = Cursor(tokens)
        root = ASTNode("Program")
        while self.cur.peek():
            node = self.parse_top()
            if node:
                root.add(node)
            else:
                # try to recover by consuming one token
                t = self.cur.match()
                self.errors.syntax(t.line if t else -1, t.col if t else -1, "Unexpected token; recovery by skip.")
        return root

    def parse_top(self):
        t = self.cur.peek()
        if not t:
            return None
        if t.kind == "KW" and t.value == "class":
            return self.class_decl()
        if t.kind == "KW" and t.value == "method":
            return self.method_decl()
        # otherwise a statement
        return self.stmt()

    def class_decl(self):
        self.cur.match("KW", "class")
        name = self.cur.match("ID")
        if not name:
            self.errors.syntax(-1, -1, "Expected class name")
        body = self.block()
        return ASTNode("ClassDecl", [body], value=name.value if name else "<?>")

    def method_decl(self):
        self.cur.match("KW", "method")
        name = self.cur.match("ID")
        body = self.block()
        return ASTNode("MethodDecl", [body], value=name.value if name else "<?>")

    def stmt(self):
        t = self.cur.peek()
        if not t:
            return None
        if t.kind == "KW" and t.value in {"integer","float","string","array","stack"}:
            node = self.var_decl()
            self.cur.match("PUNCT", ";")
            return node
        if t.kind == "ID":
            node = self.assign()
            self.cur.match("PUNCT", ";")
            return node
        if t.kind == "KW" and t.value == "if":
            return self.if_stmt()
        if t.kind == "KW" and t.value == "for":
            return self.for_stmt()
        if t.kind == "KW" and t.value == "do":
            return self.do_while()
        if t.kind == "PUNCT" and t.value == "{":
            return self.block()
        # fallback
        self.errors.syntax(t.line, t.col, f"Unknown statement starting with {t.kind}:{t.value}")
        self.cur.match()  # consume
        return None

    def var_decl(self):
        typ = self.cur.match("KW")
        name = self.cur.match("ID")
        init = None
        if (tok := self.cur.peek()) and tok.kind == "OP" and tok.value == "=":
            self.cur.match("OP", "=")
            init = self.expr()
        return ASTNode("VarDecl", [init] if init else [], value=(typ.value if typ else "<?>", name.value if name else "<?>"))

    def assign(self):
        name = self.cur.match("ID")
        self.cur.match("OP", "=")
        e = self.expr()
        return ASTNode("Assign", [e], value=name.value if name else "<?>")

    def expr(self):
        node = self.term()
        while (tok := self.cur.peek()) and tok.kind == "OP" and tok.value in {"+","-"}:
            op = self.cur.match("OP")
            rhs = self.term()
            node = ASTNode("BinOp", [node, rhs], value=op.value if op else "<?>")
        return node

    def term(self):
        node = self.factor()
        while (tok := self.cur.peek()) and tok.kind == "OP" and tok.value in {"*","/"}:
            op = self.cur.match("OP")
            rhs = self.factor()
            node = ASTNode("BinOp", [node, rhs], value=op.value if op else "<?>")
        return node

    def factor(self):
        t = self.cur.peek()
        if not t:
            return ASTNode("Error")
        if t.kind == "NUM":
            self.cur.match("NUM")
            return ASTNode("Num", value=t.value)
        if t.kind == "STR":
            self.cur.match("STR")
            return ASTNode("Str", value=t.value)
        if t.kind == "ID":
            self.cur.match("ID")
            return ASTNode("Id", value=t.value)
        if t.kind == "PUNCT" and t.value == "(":
            self.cur.match("PUNCT", "(")
            e = self.expr()
            self.cur.match("PUNCT", ")")
            return e
        self.errors.syntax(t.line, t.col, f"Bad factor: {t.value}")
        self.cur.match()
        return ASTNode("Error")

    def block(self):
        self.cur.match("PUNCT", "{")
        node = ASTNode("Block")
        while (tok := self.cur.peek()) and not (tok.kind == "PUNCT" and tok.value == "}"):
            s = self.stmt()
            if s:
                node.add(s)
        self.cur.match("PUNCT", "}")
        return node

    def if_stmt(self):
        self.cur.match("KW", "if")
        self.cur.match("PUNCT", "(")
        cond = self.expr()
        self.cur.match("PUNCT", ")")
        then = self.block()
        else_block = None
        if (tok := self.cur.peek()) and tok.kind == "KW" and tok.value == "else":
            self.cur.match("KW", "else")
            else_block = self.block()
        children = [cond, then] + ([else_block] if else_block else [])
        return ASTNode("If", children)

    def for_stmt(self):
        self.cur.match("KW", "for")
        self.cur.match("PUNCT", "(")
        init = self.assign()
        self.cur.match("PUNCT", ";")
        cond = self.expr()
        self.cur.match("PUNCT", ";")
        step = self.assign()
        self.cur.match("PUNCT", ")")
        body = self.block()
        return ASTNode("For", [init, cond, step, body])

    def do_while(self):
        self.cur.match("KW", "do")
        body = self.block()
        self.cur.match("KW", "while")
        self.cur.match("PUNCT", "(")
        cond = self.expr()
        self.cur.match("PUNCT", ")")
        self.cur.match("PUNCT", ";")
        return ASTNode("DoWhile", [body, cond])