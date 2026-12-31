import json
from functools import lru_cache
from teamjsv import packed
D='__INSERT_TABLE__'
@lru_cache(maxsize=128)
def emit(c):return ''.join('1'+b for b in f'{ord(c):08b}'[::-1])
head='0000000010101'+'0'*29
class Program(str):pass
def smtm(s):
 assert s.isascii() and s and not s.startswith(D)
 x=Program(head+'0'+emit(s[0])[1:]+D.join(''.join(map(emit,v)) for v in s[1:].split(D)))
 x.target=s
 return x
def obs(item):
 s=item.target
 chars=set(s.replace(D,'')+'0123456789Xabcdef')
 a,b,t=[c for c in 'QYZ^~@%#!=z' if c not in chars][:3]
 x=packed(t+s[1:],'obs').rstrip()
 for c,v in [('0',a),('1',b)]+[(c,emit(c)) for c in sorted(chars-set('01'))]+[(a,emit('0')),(b,emit('1')),(t,head+'0'+emit(s[0])[1:])]:
  x+='.replace('+json.dumps(c)+','+json.dumps(v)+')'
 return x+'\n'
wrap={'smtm':smtm}
rows=[('smtm','Self-modifying Turing machine','Hakerh400 / QuickJS','esolangs.org/wiki/Self-modifying_Turing_machine',(head+'0110101010101110','A'),('00000010101'+'0'*31+'0011101010101110','B'),'')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsaw-'+n+'.js'],[a,b],url)
