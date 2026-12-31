from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={'evie':lambda s:'package main imports("io")\nfn main() { io.println('+q(s)+') }\n','fml':lambda s:'printfn '+q(s)+'\n','kukel':lambda s:'main(args) { println('+q(s)+'); }\n'}
rows=[
 ('evie','Evie','hxkhan/evie','package main imports("io")\nfn main() { io.println(6*7) }'),
 ('fml','FML','JeremyOttley/fml','printfn (6*7)'),
 ('kukel','Kukel','maarten-boot/kukel','main(args) { println(6*7); }')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambq'+n,[],[(a,'42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+url)
