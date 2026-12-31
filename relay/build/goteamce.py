from goteaml import line
from goteamcd import single
def raw(s):
 assert '"' not in s
 return '"'+line(s)+'"'
def unquoted(s):return 'print('+single(s)+')\n'
wrap={'zlang':lambda s:'println('+raw(s)+');\n','scarlet':lambda s:'@Println('+raw(s)+')\n'}
rows=[
 ('zlang','Zlang','Chasing1020/zlang','println(6*7);'),
 ('scarlet','Scarlet','PaulioRandall/scarlet-go','x <- 6\n@Println(x*7)\n')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamce'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
