import json,collections,string,re
from urllib.parse import quote
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def brain(c):
 b=bin(ord(c))[2:]
 return ('+'+''.join('d'+('+' if x=='1' else '') for x in b[1:]) if ord(c) else '')+'=~'
units={'bf58058':brain}
def encode(s,k):
 if k not in units:return s
 return s.translate({ord(c):units[k](c) for c in set(s)})
def emit(s,k):
 assert s.isascii()
 t=Program(D.join(encode(x,k) for x in s.split(D))+'|')
 t.raw=s;t.key=k
 return t
def cmain(body):return '#include <stdio.h>\nint main () { '+body+' return 0; }\n'
def ctalk(t):
 q=lambda v:json.dumps(v).replace('~',r'\176');s=t.raw
 used=sorted(set(s.replace(D,'')+A))
 table=' '.join('table[%d]=%s;'%(ord(c),q(units[t.key](c))) for c in used)
 return cmain('String new text; text = '+q(s)+'; int i; char *table[128]; '+table+' printf("%s",'+q(prefix)+'); for(i=0;i<text length;i++){printf("%s",table[text at i]);} printf("%s",'+q(tau_seq('|'))+');')
wrap={'ct58058':ctalk,'bf58058':lambda s:emit(s,'bf58058')}
paths={20:['formulang ct58058 tau58058 bf58058 num1231']}
hosts={}
forms=units
refs={'ct58058':('ctalk','ctalk.sourceforge.io/doc/CtalkLanguageRef.html','Ctalk 0.66 String messages, loops and character table indexing'),
'bf58058':('Brainflub',108890,'Accumulator with doubling and buffered output')}
controls={'ct58058':[(cmain('String new t; t = "Test"; printf("%d",t length);'),'4'),(cmain('String new s; s = "hello"; printf("%c",s at 1);'),'e'),(cmain('String new v; v = "AB"; v += "C"; printf("%s",v);'),'ABC')],
'bf58058':[('+'+'d'*6+'+=|','A'),('++dddd=,++=|','"'),('+'*70+'-=~=|','E\0')]}
negative={'ct58058':cmain('String new t; t = "ab"; printf("%c",t at 10);'),'bf58058':'++='}
def register(reg):
 for n,(name,ref,desc) in refs.items():
  if isinstance(ref,int):ref='esolangs.org/w/index.php?title='+quote(name.replace(' ','_'),safe='')+'&oldid='+str(ref)
  vm,args=('sky58058a',[n]) if n in units else ('python',['-B','/tools/sky58058a/'+n+'.py'])
  reg(n,vm,args,controls[n],ref)
labels={n:[t,x+(' / C WASI' if n in units else ' / CPython WASI')] for n,(t,r,x) in refs.items()}
def move(d):return '>'*d+'<'*(-d)
def tau_seq(s):
 cur=1;result=''
 for c in s:
  dest='~d+=|'.index(c)
  result+=move(dest-cur)+'w';cur=dest
 return result+move(1-cur)
def tau(c):return tau_seq(brain(c))
def init_tau(c):
 i=round(ord(c)**.5);delta=ord(c)-i*i
 return 'i'*i+'s'+'i'*delta+'d'*(-delta)
prefix='>'.join(map(init_tau,'~d+=|'))+'<<<'
def tau_src(s):
 t=Program(prefix+D.join(encode(part,'tau58058') for part in s.raw.split(D))+tau_seq('|'))
 t.raw=s.raw;t.key='tau58058'
 return t
units['tau58058']=tau
wrap['tau58058']=tau_src

refs['tau58058']=('Tau-Alpha-Upsilon',133541,'Memory tape, squaring and Unicode writes')
labels['tau58058']=['Tau-Alpha-Upsilon',refs['tau58058'][2]+' / C WASI']
controls['tau58058']=[('iiis;d;S;','8'),('iiiiiiiis;i;w;','A'),('i>ii<Si>S<S','122')]
negative['tau58058']='<'
