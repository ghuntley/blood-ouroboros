import json
D='__INSERT_TABLE__'
def emit(s):
 return D.join(''.join(str(ord(c))+'.' for c in z) for z in s.split(D))+'\n'
wrap={'smellivy':emit}
labels={'smellivy':['Smellcode','Integer stack, variables, literal characters and arithmetic subset / QuickJS']}
def register(reg):
 reg('smellivy','qjs',['--std','--script','/tools/ivy50648b.js'],controls,'esolangs.org/w/index.php?title=Smellcode&oldid=135452')
controls=[('60 5+.', 'A'), ('11 6*A a.', 'B'), ('33 0#+.', 'B'), ('`Z.', 'Z')]
negative='1+.'
