from atlas10c import nogolfersland
D='__INSERT_TABLE__'
class Program(str):pass
codes=tuple(str(i)+'.' for i in range(128))
def encode(s):
 return ''.join(codes[v] for v in s.encode('ascii'))
def ael(s):
 p=Program(D.join(map(encode,s.split(D))))
 p.target=s
 return p
def convert(p):
 src=nogolfersland(p.target)
 assert src.endswith('r{,}\n')
 return src[:-5]+'r{.67*4+,}\n'
wrap={'ael':ael}
labels={'ael':['AEL','Pro465/esolangs AEL / CPython WASI']}
def register(reg):
 reg('ael','python',['-B','/tools/atlas10e/ael.py'],[
 ('6 7*#','42\n'),('65:1+~..','AB'),('[ABC]2@.','C'),('[hi]0+.','hi'),('3? [65+]m.','AAA'),(ael('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/pro465/esolangs/tree/fb009b3dfd7628428539e15987f181294f3e5ab0/ael')
