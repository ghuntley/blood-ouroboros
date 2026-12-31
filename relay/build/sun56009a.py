from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
labels={'esorn09':['Esorn','Line-addressed accumulator / WASI C'],'spru09':['Sprupine','Binary tree tape / WASI C'],'point09':['Pointstack','Numerical stack and post-test loops / WASI C']}
def delta(n,u='a',v='b'):return u*n+v*(-n)
def choose(seq):return min(seq,key=len)
stores=[51,99,56,88,34,10,112,42,121,64,75,28,6,92]
def init():
 last=0;t=''
 for n in stores:t+=delta(n-last)+'h\n';last=n
 return t
tape=[98,53,49,88,33,110,40,120,10,66,80,125]
prefix='>'.join('+'*i for i in tape)+'<'*(len(tape)-1)+'\n><\n'
def spru(n):
 return choose(('>'*j+'<'*(-j))+delta(n-x,'+','-')+'.'+delta(x-n,'+','-')+('<'*j+'>'*(-j)) for j,x in enumerate(tape))
def esorn(n):
 return choose('I'+'J'*j+delta(n-x)+'i' for j,x in enumerate(stores,1))
point=['!'+'^'*i for i in range(256)]
for _ in range(5):
 for i in range(256):
  point[i]=choose([point[i]]+[point[j]+':'+op+delta(i-x,'^','_') for j in range(65) for op,x in [('*',j*j),('+',j+j)] if abs(i-x)<14])
codes={'point09':[x+'.' for x in point],'esorn09':[esorn(i) for i in range(128)],'spru09':[spru(i) for i in range(128)]}
def table(d,k):
 if k=='point09':d=d.encode().decode('latin1')
 else:assert d.isascii()
 return d.translate(dict(enumerate(codes[k])))
class Link(str):pass
def link(k,s):
 start=dict(esorn09=init(),spru09=prefix,point09='')[k]
 p=Link(start+D.join(table(t,k) for t in s.split(D))+('' if k=='point09' else '\n'))
 p.raw=s;p.k=k;p.start=start
 return p
wrap={k:lambda s,k=k:link(k,s) for k in labels}
def compress(p,safe):
 freq=Counter(p.raw.replace(D,''))
 pairs={c:c for c in alpha}
 tokens=iter(list(safe[11:])+['Z'+a+b for a in safe[:10] for b in safe[:10]])
 for c,_ in freq.most_common():
  if c not in pairs:pairs[c]=table(c,p.k).replace('<','~') if p.k=='spru09' and len(pairs)>42 else next(tokens)
 body=D.join(t.translate(str.maketrans(pairs)) for t in p.raw.split(D))
 return body,[(tok,table(c,p.k)) for c,tok in pairs.items() if tok.isalnum()]
safe='ghijklmnopqrstuvwxyABCDEFGHIJKLMNOPQRSTUVWY'
def craft(p):
 text,pairs=compress(p,safe)
 expr='"'+p.start.replace('<','~').replace('\n','@')+text+'"'
 for tok,cmd in reversed(pairs):
  expr='(string gsub ! '+expr+',"'+tok+'","'+cmd.replace('<','~')+'")'
 for tok,num in [('~',60),('@',10)]:
  expr='(string gsub ! '+expr+',"'+tok+'",(string char ! '+str(num)+'))'
 return 'print ! ('+expr+')\n'
def marte(p):
 from teamluaq import marte as literal
 text=literal(p.raw+'\n')[6:-2]
 rules=','.join('[string.char(%d)]=\'%s\''%(i,c) for i,c in enumerate(codes[p.k]))
 return "print("+literal(p.start+'\n')[6:-2]+"..(string.gsub("+text+",'.',{"+rules+"})))\n"
def lamb(p):
 text,pairs=compress(p,safe.replace('Q','q'))
 expr="source"
 for tok,cmd in reversed(pairs):expr="("+expr+".replaceAll ('"+tok+"', '"+cmd+"'))"
 return "@source = '"+text+"'; @emit = [x: x]; &emit "+expr+"\n"
tests={'esorn09':[('a'*65+'haiIJi','BA'),('a'*48+'faiai','01'),('a'*66+'h\nbh\nbh\nIJJJiIJJiIJi','@AB')],
'spru09':[('><\n'+'+'*65+'.\n-.','A'),('+'*48+'\n-.\n+.+.','12'),('=----='+'+'*65+'/-.+.', 'AB')],
'point09':[('!^^^^^^^^!^^^^^^^^^*.','H'),('!^^^^^^^^:*:^..','A@'),('!^^^^^^^:*:^.[_].','2\0')]}
def register(reg):
 for k,rev in zip(labels,[169749,129356,164882]):
  reg(k,'sun56009a',[k],tests[k],'esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+str(rev))
