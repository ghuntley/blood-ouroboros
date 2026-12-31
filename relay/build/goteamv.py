from json import dumps
from goteaml import line
def q(s):return dumps(s,ensure_ascii=False)
def ludwig(s):
 assert s.endswith(' \n')
 return 'println('+q(s[:-2])+')\n'
wrap={
 'ludwig_ldg':ludwig,
 'hanling':lambda s:'print('+q(line(s))+') \n',
}
rows=[
 ('ludwig_ldg','Ludwig (.ldg)','ludwigLanguage/ludwig',('println(6*7)','42 \n')),
 ('hanling','Hanling','GuYang17/hanling',('x = 6\nprint(x * 7)','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='abc \n' if n=='ludwig_ldg' else 'abc\n'
  reg(n,'goteamv'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
