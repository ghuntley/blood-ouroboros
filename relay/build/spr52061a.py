import json,re,collections,string
import ivy50648a as t
import arc49761a as old
D=old.D
A=old.ABC
def mp(s):return s.translate({i:'M 0x%02X OUT '%i for i in range(128)})
def panic(s):
 y=Src('VER 0x2 MATRIX 0x0 '+D.join(map(mp,s.split(D)))+'END\n');y.parent=s;return y
def bonar(s):
 assert s.parent.isascii()
 raw=repr(s.parent)
 return "howdy})]'VER 0x2 MATRIX 0x0 ' yang ''.pipeline})]'M 0x%02X OUT ' perc ord})]c[({ gamming c shitpost "+raw+"[({ yang 'END'[({"
def graph(s):
 return 'exit halt\nnode halt: Exit\nnode x: Constant<'+json.dumps(s)+'>\nnode msg: Output\nnode mix: Mix\nnode n: Constant<0>\nedge: 0 x -> 0 msg\nedge: 0 n -> 0 mix\nedge: 0 msg -> 1 mix\nedge: 0 mix -> 0 halt\n'
def lu(s):return s.translate({i:'+ , '+str(i)+' ' for i in range(128)})
def smell(s):return t2.emit(s).rstrip()+'0'
import ivy50648b as t2
class Src(str):pass
def lublin(s):
 assert s.endswith('0')
 v=Src('* 0 '+D.join(map(lu,s[:-1].split(D)))+'0\n');v.parent=s[:-1];return v
def torch(s):
 q=t.emit(s.parent+'\n').replace('    print(x)','    print("* 0 " + x + "0")')
 l=q.splitlines()
 for j in range(19,len(l)-1):
  a,b=l[j].rsplit(' "',1);l[j]=a+' "'+lu(b[:-2])+'")'
 return '\n'.join(l)+'\n'
def ht(s,z=1):
 return ''.join('<-'+str(ord(c))+('->stdio' if i%2==z else '->nop') for i,c in enumerate(s))
def hatter(s):
 a,b=s.split(D);assert len(a)%2==1
 return 'hat main: in @->nop'+ht(a,0)+D+ht(b)
def unsee(s):
 l,r=s.split(D);body='"'+D+'"'
 def repl(t,k,v):return '(replace '+t+' "'+k+'" "'+v+'")'
 for c,k in zip(A,'GHIJKLMNOPQRSTUVW'):body=repl(body,c,k)
 for c,k in zip(A,'GHIJKLMNOPQRSTUVW'):body=repl(body,k,ht("'"+c))
 def compressed(t):
  initial=t
  seq=collections.Counter(re.findall(r'<-\d+->(?:stdio|nop)<-\d+->(?:nop|stdio)',t))
  keys=list(zip(string.ascii_uppercase,[k for k,v in seq.most_common(26)]))
  for k,p in keys:t=t.replace(p,k)
  fixed=[('~','->stdio<-'),('%','->nop'),('!','<-')]
  for k,p in fixed:t=t.replace(p,k)
  x='"'+t+'"'
  for k,p in fixed+keys:x=repl(x,k,p)
  return x
 return '(print (concat '+compressed(l)+' (concat '+body+' '+compressed(r)+')))'
def how(s):return s.translate({i:'o'+chr(i) for i in range(128)})
def learn(s):
 assert not set('ioq')&set(s)
 return D.join(map(how,s.split(D)))
def move(c):
 return 'z'+'<'.join('i' if b=='1' else '' for b in bin(ord(c))[2:])+'a'
def chunks(s):
 return re.findall(r'(?:o\d)+oBo\^oO|o.',s)
def func(t):
 return ';%04d'%(int(t[1:-6:2]) if t.endswith('oBo^oO') else 500+ord(t[1]))
def drol(s):
 parts=s.split(D);ts=[chunks(p) for p in parts]
 tokens=set(sum(ts,[]))
 for c in A:tokens.update(chunks(how(old.dyn(c,'tham'))))
 init=''
 for k in sorted(tokens):
  body=''.join(map(move,k))
  init+=':%04d'%len(body)+func(k)[1:]+body
 return init+D.join(''.join(map(func,z)) for z in ts)+'x'
