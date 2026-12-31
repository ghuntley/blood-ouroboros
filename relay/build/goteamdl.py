from json import dumps
from goteaml import line
def tread(s):
 assert chr(36)+'{' not in s
 return 'module hello\nfn main() -> Unit {\nprint('+dumps(line(s),ensure_ascii=False)+')\n}\n'
def whisker(s):
 t=line(s)
 tail=''
 for ch,marker in [(chr(92),'~w9W~'),('"','~w9Q~'),(chr(10),'~w9N~'),(chr(9),'~w9T~')]:
  if ch not in t:continue
  assert marker not in t
  t=t.replace(ch,marker)
  tail+=','+dumps(marker)+','+dumps(ch)+')'
 return 'print('+'replace('*tail.count(')')+dumps(t,ensure_ascii=False)+tail+')\n'
wrap={'tread':tread,'whisker':whisker}
labels={'tread':['Tread','sarvessveeriyah2312/Tread'],'whisker':['Whisker','135yshr/whisker']}
def register(reg):
 reg('tread','goteamdltread',[],[('module hello\nfn main() -> Unit {\nprint(6*7)\n}','42\n'),(tread('abc\n'),'abc\n')],'github.com/sarvessveeriyah2312/Tread')
 reg('whisker','goteamdlwhisker',[],[('print(6*7)','42\n'),(whisker('a"b\n'),'a"b\n')],'github.com/135yshr/whisker')
