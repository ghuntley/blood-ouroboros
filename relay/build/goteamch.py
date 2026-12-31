from goteaml import line
from goteamcg import tender
def nanosharp(s):
 t=line(s)
 assert "'" not in t and "==" not in t and "\n" not in t
 return "x = '"+t+"'\nprint(x)\n"
def tender_q(s):
 return tender(s).replace("'","`+string(bytes([39]))+`").replace("==","`+string(bytes([61,61]))+`")
def windlang(s):
 t=line(s)
 assert '"' not in t
 assert "@QW@" not in t
 t=t.replace(chr(92),"@QW@")
 return 'println("'+t+'".replaceAll("@QW@","'+chr(92)+'"));\n'
wrap={'windlang':windlang,'nanosharp':nanosharp}
rows=[
 ('windlang','WindLang','joetifa2003/windlang','println(6*7);'),
 ('nanosharp','NanoSharp','Catrious/NanoSharp','if 7 > 3 {\nprint("42")\n}')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamch'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