def dc(c):return ''.join(map(func,chunks(how(old.dyn(c,'tham')))))
def overload(s):
 def raw(t):return ''.join("'"+c+'!' for c in t)
 p=s.index(';');head,s=s[:p],s[p:]
 init="'G[]"+''.join("'"+old.mapping(c)+'['+raw(dc(c))+']' for c in A)
 common=[k for k,v in collections.Counter(re.findall(r';\d{4}',s)).most_common()]
 keys=dict(zip(common,'rstuvwxyz0123456789ABCDEF+():;'))
 init+=''.join("'"+v+'['+raw(k)+']' for k,v in keys.items())
 def code(t):return ''.join(keys.get(k,raw(k)) for k in re.findall(';....|.',t))
 headkeys=dict(zip(map(move,'o0123456789B^O='),'rstuvwxyz0123456789'))
 hinit=''.join("'"+v+'['+raw(k)+']' for k,v in headkeys.items())
 hcode=''.join(headkeys.get(z,raw(z)) for z in re.findall('z[i<]+a|.',head))
 return hinit+hcode+init+D.join(map(code,s.split(D)))
wrap=dict(bonar61=bonar,mpanic61=panic,graphene61=graph,lublin61=lublin,hatter61=hatter,drol61=drol,learn61=learn)
prior=dict(torchivy=torch,smellivy=smell,overload61=overload,unseemly=unsee)
chains={5:'ditch bonar61 mpanic61 blisp',7:'torchivy lublin61 smellivy',12:'overload61 drol61 learn61 tham',13:'unseemly hatter61 contineq',2:'nabd graphene61 backtick'}
def dyn(d,k):
 if k in ('bonar61','graphene61'):return d
 f={'mpanic61':mp,'lublin61':lambda c:lu(t.table(c,'smellivy')),'hatter61':lambda c:ht("'"+c),'drol61':dc,'learn61':lambda c:how(old.dyn(c,'tham'))}[k]
 return d.translate({ord(c):f(c) for c in A})
def sample(op,x,y):
 return graph('x').replace('node x: Constant<"x">','node a: Constant<'+x+'>\nnode b: Constant<'+y+'>\nnode x: '+op+'\nedge: 0 a -> 0 x\nedge: 0 b -> 1 x')
def mem(x):return 'VER 0x2 MATRIX 0x0 '+x+' END'
def hat(x):return 'hat main: in '+x
info={
 'bonar61':('Bonar--',80961,'Keyword translation, arithmetic, variables and generator expressions'),
 'mpanic61':('MemPanic',205805,'Version 2 byte accumulator and stack'),
 'graphene61':('Graphene',123698,'Acyclic typed expressions with Mix and Output nodes'),
 'lublin61':('Lublin',208188,'Arithmetic, prefix expressions, conditional recursion'),
 'hatter61':('Hatter',196543,'Main movement streams, argument stacks and standard hats'),
 'drol61':('DROL',85789,'Two registers, shifts, arithmetic and subroutines'),
 'learn61':('How to learn this language',204103,'Output, restart and empty input following the HTML implementation')}
labels={k:[n,f+' / CPython WASI'] for k,(n,v,f) in info.items()}
tests={
 'bonar61':[('x bonar 7\nhowdy})]x * 6[({','42\n'),("howdy})]dong})]'hello'[({[({",'5\n'),("howdy})]'-'.pipeline})]'%d' perc ord})]c[({ gamming c shitpost 'AB'[({[({",'65-66\n')],
 'mpanic61':[(mem('M 0x41 PUSH ++ OUT POP OUT'),'BA'),(mem('M 0xFF ++ + 0x42 OUT'),'B'),(mem('M 0x63 -- - 0x1 OUT'),'a')],
 'graphene61':[(sample('Product','6','7'),'42'),(sample('Sum','8','3'),'11'),(sample('Concat','"cat"','"nap"'),'catnap')],
 'lublin61':[('* 6 7','42'),('? n * n n r 5','25'),('+ , 65 / 9 0','A65')],
 'hatter61':[(hat('@->nop<-64->succ->stdio'),'A'),(hat('@->nop<-67->pred->stdio'),'B'),(hat('@->nop<-68->stdio<-33->nop'),'D!')],
 'drol61':[('iiikkkksop','74'),('iiiilo','16'),(':00040001iiio;0001;0001','36')],
 'learn61':[('oAoB','AB'),('oXqoY','XXY'),('oAqoBqoC','AABABC')]}
bad=dict(bonar61='howdy})]missing[({',mpanic61=mem('POP'),graphene61='exit x\nnode x: Exit',lublin61='+ 5',hatter61=hat('@->nop->stdio'),drol61=';1234',learn61='o')
bad['hatter61']=hat('@->nop<-@')
def register(reg):
 from urllib.parse import quote
 for k,(n,v,_) in info.items():reg(k,'python',['-B','/tools/spr52061a.py',k],tests[k],'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(v))
