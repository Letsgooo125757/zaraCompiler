from dataclasses import dataclass

@dataclass
class Token:
    kind: str
    value: str
    line: int
    col: int

class ASTNode:
    def __init__(self, kind, children=None, value=None, meta=None):
        self.kind = kind
        self.children = children or []
        self.value = value
        self.meta = meta or {}

    def add(self, node):
        self.children.append(node)
        return node

    def summary(self, depth=0):
        pad = "  " * depth
        s = f"{pad}{self.kind}"
        if self.value is not None:
            s += f"({self.value})"
        for c in self.children:
            s += "\n" + c.summary(depth + 1)
        return s