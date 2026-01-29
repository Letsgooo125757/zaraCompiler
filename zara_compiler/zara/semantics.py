from .common import ASTNode

class SemanticAnalyzer:
    def __init__(self, errors, symtab):
        self.errors = errors
        self.symtab = symtab

    def check(self, ast):
        # Walk AST: declare variables, check assignments, simple type rules
        self.symtab.enter_scope()
        self.visit(ast)
        self.symtab.exit_scope()

    def visit(self, node):
        if node is None:
            return
        k = node.kind
        if k == "VarDecl":
            typ, name = node.value
            try:
                self.symtab.declare(name, typ, kind="var")
            except Exception as e:
                self.errors.semantic(-1, -1, str(e))
            if node.children:
                self.visit(node.children[0])
        elif k == "Assign":
            info = self.symtab.lookup(node.value)
            if not info:
                self.errors.semantic(-1, -1, f"Undeclared variable '{node.value}'")
            self.visit(node.children[0])
        else:
            for c in node.children:
                self.visit(c)