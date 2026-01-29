import sys
from pathlib import Path

from zara.symbol_table import SymbolTable
from zara.lexer import Lexer
from zara.parser_topdown import TopDownParser
from zara.parser_bottomup import BottomUpParser
from zara.semantics import SemanticAnalyzer
from zara.sdt import SyntaxDirectedTranslator
from zara.ir import IRBuilder
from zara.optimizer import Optimizer
from zara.oop import OOPSupport
from zara.codegen import CodeGenerator
from zara.errors import ErrorReporter

SAMPLE = Path("zara/samples/program.zr")

def banner(title):
    print("\n" + "="*80)
    print(title)
    print("="*80)

def main():
    if not SAMPLE.exists():
        print("Missing samples/program.zr")
        sys.exit(1)

    source = SAMPLE.read_text()

    # Week 11: central error reporter
    errors = ErrorReporter()

    # Week 1: Symbol table
    banner("Week 1: Symbol Table")
    symtab = SymbolTable()
    # Preload built-in types
    for t in ["integer", "float", "string", "array", "stack"]:
        symtab.add_type(t)
    print(symtab.debug_dump())

    # Week 2: Lexical analysis
    banner("Week 2: Lexical Analysis")
    lexer = Lexer(errors)
    tokens = list(lexer.tokenize(source))
    print("Tokens:")
    for tk in tokens[:60]:
        print(f"  {tk}")
    if len(tokens) > 60:
        print(f"  ... ({len(tokens)} total)")

    # Week 3: Top-down parsing (recursive descent)
    banner("Week 3: Syntax Analysis (Top-Down)")
    td_parser = TopDownParser(errors)
    ast_td = td_parser.parse(tokens)
    print("Top-down AST (summary):")
    print(ast_td.summary())

    # Week 4: Bottom-up parsing (shift-reduce, toy)
    banner("Week 4: Syntax Analysis (Bottom-Up)")
    bu_parser = BottomUpParser(errors)
    ast_bu = bu_parser.parse(tokens)
    print("Bottom-up AST (summary):")
    print(ast_bu.summary())

    # Week 5: Semantic analysis
    banner("Week 5: Semantic Analysis")
    sema = SemanticAnalyzer(errors, symtab)
    sema.check(ast_td)
    print("Semantic checks complete.")
    if errors.has_errors():
        print(errors.report())

    # Week 6: Syntax-directed translation
    banner("Week 6: Syntax-Directed Translation")
    sdt = SyntaxDirectedTranslator()
    sdt_ir = sdt.translate(ast_td)
    print("SDT intermediate (preview):")
    for line in sdt_ir[:20]:
        print("  ", line)
    if len(sdt_ir) > 20:
        print(f"  ... ({len(sdt_ir)} lines)")

    # Week 7: Intermediate representation (TAC)
    banner("Week 7: Intermediate Representation (TAC)")
    irb = IRBuilder()
    tac = irb.build(ast_td)
    for line in tac[:25]:
        print("  ", line)
    if len(tac) > 25:
        print(f"  ... ({len(tac)} lines)")

    # Week 8: Optimization
    banner("Week 8: Code Optimization")
    opt = Optimizer()
    tac_opt = opt.optimize(tac)
    print("Optimized TAC:")
    for line in tac_opt[:25]:
        print("  ", line)
    if len(tac_opt) > 25:
        print(f"  ... ({len(tac_opt)} lines)")

    # Week 9: Object-oriented support
    banner("Week 9: Object-Oriented Code")
    oop = OOPSupport(errors, symtab)
    oop_info = oop.process(ast_td)
    print("OOP summary:")
    print(oop_info)

    # Week 10: Code generation (toy assembly)
    banner("Week 10: Machine Code Generation")
    codegen = CodeGenerator()
    asm = codegen.generate(tac_opt)
    for line in asm[:30]:
        print("  ", line)
    if len(asm) > 30:
        print(f"  ... ({len(asm)} lines)")

    # Week 11: Error handling & recovery
    banner("Week 11: Error Handling & Recovery")
    if errors.has_errors():
        print("Errors detected:")
        print(errors.report())
    else:
        print("No errors detected. Recovery mechanisms idle.")

if __name__ == "__main__":
    main()