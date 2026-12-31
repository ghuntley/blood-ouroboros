from goteaml import line
from json import dumps
def runescr(s):
 return 'package main; protected int main(){trace('+dumps(line(s),ensure_ascii=False)+'); return 0;}\n'
def jet(s):
 assert '"' not in s
 return 'x = "'+line(s)+'"; puts(x)\n'
def tender(s):
 t=line(s)
 t=t.replace('`','`+string(bytes([96]))+`').replace('"','`+string(bytes([34]))+`').replace('${','`+string(bytes([36]))+`{')
 return '(`'+t+'`) |> println\n'
wrap={'jetlang':jet,'tender':tender,'runescr':runescr}
rows=[
 ('runescr','RuneScript','AurielSolaris/runescript','package main; protected int main(){trace(6*7); return 0;}'),
 ('jetlang','Jet','alexjwhite-cb/jet-lang','f = meth: x { x * 7 }; puts(f(6))'),
 ('tender','Tender','2dprototype/tender','matrix([[42]]).trace |> println')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamcg'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
