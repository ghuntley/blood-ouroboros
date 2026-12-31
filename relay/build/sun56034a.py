import arc53862a as host
import string
D=host.D
class Src(str):pass
def frame(s,t):
 z=Src(t);z.orig=getattr(s,'orig',s.data if hasattr(s,'data') else s);return z
def tr(s,fn):return host.tr(s,fn)
def alpha(s):return sorted(map(ord,set(s.replace(D,'')+host.A)))
def tag(i):return string.ascii_lowercase[i//26]+string.ascii_lowercase[i%26]
def qcall(i):return tag(i)+'\n'
def quid(s):
 assert host.spool(s.data)==s
 octets=sorted(set(x[j:j+8] for x in host.bits[:128] for j in range(0,len(x),8)))
 tags={x:'p'+tag(j) for j,x in enumerate(octets)}
 prefix='Quid\nAdhuc\n'
 for x,t in tags.items():prefix+='Per '+t+'\n'+''.join('Eum\n' if c=='1' else 'Eum Eum\n' for c in x)+'Per\n'
 for i in alpha(s.data):
  x=host.bits[i]
  prefix+='Per '+tag(i)+'\n'+''.join(tags[x[j:j+8]]+'\n' for j in range(0,len(x),8))+'Per\n'
 z=frame(s,prefix+tr(s.data,qcall)+'Quid\n');z.pre=prefix;return z
def scall(i):return tag(i)+'(:0:)\n'
def supt(s):
 assert s==s.pre+tr(s.orig,qcall)+'Quid\n'
 def fn(c):return 'y'+tag(ord(c))
 def code(c):
  if c=='\n':return "%-['K']'A'%"
  if c==' ':return "%-['a']'A'%"
  return "'"+c+"'"
 def emit(x):return ''.join(fn(c)+'(:0:)\n' for c in x)
 chars=sorted(set(s.replace(D,'')))
 pre=''.join('fd '+fn(c)+' x:\nterm='+code(c)+'\nright(:term:)\nfi\n' for c in chars)
 pre+=''.join('fd '+tag(i)+' x:\n'+emit(qcall(i))+'fi\n' for i in alpha(s.orig))
 z=frame(s,pre+emit(s.pre)+tr(s.orig,scall)+emit('Quid\n'));return z
def out(x):return 'Nums[Repeat[Out],'+','.join(map(str,x.encode()[::-1]))+','+str(len(x))+']'
def tcall(i):return ','+out(scall(i))+',Null'
def tplane(x):
 return '<Timeplane xmlns="https://esolangs.org/wiki/Treadnil" dims="8000000,2"><Instant coords="1,2" already="false"><Instructions><Instruction ins="Instructions['+x+']/Null"/></Instructions><Stack/></Instant></Timeplane>'
def tread(s):
 a,b=s.split(D);x,y=s.orig.split(D)
 assert a.endswith(tr(x,scall)) and b.startswith(tr(y,scall))
 pre=a[:len(a)-len(tr(x,scall))];post=b[len(tr(y,scall)):]
 z=frame(s,tplane(','.join(out(pre[j:j+1000])+',Null' for j in range(0,len(pre),1000))+tr(s.orig,tcall)+','+out(post)+',Null,Extinction,Null'))
 return z
def wcall(i):return 'f'+tag(i)+'()\n'
def literal(x):return '"'+x.replace(chr(92),chr(92)*2).replace('"',r'\x22')+'"'
def tw(s):
 a,b=s.split(D);x,y=s.orig.split(D)
 assert a.endswith(tr(x,tcall)) and b.startswith(tr(y,tcall))
 pre=a[:len(a)-len(tr(x,tcall))];post=b[len(tr(y,tcall)):]
 def chunks(t):return ''.join('puts(1,'+literal(t[i:i+128])+')\n' for i in range(0,len(t),128))
 declarations=''.join('f'+tag(i)+'() := puts(1,'+literal(tcall(i))+')\n' for i in alpha(s.orig))
 return frame(s,declarations+'_() := {\n'+chunks(pre)+tr(s.orig,wcall)+chunks(post)+'}\n')
def topl(s):
 a,b=s.split(D);x,y=s.orig.split(D)
 assert a.endswith(tr(x,wcall)) and b.startswith(tr(y,wcall))
 pre=a[:len(a)-len(tr(x,wcall))];post=b[len(tr(y,wcall)):]
 # Share the decimal representations of individual source characters.
 chars=set(pre+post+''.join(wcall(i) for i in alpha(s.orig)))
 env=[];numbers={1:'N:One'}
 def number(i):
  if i not in numbers:
   n='I'+str(i);env.append('  init int N:Add('+number(i//2)+','+number(i-i//2)+') => '+n+'\n');numbers[i]=n
  return numbers[i]
 def name(c):return 'U'+str(ord(c))
 for c in sorted(chars):env.append('  init string S:FromASCII('+number(ord(c))+') => '+name(c)+'\n')
 def append(t):return 'S:Append('+','.join(t)+')'
 for i in alpha(s.orig):env.append('  init string '+append(map(name,wcall(i)))+' => '+host.var(i)+'\n')
 # Factor decimal byte tokens in the serialized queue prefix.
 import re
 def literal(text):
  parts=re.split(r'([0-9]{2,3},)',text)
  for i,p in enumerate(parts):
   if i%2:
    ident='W'+p[:-1]
    if ident not in seen:env.append('  init string '+append(map(name,p))+' => '+ident+'\n');seen.add(ident)
    yield ident
   else:yield from map(name,p)
 seen=set()
 p=','.join(literal(pre));q=','.join(literal(post))
 return host.main(''.join(env)+'  C:Print(S:Append('+p+','+tr(s.orig,host.word)+q+'))')
wrap={'quid56034':quid,'supt56034':supt,'tread56034':tread}
def table(d,k):return host.table(d,"topl62") if k=="sim56034" else tr(d,{'quid56034':qcall,'supt56034':scall,'tread56034':tcall,'toth56034':wcall}[k])
labels={'tread56034':['Treadnil','X propagation and numeric timeplane operations / CPython WASI'],'supt56034':['Suptiftam','Terminal tape, expressions and functions / CPython WASI'],'quid56034':['Quid','Seven cells, comparisons, loops and macros / CPython WASI']}
tests={'tread56034':[(tplane(out('Hi')+',Null'),'Hi'),(tplane('Nums[Add,50,15],Null,Out,Null'),'A'),(tplane('Nums[Mul,7,6],Null,Dup[Out],Null,Out,Null'),'**')],
'supt56034':[("term='Q'",'Q'),("term=%+['A']3%\nright(:term:)\nterm=%-['Z']1%",'DY'),("fd say x:\nterm=x\nright(:term:)\nfi\nsay(:'A':)\nsay(:'B':)",'AB')],
'quid56034':[('Quid\nAdhuc\nPraeter\nPraeter\nEum\nQuid','4'),('Quid\nAdhuc\nFactus\nEum\nHabet\nEum\nQuid','A1'),('Quid\nPer step\nEum\nErant\nPer\nAdhuc\nAdhuc\nTunc\nstep\nPost\nQuid','21')]}
bad={'tread56034':tplane('Out,Null'),'supt56034':'term=oops','quid56034':'Quid\nEum Erant\nQuid'}
def register(reg):
 reg("toth56034","python",["-B","/tools/sun56034a/run.py","toth56034"],tests["toth56034"],"www.vttoth.com/CMS/index.php/projects/14-w-compiler/51-w-syntax-specifications")
 reg("sim56034","python",["-B","/tools/sun56034a/run.py","sim56034"],tests["sim56034"],"www3.cs.stonybrook.edu/~cse529/simscript_docs/simuser.pdf")
 for k,rev in zip(wrap,[136235,82400,157878]):
  reg(k,'python',['-B','/tools/sun56034a/run.py',k],tests[k],'esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+str(rev))
def sim(s):
 assert s.endswith('\n') and '"' not in s and '\r' not in s
 return 'MAIN\n'+''.join('WRITE AS "'+line+'", /\n' for line in s[:-1].split('\n'))+'END\n'
wrap['sim56034']=sim
labels['sim56034']=['SIMSCRIPT','II.5 main blocks, integer expressions and WRITE formatting / CPython WASI']
tests['sim56034']=[('MAIN\nDEFINE A AS AN INTEGER VARIABLE\nLET A = 6 * 7\nWRITE A AS "n=", I 3, /\nEND\n','n= 42\n'),('main\nwrite 31-2 as I 2, " ok"\nend','29 ok'),('MAIN\nWRITE AS /, "ABC", /, /\nEND','\nABC\n\n')]
bad['sim56034']='MAIN\nWRITE X AS I 4\nEND'
wrap['toth56034']=tw
labels['toth56034']=['W (Viktor T. Toth)','16-bit subroutines and W basic-library output subset / CPython WASI']
tests['toth56034']=[('_() := puts(1,"abc")','abc'),('double(x) := x+x\n_() := putn(1,double(21))','42'),('_() := {\nputn(1,65535+3)\nputs(1,"!")\n}\n','2!')]
bad['toth56034']='_() := puts(4,"no")'
