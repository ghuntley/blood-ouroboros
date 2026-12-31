def lean(s):
 q=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
 return 'def main : IO Unit := do\n  let msg := "'+q+'"\n  IO.print msg\n'
wrap={'lean4':lean}
labels={'lean4':['Lean 4','Original Nat, String and do IO subset / CPython WASI']}
controls=[('def main : IO Unit := do\n  let n : Nat := 6\n  IO.println (n * 7)\n','42\n'),('def main : IO Unit := do\n  let s := "ab"\n  IO.print (s ++ s)\n  IO.println (2 + 3 * 4)\n','abab14\n'),('def main : IO Unit := do\n  IO.print (2 - 8)\n','0'),(lean('A"b\\c\nX'),'A"b\\c\nX')]
def register(reg):
 reg('lean4','python',['-B','/tools/atlas53a.py'],controls,'github.com/leanprover/lean4')
