def gates(s):
 import goteamcd
 text=goteamcd.gates_q(s)
 assert text.isascii() and text.startswith('"') and text.endswith('"\n')
 return text[:-1]+' \n'
def loquora(s):
 assert s.startswith('"') and s.endswith('" \n')
 return 'print('+s[:-2]+');\n'
wrap={'loquora':loquora}
labels={'loquora':['Loquora','willzeng274/loquora']}
def register(reg):
 reg('loquora','teamrustog',[],[('print(6 * 7);','42 \n'),('print(6 + 5);','11 \n'),('print(6,7);','6 7 \n'),('print("abc");','"abc" \n')],'github.com/willzeng274/loquora')
