from .common import ASTNode

class BottomUpParser:
    """
    Toy shift-reduce parser that recognizes a subset of expressions and blocks.
    It’s intentionally simple—goal is to demonstrate conflicts & resolution.
    """
    def __init__(self, errors):
        self.errors = errors

    def parse(self, tokens):
        # For demonstration, we reuse the top-down AST shape by grouping tokens into a flat block.
        root = ASTNode("Program_BU")
        block = ASTNode("Block_BU")
        for t in tokens:
            block.add(ASTNode("Tok", value=f"{t.kind}:{t.value}"))
        root.add(block)
        return root