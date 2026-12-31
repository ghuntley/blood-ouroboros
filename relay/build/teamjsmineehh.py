def say(s):
 assert s.endswith('\n')
 q='"' if '"' not in s else "'"
 assert q not in s
 return 'print('+q+s[:-1]+q+');\n'
wrap={'eel':say}
labels={'eel':['eel','rjmags1/eel / QuickJS']}
tests=[('fn sq(n: number): number { return n*n; } print(sq(7));','49\n'),('print(13 // 4);','3\n')]
def register(reg):
 reg('eel','qjs',['--std','--script','/tools/teamjsmineehh-eel.js'],tests,'github.com/rjmags1/eel/tree/a039e0d8b3ea3005fe046d7a3aede8f7104c804e')
