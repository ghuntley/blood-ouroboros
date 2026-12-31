from json import dumps
from goteaml import line
def golem(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace('\\"',r'\u{22}').replace("'",r'\u{27}')
 return "println('"+t+"')\n"
def bug(s):return 'print('+dumps(s,ensure_ascii=False)+')\n'
def umbra(s):return 'stdout '+dumps(s,ensure_ascii=False).replace(chr(92)+'n',chr(10))+'\n'
wrap={'golem':golem,'buglang':bug,'umbra':umbra}
rows=[('golem','Golem','foolin/golem-lang','println(6*7)','42\n'),('buglang','Bug-lang','UzStack/bug-lang','print(6*7)','42'),('umbra','Umbra','pmqueiroz/umbra','stdout 6*7','42')]
labels={n:[label,url] for n,label,url,_,_ in rows}
def register(reg):
 for n,_,url,p,e in rows:reg(n,'goteamcz'+n,[],[(p,e),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
