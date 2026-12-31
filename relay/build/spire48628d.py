D='__INSERT_TABLE__'
def encode(s):
 return s.translate({i:'=> c '+str(i)+'\n' for i in range(128)})
class Program(str):pass
def emit(s):
 assert s.isascii()
 y=Program(D.join(encode(t) for t in s.split(D)));y.original=s
 return y
wrap={'can28':emit}
labels={'can28':['Can','Can word and bitwise operator subset / CPython WASI']}
bad=['0 x := 1\n','=> c notset\n']
def register(reg):
 reg('can28','python',['-B','/tools/spire48628d.py'],[
 ('8 x := 0x40\n=> c x | 1\n','A'),
 ('4 y := 0b1111\n=> v y ◊ 0o7\n','8'),
 ('8 a := 0d10\n=> v a << 1\n','20'),
 ('=> c 0x142\n','B')],'esolangs.org/w/index.php?title=Can&oldid=191071')
