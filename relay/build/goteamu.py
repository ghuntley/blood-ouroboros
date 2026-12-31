from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def chip(s):
 body=line(s)
 assert '"' not in body and '\n' not in body
 return 'func main(){print("'+body+'")}\n'
wrap={
 'chip':chip,
 'lizard':lambda s:'puts('+q(s)+')\n',
 'alipp':lambda s:'көрсөтүү('+q(s)+');\n',
 'sttp':lambda s:'$print('+q(s)+');\n',
}
rows=[
 ('chip','chip','jackspirou/chip',('func main(){print(6*7)}','42\n')),
 ('lizard','LizardScript','alejandruxxug/lizard-script',('function double(x) {x*2} puts(double(21))','42\n')),
 ('alipp','Alipp','asanoviskhak/alipp',('сакта x = 6; көрсөтүү(x*7);','42\n')),
 ('sttp','sttp','andygello555/sttp',('$print(6*7);','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamu'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
wrap['rexx']=lambda s:"say '"+line(s).replace("'","''").replace('"',"'||'22'x||'")+"'\n"
