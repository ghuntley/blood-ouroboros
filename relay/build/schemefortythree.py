import re
def quiqunix(s):
 assert s.isascii() and '\0' not in s
 special={"'":'94*3+','\n':'91+','\r':'94+'}
 return ''.join(special[p] if p in special else "'"+p+"'" for p in re.split("(['\r\n])",s) if p)+'0r>:@o~x'
wrap={'quiqunix':quiqunix}
labels={'quiqunix':['Nix (Quiqucode)','Scheme toroidal stack interpreter']}
def register(reg):
 quine="'0r94*3+>:@o~x"
 reg('quiqunix','qjs',['--std','--script','/tools/schemefortythree/quiqunix.js'],[
 ('67*nx','42'),
 ("'abc'roooXx",'abc'),
 ("'Hello, World!'0r>:@o~x",'Hello, World!'),
 (quine,quine),
 ('12fnnx','12'),
 (quiqunix("A'Z\r\n"),"A'Z\r\n")],
 'esolangs.org/w/index.php?title=Nix&oldid=69361')
