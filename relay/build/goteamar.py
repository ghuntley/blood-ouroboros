from goteaml import line
from json import dumps
def cgam(s):
 return '"'+line(s).replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'"\n'
wrap={'cgam':cgam,'cloe':lambda s:'(print '+dumps(line(s),ensure_ascii=False)+')\n'}
rows=[
 ('cgam','Cgam','crides/cgam','6 7*'),
 ('cloe','Cloe','cloe-lang/cloe','(print (* 6 7))'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamar'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
