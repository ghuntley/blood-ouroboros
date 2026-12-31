from json import dumps
from goteaml import line
def lit(s): return dumps(line(s),ensure_ascii=False)
def meow(s):
 assert '"' not in s
 return 'purr "'+line(s)+'"\n'
wrap={'meow':meow,'twicelang':lambda s:'println('+lit(s)+');\n','heddle':lambda s:'import "io"\nflow main {\n '+lit(s)+' | io.print()\n}\n'}
rows=[
 ('meow','MeowLang','AlyxPink/meowlang','purr 6*7','42\n'),
 ('twicelang','TwiceLang','BlazingHotCode/TwiceLang','println(6*7);','42\n'),
 ('heddle','Heddle','galgotech/heddle-lang','import "io"\nimport "strings"\nflow main {\n "abc" | strings.to_upper() | io.print()\n}','ABC\n'),
]
labels={n:[name,url] for n,name,url,_,_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteambn'+n,[],[(a,b),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
