class SyntaxDirectedTranslator:
  def translate(self, ast):
      # Very simple SDT: emit pseudo-IR lines while walking AST
      out = []
      self.walk(ast, out)
      return out

  def walk(self, node, out):
      if node is None:
          return
      if node.kind == "VarDecl":
          typ, name = node.value
          out.append(f"declare {typ} {name}")
          if node.children:
              out.append(f"{name} = {self.expr_str(node.children[0])}")
      elif node.kind == "Assign":
          out.append(f"{node.value} = {self.expr_str(node.children[0])}")
      elif node.kind in {"If","For","DoWhile","Block","Program","MethodDecl","ClassDecl"}:
          out.append(f"# enter {node.kind}")
          for c in node.children:
              self.walk(c, out)
          out.append(f"# exit {node.kind}")
      else:
          for c in node.children:
              self.walk(c, out)

  def expr_str(self, node):
      if node.kind == "Num":
          return node.value
      if node.kind == "Str":
          return f'"{node.value}"'
      if node.kind == "Id":
          return node.value
      if node.kind == "BinOp":
          return f"({self.expr_str(node.children[0])} {node.value} {self.expr_str(node.children[1])})"
      return "<expr?>"