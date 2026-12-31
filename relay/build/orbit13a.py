import json
def module(body):
 return 'module Main;\nimport Stdlib.Prelude open;\n'+body+';\n'
def juvix(s):
 assert s.endswith('\n')
 return module("main : IO := printStringLn "+json.dumps(s[:-1],ensure_ascii=False))
wrap={'juvix':juvix}
labels={'juvix':['juvix','Independent Juvix typed function subset / QuickJS']}
def register(reg):
 reg('juvix','qjs',['--std','--script','/tools/orbit13a.js'],[
 (module('add (x y : Nat) : Nat := x + y; main : Nat := add (2 * 9) 24'),'42\n'),
 (module('select (b : Bool) (a c : Nat) : Nat := if | b := a | else := c; main : Nat := select false 5 9'),'9\n'),
 (module('square (x : Nat) : Nat := x * x; twice (n : Nat) : Nat := n + n; main : Nat := twice (square 6)'),'72\n'),
 (module('greet (s : String) : IO := printStringLn s; main : IO := greet "hi"'),'hi\n'),
 (juvix('abc "def"\n123\\456\n'),'abc "def"\n123\\456\n')],'github.com/anoma/juvix')
