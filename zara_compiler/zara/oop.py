class OOPSupport:
  """
  Minimal OOP model: collect class names and method names from AST.
  """
  def __init__(self, errors, symtab):
      self.errors = errors
      self.symtab = symtab

  def process(self, ast):
      classes = []
      methods = []
      self.walk(ast, classes, methods)
      return f"Classes: {classes}\nMethods: {methods}"

  def walk(self, node, classes, methods):
      if node is None:
          return
      if node.kind == "ClassDecl":
          classes.append(node.value)
      if node.kind == "MethodDecl":
          methods.append(node.value)
      for c in node.children:
          self.walk(c, classes, methods)