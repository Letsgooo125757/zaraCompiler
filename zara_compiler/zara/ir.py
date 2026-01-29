class IRBuilder:
  """
  Build three-address code (TAC) from AST.
  """
  def __init__(self):
      self.temp_i = 0

  def new_temp(self):
      self.temp_i += 1
      return f"t{self.temp_i}"

  def build(self, ast):
      out = []
      self.walk(ast, out)
      return out

  def walk(self, node, out):
      if node is None:
          return
      k = node.kind
      if k == "VarDecl":
          typ, name = node.value
          out.append(f"decl {typ} {name}")
          if node.children:
              rhs, code = self.expr(node.children[0])
              out.extend(code)
              out.append(f"{name} = {rhs}")
      elif k == "Assign":
          rhs, code = self.expr(node.children[0])
          out.extend(code)
          out.append(f"{node.value} = {rhs}")
      elif k == "If":
          cond, code = self.expr(node.children[0])
          out.extend(code)
          out.append(f"if {cond} goto L_then")
          out.append(f"goto L_else")
          out.append("label L_then")
          self.walk(node.children[1], out)
          if len(node.children) > 2 and node.children[2]:
              out.append("goto L_end")
              out.append("label L_else")
              self.walk(node.children[2], out)
              out.append("label L_end")
          else:
              out.append("label L_else")
      elif k == "For":
          out.append("label L_for_init")
          self.walk(node.children[0], out)
          out.append("label L_for_cond")
          cond, code = self.expr(node.children[1])
          out.extend(code)
          out.append(f"if {cond} goto L_for_body")
          out.append("goto L_for_end")
          out.append("label L_for_body")
          self.walk(node.children[3], out)
          out.append("label L_for_step")
          self.walk(node.children[2], out)
          out.append("goto L_for_cond")
          out.append("label L_for_end")
      elif k == "DoWhile":
          out.append("label L_do")
          self.walk(node.children[0], out)
          cond, code = self.expr(node.children[1])
          out.extend(code)
          out.append(f"if {cond} goto L_do")
      elif k in {"Block","Program","MethodDecl","ClassDecl"}:
          for c in node.children:
              self.walk(c, out)

  def expr(self, node):
      if node.kind == "Num":
          return node.value, []
      if node.kind == "Str":
          return f'"{node.value}"', []
      if node.kind == "Id":
          return node.value, []
      if node.kind == "BinOp":
          left, code_l = self.expr(node.children[0])
          right, code_r = self.expr(node.children[1])
          t = self.new_temp()
          code = code_l + code_r + [f"{t} = {left} {node.value} {right}"]
          return t, code
      return "<expr?>", []