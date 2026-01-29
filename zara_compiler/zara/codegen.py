class CodeGenerator:
  """
  Generate toy assembly from TAC:
    - decl -> .alloc
    - x = y op z -> OP y, z -> MOV x, t
    - labels and gotos preserved
  """
  def generate(self, tac):
      asm = []
      for line in tac:
          if line.startswith("decl "):
              _, typ, name = line.split()
              asm.append(f".alloc {name} ; {typ}")
          elif line.startswith("label "):
              asm.append(line.replace("label ", "") + ":")
          elif line.startswith("goto "):
              asm.append(f"JMP {line.split()[1]}")
          elif line.startswith("if "):
              # 'if t1 goto L' -> JNZ t1, L
              parts = line.split()
              asm.append(f"JNZ {parts[1]}, {parts[3]}")
          elif " = " in line:
              lhs, rhs = line.split(" = ", 1)
              parts = rhs.split()
              if len(parts) == 3 and parts[1] in {"+","-","*","/"}:
                  a, op, b = parts
                  opmap = {"+":"ADD","-":"SUB","*":"MUL","/":"DIV"}
                  asm.append(f"{opmap[op]} {a}, {b}")
                  asm.append(f"MOV {lhs}, R")  # pretend result in R
              else:
                  asm.append(f"MOV {lhs}, {rhs}")
          else:
              asm.append(f"; {line}")
      return asm