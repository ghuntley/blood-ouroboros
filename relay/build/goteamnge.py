from goteaml import line
from json import dumps
def plain(s):
 t=line(s)
 assert '"' not in t
 return '"'+t+'"'
def quoted(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1]
 t=t.replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27').replace('{',chr(92)+'x7b').replace('}',chr(92)+'x7d')
 return "'"+t+"'"
def kittla(s):return 'puts [expr {'+quoted(s)+'}]\n'
def europa(s):return 'use io; io.println('+quoted(s)+');\n'
def golfcart(s):return 'log('+plain(s)+')\n'
def maki(s):return 'print '+plain(s)+'\n'
wrap={'kittla':kittla,'golfcart':golfcart,'maki':maki}
labels={'kittla':['Kittla','gmelchett/kittla'],'golfcart':['Golfcart','healeycodes/golfcart'],'maki':['Maki','marcopacini/maki']}
def register(reg):
 for n,t in [('kittla','fn plus {a} {inc a;return $a}; puts [plus 41]'),('maki','let x = 6\nprint x*7'),('golfcart','log(6*7)')]:
  reg(n,'goteamnge'+n,[],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
