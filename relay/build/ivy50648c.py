import json
D='__INSERT_TABLE__'
def emit(s):
 return D.join(z.encode().hex() for z in s.split(D))+'\n'
wrap={'hexzeroivy':emit}
labels={'hexzeroivy':['Hex0','Comment-aware hexadecimal bootstrap assembler subset / QuickJS']}
def register(reg):
 reg('hexzeroivy','qjs',['--std','--script','/tools/ivy50648c.js'],controls,'esolangs.org/w/index.php?title=Hex0&oldid=198318')
controls=[('4142;dead\n43', 'ABC'), ('4#f\n4 6f', 'Do'), ('61 zz 62;43\n0A', 'ab\n'), ('41#00\n32', 'A2')]
negative='a'
