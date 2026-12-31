import json
def emit(s):
 assert s.endswith('\n')
 return 'writeLine('+json.dumps(s[:-1])+')\n'
wrap={'emal48':emit}
labels={'emal48':['EMal','Typed scalar functions and recursive expressions subset / QuickJS']}
def register(reg):
 reg('emal48','qjs',['--std','--script','/tools/arc49748c.js'],controls,'rosettacode.org/wiki/Category:EMal')
controls=[('type Example fun twice ← int by int x return x+x end writeLine(twice(9))', '18\n'), ('fun count ← int by int n if n < 1 do return 0 else do return n+count(n-1) end end writeLine(count(6))', '21\n'), ('writeLine("abc") writeLine(12*2)', 'abc\n24\n')]
negative='writeLine(unknown(3))'
