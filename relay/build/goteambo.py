from goteaml import line
from json import dumps
def runey(s):
 return 'println("'+line(s).replace('\\','\\\\').replace('"','\\"')+'")\n'
def oro(s):
 q=' + "\\""[1] + '
 return 'println('+q.join('"'+p.replace('\\','\\\\')+'"' for p in line(s).split('"'))+')\n'
wrap={'crust':lambda s:'deliver('+dumps(line(s),ensure_ascii=False)+')\n','runey':runey,'oro':oro}
rows=[
 ('crust','cRust','Sintfoap/cRust','deliver(6*7)'),
 ('runey','Rune (RuneVM)','RednibCoding/runevm','printer = fun(x) { println(x*7) }\nprinter(6)'),
 ('oro','Oro','luiscm/oro','val answer = 6 * 7\nprintln(answer)')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambo'+n,[],[(a,'42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+url)
