from json import dumps
from goteaml import line
def vv(s):
 return 'extern "native" fun print(v)\nprint('+dumps(line(s),ensure_ascii=False).replace('{','{{').replace('}','}}')+')\n'
def sdg(s):
 assert '"' not in s
 return 'report "'+line(s)+'"\n'
wrap={'vv':vv,'sdg':sdg}
rows=[
 ('sdg','SDGScript','sdgscript/sdg',('budget 100 ops { report 6*7 }','42\n')),
 ('vv','VV','fj68/vvlang',('extern "native" fun print(v)\nprint(6*7)','42\n')),
 ('r2lang','R2Lang','arturoeanton/go-r2lang',('r2printer.println(6*7)','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamo'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)

from goteamh import safe
wrap['r2lang']=lambda s:'r2printer.println('+safe(line(s))+')\n'
