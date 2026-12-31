from json import dumps
from goteaml import line
def lit(s):return dumps(line(s),ensure_ascii=False)
wrap={'lumenlm':lambda s:'func main() { println('+lit(s)+'); }\n','kroma':lambda s:'println('+lit(s)+')\n','bark':lambda s:lit(s).replace('{','\\{').replace('}','\\}')+' > println()\n'}
rows=[
 ('lumenlm','Lumen (.lm)','michaellanpart/lumen','func main() { println(6*7); }','42\n'),
 ('kroma','Kroma','kroma-lang/kroma-scr','println(6*7)','42\n'),
 ('bark','Bark','bark-lang/bark','"hello" > str.upper() > println()','HELLO\n'),
]
labels={n:[name,url] for n,name,url,_,_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteambm'+n,[],[(a,b),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
