class ErrorReporter:
  def __init__(self):
      self.lex_errors = []
      self.syntax_errors = []
      self.semantic_errors = []

  def lex(self, line, col, msg):
      self.lex_errors.append((line, col, msg))

  def syntax(self, line, col, msg):
      self.syntax_errors.append((line, col, msg))

  def semantic(self, line, col, msg):
      self.semantic_errors.append((line, col, msg))

  def has_errors(self):
      return any([self.lex_errors, self.syntax_errors, self.semantic_errors])

  def report(self):
      out = []
      for kind, arr in [("Lexical", self.lex_errors),
                        ("Syntactic", self.syntax_errors),
                        ("Semantic", self.semantic_errors)]:
          if arr:
              out.append(f"{kind} errors:")
              for (l, c, m) in arr:
                  out.append(f"  line {l}, col {c}: {m}")
      return "\n".join(out) if out else "No errors."