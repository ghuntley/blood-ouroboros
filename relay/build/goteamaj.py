from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def adz(s):
 return 'set x '+''.join(('\\x%02x'%ord(c)) if c in ' \t\n\r;\\$"[]{}#' else c for c in line(s))+'\n'
def setly(s):
 assert '"' not in s and '\n' not in line(s)
 return 'print("'+line(s)+'")\n'
wrap={
 'adz':adz,
 'setly':setly,
 'fluxvm':lambda s:'func main(){return '+q(s)+'}\n',
 'fluxone':lambda s:'print('+q(s)+');\n',
}
rows=[
 ('adz','ADZ','sparques/adz','* 6 7'),
 ('setly','Setly','eduardo-lamounier/setly','print(6*7)'),
 ('fluxvm','Flux (Xirelogy)','xirelogy/go-flux','func mul($x){return $x * 7} func main(){return mul(6)}'),
 ('fluxone','Flux 1.0','dfernandes1099/Flux','fn twice(x){ return x * 2; } print(twice(21));'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamaj'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
def gs(s):
 def piece(t):
  return '+sprintf(`%c`,96)+'.join('`'+x+'`' for x in t.split('`'))
 return 'println('+'+sprintf(`%c`,34)+'.join(piece(x) for x in line(s).split('"'))+')\n'
def awsl(s):
 assert '"' not in s
 return 'print("'+line(s)+'");\n'
wrap.update(gs=gs,awsl=awsl)
rows.append(('awsl','AWS Scripting Language','boattime/awsl','s = 0; for (x in [6, 36]) { s = s + x; } print(s);'))
labels['awsl']=['AWS Scripting Language','boattime/awsl']
