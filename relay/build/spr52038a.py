from functools import partial
from collections import Counter,deque
import string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
# Compact additions for the accumulator languages.
def paths(start,ops):
 paths={start:''};q=deque([start])
 while q:
  x=q.popleft()
  for op,v in ops(x):
   if -256<=v<1024 and v not in paths:
    q.append(v);paths[v]=paths[x]+op
 return paths
z=paths(0,lambda n:[('s',n*n),('h',n//2),('i',n+1),('d',n-1)])
v=paths(3,lambda n:[('+aa',2*n),('-ba',-2-n),('-ca',-1-n),('+ba',n-2),('+ca',n-1),('!a',-n),('*aa',n*n),('-aa',0)])
def land(i):
 digits=str(i)
 return digits[0]+''.join('91+*'+n+'+' for n in digits[1:])+'.'
def deck(k,i):
 if k=='zidsho38':return 'z'+z[i]+'o'
 if k=='threevar38':return 'Ra'+v[i]+'<a'
 if k=='atsml38':return land(i)
 if k=='icegrid38':return format(i,'08b')+'.'
 if k=='tueue38':return 'ASC '+str(i)+'\n'
 if k=='nandnz38':return str(3+i)+' -1 0\n'
 if k=='butter38':return 's'+str(i)+'a'
 raise KeyError(k)
head='0 0 132\n'+' '.join(map(str,range(129)))+'\n'
plans=[
 ('teak','tueue38','ocon','println("','")\n','',''),
 ('anikode','threevar38','caju',"say.out('","')\n",'',''),
 ('patialajs','zidsho38','atlas',"bolo '","'\n",'',''),
 ('starlight','icegrid38','furryscript','print("','")\n','','~ '),
 ('tragscript','atsml38','forge',"puts('","')\n",'','@'),
 ('velt','butter38','dante',"print('","')\n",'',''),
 ('clats','nandnz38','nih','echo("','")\n',head,'0 0 -1\n0 0 -1')]
class Src(str):pass
def table(s,k):return s.translate({ord(c):deck(k,ord(c)) for c in set(s)})
def nandcode(s):
 vals=list(range(129))+sorted({ord(c) for c in s if ord(c)>128})
 offset={chr(c):3+i for i,c in enumerate(vals)}
 return ('0 0 '+str(len(vals)+3)+'\n'+' '.join(map(str,vals))+'\n', lambda c:str(offset[c])+' -1 0\n')
def emit(plan,s):
 n,k,t,p,q,pre,post=plan
 assert k in ('butter38','nandnz38') or s.isascii(),(k,repr(s[:30]))
 if k=='nandnz38':
  pre,convert=nandcode(s)
  a=pre+D.join(u.translate({ord(c):convert(c) for c in set(s)}) for u in s.split(D))+post
 else:a=pre+D.join(table(u,k) for u in s.split(D))+post
 if not a.endswith('\n'):a+='\n'
 x=Src(a);x.src=s;return x
def bridge(plan,x):
 h,k,t,p,q,pre,post=plan
 s=x.src
 if k=='tueue38':
  assert s.endswith('\n')
  s=s[:-1];post=deck(k,10).rstrip('\n')
 symbols=Counter(s.replace(D,''));chars=sorted(set(A)|set(symbols),key=lambda c:(c not in A,-symbols[c],c))
 if k=='nandnz38':
  pre,convert=nandcode(s)
  out={c:convert(c) for c in chars}
 else:out={c:deck(k,ord(c)) for c in chars}
 used=set(''.join(out.values())+pre+post+A)
 pool=[c for c in string.ascii_letters if c not in used and c not in "QJVZ"]
 esc=pool.pop()
 tokens=pool+[esc+a+b for a in pool for b in pool]
 assert len(tokens)>len(chars)+2
 trans=dict(zip(chars,tokens))
 body=D.join(u.translate({ord(c):t for c,t in trans.items()}) for u in s.split(D))
 pairs=[(c,trans[c]) for c in A]
 more=[(trans[c],out[c]) for c in chars]
 if pre:body=tokens[-1]+body;more.append((tokens[-1],pre))
 if post:body+=tokens[-2];more.append((tokens[-2],post))
 def quote(t):return "'"+t.replace('\n','\\n')+"'"
 terms=''.join('.replaceAll('+quote(a)+','+quote(b)+')' for a,b in pairs+sorted(more,key=lambda p:(-len(p[0]),len(p[1]))))
 if h in ('anikode','tragscript'):
  decl,sep,done=('let ',' ','say.out(c)') if h=='anikode' else ('var ',';','puts(c)')
  return decl+"c='"+body+"'"+terms.replace('.replaceAll(',sep+'c=c.replaceAll(')+sep+done+'\n'
 return p+body+p[-1]+terms+q[1:]
wrap={w[1]:partial(emit,w) for w in plans}
hosts={w[0]:partial(bridge,w) for w in plans}
records={
 'zidsho38':('Zidsho',194671,'Unicode accumulator, square and halving',[('iisssso',chr(65536)),('iissshhho',' '),('iiidssso',chr(256))],'do'),
 'threevar38':('Three variable modification language',164616,'Three registers, reset and arithmetic',[('*aa*ac*cc-ca<a','H'),('+ba>a','1'),('!b*ab>bRb>b','6-2')],'+ax'),
 'tueue38':('Tueue',151452,'Two queues, accumulator, labels and jumps',[('ENQ 3\nENQ 4\nADD\nOUT 1QU','7'),('INC 3\nLAB loop\nOUT ACC\nDEC 1\nIAJ 0 done\nJMP loop\nLAB done','321'),('ENQ 65\nSWP\nENQ 66\nASC 2QU\nASC 1QU','BA')],'DEQ'),
 'icegrid38':('🍦',201045,'Cyclic grid with dual bit stacks and output extension',[('01000001.~ ','A'),('01000010//.~ ','B'),('01000011/01000100./.~ ','DC')],'01\n1'),
 'nandnz38':('NANDNZ',185539,'Self-modifying NAND and indexed character output',[('0 0 3\n5 -1 65\n0 0 -1\n0 0 -1','A'),('0 0 6\n5 -1 90\n8 -1 66\n0 0 -1\n0 0 -1','B'),('0 0 3\n5 -1 88\n5 -1 0\n0 0 -1\n0 0 -1','XX')],'99 -1 0'),
 'atsml38':('At some land',112172,'Funge grid, arithmetic and stack operations',[('89*.@','H'),('88*1+.@','A'),('>89*:..@','HH')],'1+.'),
 'butter38':('Butterbrain',94220,'Absolute cell tape with nested expressions',[('s6s*7p','42'),('s65g2s@0as+1a','AB'),('g12svps-5p','127')],'s@')}
labels={k:[n,f+' / CPython WASI'] for k,(n,r,f,t,b) in records.items()}
def register(reg):
 for k,(n,r,f,t,b) in records.items():reg(k,'python',['-B','/tools/spr52038a/main.py',k],t,'esolangs.org/w/index.php?oldid='+str(r))
