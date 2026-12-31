D='__INSERT_TABLE__'
def bias(s,n):
 return D.join(t.translate({i:i+n for i in range(128)}) for t in s.split(D))
def what(s):
 return 'IN\nSWAP 1\nSET LOOP\nIN\nIF 0\nJUMP END\nOUT\nJUMP LOOP\nSET END\nREAD 1\nOUT\nGO\n\n'+s[-1]+s[:-1]
def logig(s):return '0(:,0)\n\n'+bias(s,1)
def app(f,*args):
 for a in args:f=(f,a)
 return f
I=app('*','/','/')
def abstract(x,t):
 if x==t:return I
 if x not in str(t):return app('/',t)
 f,y=t
 if y==x and x not in str(f):return f
 return app('*',abstract(x,f),abstract(x,y))
def lam(vars,t):
 for x in reversed(vars):t=abstract(x,t)
 return t
def code(t):
 return t if isinstance(t,str) else chr(96)+code(t[0])+code(t[1])
def succ(t):return lam('fz',app('f',app(t,'f','z')))
def num(n):
 t='z'
 for i in range(n):t=app('f',t)
 return lam('fz',t)
def once(expr):return code(app('|',app(',','/'),lam('x',app('.',expr))))
def repeat(expr):
 done=app('_',I)
 act=app('|',app('.',expr),app('/',app('r','r')))
 f=lam('r',app('|',app(',','/'),lam('x',app('x',app('/',act),done))))
 return code(app(f,f))
def normal(s):return repeat(succ('x'))+'\n\n'+bias(s,-1)+'\0'
def dath(s):
 return '2C E0 10 1F F0 10 39 3E F0 12 91 7C 10 10 33 00\n\n'+bias(s,2)
def ogel(s):
 # Read, retain a copy, compute floor(value/125) and jump past the output arm on the terminator.
 return 'BsWWKsKsGYWsKsYsKsRsWWWKsWGsKsRGsGsKsRsYsRsKsRsYsWBsKsKsKsKsWWRsWWWWWG\n\n'+bias(s,-1)+'}'
def golf(s):return '>~.~.\n\n'+bias(s,-1)
wrap={'what25':what,'logig25':logig,'normcalc25':normal,'golfn25':golf,'dath25':dath,'ogel25':ogel}
def encode(d,n):return bias(d,dict(what25=0,logig25=0,normcalc25=-1,dath25=1,ogel25=-1,golfn25=0)[n])
labels={'what25':['WHAT','Label jumps, tape swaps and buffered output / CPython WASI'],'logig25':['Logig','NAND gate and signed displacement tapes / CPython WASI'],'normcalc25':['Normalcalc','Lazy SK calculus and byte I/O monads / CPython WASI'],'dath25':['Dathanna','Color-pair stack and branch machine / CPython WASI'],'ogel25':['OGEL','Single processor color stack arena / CPython WASI'],'golfn25':['GolferNightmare','Cyclic tape and IO toggle / CPython WASI']}
refs=['WHAT&oldid=147491','Logig&oldid=133621','Normalcalc&oldid=169028','Dathanna&oldid=104373','OGEL&oldid=172907','GolferNightmare&oldid=203973']
def register(reg):
 for n,r in zip(labels,refs):reg(n,'python',['-B','/tools/sky58025a/run.py',n],tests[n],'esolangs.org/w/index.php?title='+r)
tests={
 'what25':[('IN\nSWAP 2\nIN\nOUT\nREAD 2\nOUT\nGO\n\nXY','YX'),('IN\nIF 0\nIN\nOUT\nGO\n\n\0Q','Q'),(what('ABC'),'ABC')],
 'logig25':[('$:$','10'),('0&:,\n\nA','B'),('0}0{$}$\n\nAB','6566'),(logig('A!'),'A!')],
 'normcalc25':[(once(succ('x'))+'\n\nA','B'),(once(lam('fz',app('x','f',app('x','f','z'))))+'\n\n!','B'),(normal('HK'),'HK'),(code(app('.',num(6))),'\6')],
 'dath25':[('16 17 92 79 00','42'),('17 41 90 79 00','14'),('15 E3 F3 12 91 79 00','3'),(dath('Z1'),'Z1')],
 'ogel25':[('KsRKsKsRRsGsWWWB sKsKsWWWWWG'.replace(' ',''),'42'),('KsYYsWWKsYsWWWWBsKsKsWWWWWG'.replace('WWWWB','WWWB'),'28'),(ogel('ABD'),'ABD')],
 'golfn25':[('>~.~.\n\nAB','BC'),('~.~..>\n\nA','AA'),('>.~.\n\n','\1')]}
bad={'what25':'JUMP nowhere','logig25':'(0','normcalc25':chr(96)+'/', 'dath25':'91','ogel25':'Y','golfn25':'/'}
