from goteaml import line
from json import dumps
def zensigil(s):return 'emit '+dumps(line(s),ensure_ascii=False)+'\n'
def ypsh(s):
 t=line(s)
 assert t.isascii() and '\\(' not in t
 return 'print('+dumps(t)+')\n'
wrap={'zensigil':zensigil,'ypsh':ypsh}
labels={'ypsh':['YPSH','nercone-archives/ypsh'],'zensigil':['ZenSigil','zenoutlabs/zensigil']}
def register(reg):
 reg('ypsh','python',['-B','/tools/pymuz24/yp.py'],[('print(6*7)\n','42\n'),('func twice(n: int) { print(n+n) }\ntwice(7)\n','14\n'),(ypsh('a"b\\x\nQ\n'),'a"b\\x\nQ\n')],'github.com/nercone-archives/ypsh')
 reg('zensigil','python',['-B','/tools/pymuz24/zen.py'],[('let a = 6\nemit a * 7\n','42\n'),('emit "abc"\nemit "def"\n','abc\ndef\n'),(zensigil('a"b\\c\nZ\n'),'a"b\\c\nZ\n')],'github.com/zenoutlabs/zensigil')
