def m(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join('Print "'+line.replace('"','"+Chr$(34)+"')+'"\n' for line in s[:-1].split('\n'))
wrap={'m2000b43':m}
labels={'m2000b43':['M2000 Interpreter','Local M2000 module and loop subset / CPython WASI']}
controls=[('Module Code {\nLong a=68\nWhile a>65 {\nPrint Chr$(a)\na-=1\n}\n}\nCode','D\nC\nB\n'),('a$="abc"\na$+="def"\nPrint a$+Chr$(34)','abcdef"\n'),('Print Chr$(Asc("W"))','W\n'),(m('x"y\n\n'),'x"y\n\n')]
def register(reg):reg('m2000b43','python',['-B','/tools/comet43b/m.py'],controls,'rosettacode.org/wiki/Category:M2000_Interpreter')
