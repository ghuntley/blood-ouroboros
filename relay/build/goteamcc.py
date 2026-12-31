from goteaml import line
from json import dumps
def program(kind,value):
 return dumps(dict(type='module',name='relay',functions=[dict(type='function',name='main',params=[],returns=kind,body=[dict(type='return',value=value)])]),ensure_ascii=False,separators=(',',':'))+'\n'
def literal(v):return dict(type='literal',value=v)
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={'alas':lambda s:program('string',literal(line(s))),'blbx':lambda s:'print('+q(s)+')\n','transcript':lambda s:'print('+q(s)+');\n'}
rows=[
 ('alas','ALaS','dshills/alas',program('int',dict(type='binary',op='*',left=literal(6),right=literal(7)))),
 ('transcript','TranScript','bobappleyard/ts','def double(x) = x*2; print(double(21));'),
 ('blbx','BLBX','ikodane842/blbx-lang','print(6*7)')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamcc'+n,[],[(a,'42\n'),(wrap[n]('a"b\\c\n'),'a"b\\c\n')],'github.com/'+url)
