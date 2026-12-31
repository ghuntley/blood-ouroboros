from json import dumps as q
from goteamd import clean,raw
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def indo(s):
 assert "'" not in s
 return "cetak('"+s.replace('\\','\\\\')+"');\n"
def y4(s):
 assert '\\' not in s
 return '打印('+q(lf(s),ensure_ascii=False)+')\n'
wrap={
 'indo':indo,
 'tokype':lambda s:'print('+raw(lf(s))+')\n',
 'y4':y4,
}
rows=[
 ('indo','IndoScript','hsnfirdaus/indoscript',('cetak(6*7);','42'),("cetak('hi');",'hi')),
 ('y4','Y4-Lang','4ra1n/y4-lang',('打印(6*7)\n','42\n'),('打印("hi")\n','hi\n')),
 ('tokype','Tokype','Glizdork/Tokype',('print(6*7)','42\n'),('print("hi")','hi\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteami'+n,[],[a,b],'github.com/'+url)
from ported import wat
wrap['wat']=lambda s:wat(s).replace('\n',' ').replace("'","\\27")
wrap['ivy']=lambda s:q(lf(s),ensure_ascii=False)+'\n'
wrap['groq']=lambda s:clean(s)+" + ''"+chr(10)
