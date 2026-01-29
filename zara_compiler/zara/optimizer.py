class Optimizer:
  """
  Simple optimizations:
    - Constant folding on TAC lines like t = const op const
    - Dead code elimination: remove temps never used
  """
  def optimize(self, tac):
      tac = self.constant_fold(tac)
      tac = self.dead_code_elim(tac)
      tac = self.loop_invariant_motion(tac)  # illustrative
      return tac

  def constant_fold(self, tac):
      out = []
      for line in tac:
          if " = " in line and any(op in line for op in [" + ", " - ", " * ", " / "]):
              lhs, rhs = line.split(" = ", 1)
              parts = rhs.split()
              if len(parts) == 3:
                  a, op, b = parts
                  try:
                      if a.startswith('"') or b.startswith('"'):
                          raise ValueError()
                      va = float(a)
                      vb = float(b)
                      val = None
                      if op == "+": val = va + vb
                      elif op == "-": val = va - vb
                      elif op == "*": val = va * vb
                      elif op == "/": val = va / vb if vb != 0 else va / vb
                      if val is not None:
                          out.append(f"{lhs} = {int(val) if val.is_integer() else val}")
                          continue
                  except Exception:
                      pass
          out.append(line)
      return out

  def dead_code_elim(self, tac):
      assigned = []
      used = set()
      for line in tac:
          if " = " in line:
              lhs = line.split(" = ", 1)[0].strip()
              assigned.append(lhs)
              rhs = line.split(" = ", 1)[1]
              for tok in rhs.replace('"','').split():
                  if tok.startswith("t") or tok.isidentifier():
                      used.add(tok)
      keep = []
      for line in tac:
          if " = " in line:
              lhs = line.split(" = ", 1)[0].strip()
              if lhs.startswith("t") and lhs not in used:
                  continue
          keep.append(line)
      return keep

  def loop_invariant_motion(self, tac):
      # Illustrative: move 'decl' lines before labels if found inside loops
      out = []
      hoisted = []
      for line in tac:
          if line.startswith("decl "):
              hoisted.append(line)
          else:
              out.append(line)
      return hoisted + out