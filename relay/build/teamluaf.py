def breeze(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return "print('"+t+"') unless false\n"
wrap={'breezelua':breeze}
labels={'breezelua':['Breeze (rdapaz)','rdapaz/breeze']}
def register(reg):
 reg('breezelua','lua',['/tools/teamluaf/breezelua.lua'],[
  ('twice = (x) -> x * 2\nprint(twice(21))\n','42\n'),
  ('print("hello #{6*7}")\n','hello 42\n'),
  (breeze('abc\n'),'abc\n')],'github.com/rdapaz/breeze')

def compact(s):
 import re
 assert s.endswith('\n')
 parts=re.split(r'(\\{16,})',s[:-1])
 if len(parts)==1:return breeze(s)
 terms=[]
 for i,x in enumerate(parts):
  if i%2:terms.append('string.rep(string.char(92),'+str(len(x))+')')
  elif x:terms.append(breeze(x+'\n').split('print(',1)[1].rsplit(') unless false',1)[0])
 return 'print(table.concat(['+','.join(terms)+'])) unless false\n'
wrap['breezelua']=compact
