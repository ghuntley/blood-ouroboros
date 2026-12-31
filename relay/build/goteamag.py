from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={
 'doma':lambda s:'(printf "'+dumps(s,ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22')+'")\n',
 'buresu':lambda s:'(display '+q(s)+')\n',
 'keai':lambda s:q(s)+'\n',
 'gismo':lambda s:'$PRINTLN('+q(s)+')\n',
}
rows=[
 ('doma','Doma','walteranderson/doma','(+ 20 22)'),
 ('buresu','Buresu','bassosimone/buresu','(display (* 6 7))'),
 ('keai','Keai','zautumnz/keai','6*7'),
 ('gismo','Gismo','LeoEnglert/GismoProgrammingLanguage','$PRINTLN($MUL(6,7))'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamag'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
