class SymbolTable:
  def __init__(self):
      self.types = set()
      self.scopes = [{}]  # stack of dicts: name -> {type, kind, extra}

  def add_type(self, tname):
      self.types.add(tname)

  def enter_scope(self):
      self.scopes.append({})

  def exit_scope(self):
      self.scopes.pop()

  def declare(self, name, typ, kind="var", extra=None):
      if typ not in self.types:
          raise ValueError(f"Unknown type: {typ}")
      scope = self.scopes[-1]
      scope[name] = {"type": typ, "kind": kind, "extra": extra or {}}

  def update(self, name, **kwargs):
      for scope in reversed(self.scopes):
          if name in scope:
              scope[name].update(kwargs)
              return True
      return False

  def lookup(self, name):
      for scope in reversed(self.scopes):
          if name in scope:
              return scope[name]
      return None

  def debug_dump(self):
      out = ["SymbolTable:"]
      for i, scope in enumerate(self.scopes):
          out.append(f"  Scope {i}:")
          for k, v in scope.items():
              out.append(f"    {k} -> {v}")
      out.append(f"  Types: {sorted(self.types)}")
      return "\n".join(out)