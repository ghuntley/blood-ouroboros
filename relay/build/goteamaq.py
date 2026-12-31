from goteaml import line
from json import dumps
def neko(s):
 assert '`' not in s
 return 'print(`'+line(s)+'`)\n'
wrap={'neko':neko,'tlang':lambda s:'printLine '+dumps(line(s),ensure_ascii=False)+';\n'}
rows=[
 ('neko','Neko','HedariKun/neko','let x = 6\nprint(x * 7)'),
 ('tlang','TLang','XingjianXie/TLang','let P = {"x": 42}; let p = {"@template": P}; printLine (p.x);'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamaq'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
