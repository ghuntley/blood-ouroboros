from goteaml import line
from json import dumps
def funl(s):
 t=line(s)
 assert '@@QL@' not in t
 t=t.replace('"','@@QL@').replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\t','\\t')
 return "ns main\nmain = proc()\n import stdio\n import stdstr\n call(stdio.printline call(stdstr.replace '"+t+"' '@@QL@' sprintf('%c' 34)))\nend\nendns\n"
def lontara(s):
 assert '"' not in s
 return 'paui("'+line(s)+'");\n'
wrap={'lontara':lontara,'funl':funl,'taulanggo':lambda s:'println('+dumps(line(s),ensure_ascii=False).replace("{","{{").replace("}","}}")+')\n'}
rows=[
 ('lontara','Lontara','dayattt111/lontara-lang','taroi x = 6; paui(x*7);'),
 ('funl','FunL','anssihalmeaho/funl',"ns main\nmain = proc()\n import stdio\n call(stdio.printline mul(6 7))\nend\nendns"),
 ('taulanggo','Tau (τ)','NicoNex/tau','double = fn(x) { return x * 2 }\nprintln(double(21))')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamca'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
def tau_literal(s):
 t=line(s)
 p=' '.join(n+'=string(bytes(['+str(ord(c))+']))' for n,c in zip('qubl','"\'\x60{'))
 t=''.join({'{':'`+l+`','"':'`+q+`',"'":'`+u+`','`':'`+b+`'}.get(c,c) for c in t)
 return p+' println(`'+t+'`)\n'
wrap['taulanggo']=tau_literal
