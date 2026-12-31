from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={'tarn':lambda s:'fn main() { print('+q(s)+') }\n','idiotic':lambda s:'print('+q(s)+');\n','eloquence':lambda s:'show('+q(s)+')\n'}
rows=[
 ('tarn','Tarn','hellpuffyt/tarn-lang','fn main() { print(6*7) }'),
 ('idiotic','Idiotic','adarshschizo/Idiotic','fn mul(n){ return n*7; } print(mul(6));'),
 ('eloquence','Eloquence','amoghasbhardwaj/Eloquence','show(6 times 7)'),
]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamaz'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
