import string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Code(str):pass
def emit(t):
 return t.translate({ord(c):'≓'+c+'I̅!' for c in set(t)})
def tilde(s):
 a,b=s.split(D)
 chars=sorted(set(a+b+A))
 pool=[c for c in string.ascii_letters+'!%&()*+,-./:;<>?@^_~' if c not in A+'otTIJQOq']
 keys={c:c for c in A}
 for c in chars:
  if c not in A:keys[c]=pool.pop(0)
 prefix='';n=0
 for c in chars:
  prefix+='t'*(ord(c)-n)+'='+keys[c];n=ord(c)
 raw=D.join(''.join(map(keys.get,x)) for x in (a,b))
 t=Code(prefix+D.join(map(emit,raw.split(D))))
 t.prefix=prefix;t.raw=raw
 return t
def grid(body):
 assert '"' not in body and 'o' not in body
 pad=' '*(len(body)+2)
 return '|o'+pad+'#\n|."'+body+'"#\n|#'+pad+'#'
class Course(str):
 def replace(self,k,v,*args):
  if k==D:return grid(self.body.replace(D,v))
  return super().replace(k,v,*args)
def tramp(s):
 t=Course(grid(s));t.body=s;return t
def omni(t):
 src=t.body
 return """Calculate lData as '"""+src.raw+"""'
Calculate lText as '"""+src.prefix+"""'
For i from 1 to len(lData) step 1
Calculate lText as con(lText,unichr(8787),mid(lData,i,1),unichr(73,773,33))
End For
Calculate lPad as '  '
For i from 1 to len(lText) step 1
Calculate lPad as con(lPad,' ')
End For
Quit method con('|o',lPad,chr(35,10,124,46,34),lText,chr(34,35,10,124,35),lPad,'#')
"""
def table(d):return emit(d)
wrap={'btilde43':tilde,'tramp43':tramp,'omnis43':omni}
labels={'btilde43':['∽','Backwards tilde dual-stack and accumulator interpreter / CPython WASI'],'tramp43':['Trampolines','Marble physics, three stacks and strings / CPython WASI'],'omnis43':['Omnis Studio','Omnis method loops, calculations and return values / CPython WASI']}
refs={'btilde43':'esolangs.org/w/index.php?title=%E2%88%BD&oldid=186283','tramp43':'esolangs.org/w/index.php?title=Trampolines&oldid=195969','omnis43':'www.omnis.net/developers/documentation/command-reference/quit_method.html'}
def drop(ops):
 rows=['|o#'];p=0
 for i,c in enumerate(ops+'#'):
  p+=i//2+1
  while len(rows)<p:rows.append('| #')
  rows.append('|'+c+'#')
 return '\n'.join(rows)
tests={'btilde43':[("tt=Xtt≓XI̅'","2"),("tttI̅:;","113"),("ttQI̅tI̅O'","2"),("t"*65+"I̅!!","AA")],
'tramp43':[(drop('67*;'),'42'),(drop('5]}2+;'),'7'),(drop('89*:'),'H'),(grid('Hi!'),'Hi!')],
'omnis43':[("Calculate i as 3*7\nQuit method i+2","23"),("Quit method mid('other',2,3)","the"),("Calculate v as ''\nFor i from 1 to 3 step 1\nCalculate v as con(v,chr(i+64))\nEnd For\nQuit method v","ABC"),("Quit method con(unichr(8787),chr(65))","≓A")]}
bad={'btilde43':'≓x','tramp43':drop('*'),'omnis43':'Quit method missing'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sun56043c/go.py',k],tests[k],refs[k])
