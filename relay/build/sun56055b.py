# SPDX-License-Identifier: 0BSD
import string
D='__INSERT_TABLE__'
class Program(str):pass
abc='0123456789abcdefX'
def dyn(d):
 return 'I>>\nN>>\nS>>\nQ>>\n_'+ ('>>\nZ>>\nI>>\nN>>\nS>>\nQ>>\n_').join(d)+'>>\nZ>>\n' if d else ''
def emit(s):
 alphabet=abc+''.join(sorted(set(s.replace(D,''))-set(abc),key=lambda c:(-s.count(c),c)))
 codes=dict(zip(alphabet,string.ascii_letters+string.digits+'_'))
 for c in abc:codes[c]=c
 avail=(c for c in string.ascii_letters+'_' if c not in abc+'DGYK')
 for c in alphabet[len(abc):]:codes[c]=next(avail,'?')
 power=['p'+str(i) for i in range(7)]
 defs=['p0=-~(C%C)']+[f'p{i}=p{i-1}+p{i-1}' for i in range(1,7)]
 ids={c:'_'+(k if k!='?' else 'v'+str(ord(c))) for c,k in codes.items()}
 for c in alphabet:defs.append(ids[c]+'='+'+'.join(power[i] for i in range(7) if ord(c)>>i&1))
 for k,c in zip('INSQZ','INS \n'):defs.append(k+'='+ids[c])
 prefix='\n'.join(defs)+'\n'
 p=Program(prefix+D.join(''.join(ids[c]+'>>\n' for c in x) for x in s.split(D)))
 p.defs=defs;p.ids=ids;p.src=s
 return p
def bridge(p):
 lines=['define i=0','define n=0','define c$=""']+['PRINT "'+v+'"' for v in p.defs]
 def loop(i,raw,before,after):
  v=f'data{i}$'
  lines.extend(['define '+v+'="'+raw+'"','LET i=0','length n,'+v,'do','CUT i,1,c$,'+v]+before+['PRINT c$']+after+['+1 i','LOOP i<n'])
 a,b=p.src.split(D)
 for i,t in enumerate((a,b)):
  if i:loop(99999,D,['PRINT "'+c+ '>>"' for c in 'INSQ']+['PRINT "_"\\'],['PRINT ">>"','PRINT "Z>>"'])
  batch=''
  for c in [*t,None]:
   if c and len(p.ids[c])==2:batch+=p.ids[c][1];continue
   if batch:loop(len(lines),batch,['PRINT "_"\\'],['PRINT ">>"']);batch=''
   if c:lines.append('PRINT "'+p.ids[c]+'>>"')
 lines.insert(0,lines.pop(next(i for i,t in enumerate(lines) if D in t)))
 return '\n'.join(lines+['end',''])
wrap={'coin55':emit}
labels={'coin55':['Coin','Lazy coin expressions, assignments and ASCII/integer output / C WASI']}
negative='a=b+C\n'
def register(reg):reg('coin55','sun56055b',[],[('x=C%C\nx>\n','0'),('d=-~(C%C)\nb=d+d\nc=b+b\na=c*c*c+d\na>>\n','A'),('f=-~(C%C)\ng=f+f+f\nh=g*g\nh>\n','9')],'esolangs.org/wiki/Coin')
