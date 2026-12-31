from json import dumps
from goteaml import line
from goteamw import raw
def q(s):return dumps(s,ensure_ascii=False)
def ilang(s):
 s=line(s)
 assert s.startswith('"') and s.endswith('"')
 return s+';\n'
def tel(s):
 return "print('"+dumps(line(s),ensure_ascii=True)[1:-1].replace('\\"','\\u0022').replace("'","\\u0027")+"')\n"
wrap={
 'colon':lambda s:'print('+raw(s)+')\n',
 'tel':tel,
 'ilang':ilang,
 'crab':lambda s:'func main(){println('+q(line(s))+');}\n',
 'tatu':lambda s:'(println '+q(line(s))+')\n',
 'narfscript':lambda s:'function main(){printf("%s",'+q(s)+');}\n',
}
rows=[
 ('colon','Colon','aelobdog/colon-lang',('print(6*7)','42\n')),
 ('ilang','Ilang','isaacwengler/ilang',('6*7;','42\n')),
 ('crab','Crab','juho05/crab',('func main(){println(6*7);}','42\n')),
 ('tatu','Tatu','danielspk/tatu-lang',('(println (* 6 7))','42\n')),
 ('narfscript','NarfScript','moefh/narfscript',('function main(){printf("%d",6*7);}','42')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='"abc"\n' if n=='ilang' else 'abc\n'
  reg(n,'goteamy'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
