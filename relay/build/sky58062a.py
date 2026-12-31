from collections import Counter
import json, sun56000c as la,arc53800d as st
D=st.D
A=st.abc
def tape(letters,center,inc,left,right,out):
 def move(i,j):return left*(i-j)+right*(j-i)
 head=''.join(inc*ord(c)+right for c in letters)+move(len(letters),center)
 def say(t):
  i=center;outp=[]
  for c in t:
   j=letters.index(c);outp.append(move(i,j)+out);i=j
  return ''.join(outp)+move(i,center)
 return head,say
nohead,nsay=tape('(+*-',1,'i','l','r','o')
dothead,dsay=tape('^01.\n',2,'.:',' .','. ','::')
def nitem(c):return nsay(la.enc(c))
def ditem(c):return dsay(st.enc(c))
def code(s,head,fn,tail):
 raw=s.raw
 x=st.Program(head+D.join(item.translate({ord(c):fn(c) for c in set(item)}) for item in raw.split(D))+tail)
 x.raw=raw;return x
def noc(s):return code(s,nohead,nitem,'')
def dots(s):return code(s,dothead+dsay(st.prefix),ditem,dsay(st.suffix)+'\n')
def liyad(s):
 raw=s.raw
 chars=A+''.join(c for c,_ in Counter(raw.replace(D,'')).most_common() if c not in A)
 keys=[x for x in 'ghjkmptuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ ,./;<>[]={}^|%&' if x not in 'idclrnfsbo']
 marks=iter(keys+['~'+k for k in keys]+[':'+k for k in keys])
 codes={k:k for k in A if k not in 'idclrnfsbo'}
 codes.update({k:next(marks) for k in chars if k not in codes})
 data=D.join(t.translate(str.maketrans(codes)) for t in raw.split(D))
 out=json.dumps(data)
 def repl(x,k,v):return '($replace-all '+x+' "'+k+'" "'+v+'")'
 for c in A:
  if c!=codes[c]:out=repl(out,c,codes[c])
 for k in reversed(chars):out=repl(out,codes[k],nitem(k))
 return '($concat "'+nohead+'" '+out+')\n'
def escript(s):
 q=lambda x:"'"+x+"'"
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 marks=iter(list(keys)+['~'+k for k in keys]+['?'+k for k in keys]+['!'+k for k in keys])
 chars=A+''.join(c for c,_ in Counter(s.raw.replace(D,'')).most_common() if c not in A)
 codes={c:c if c in A else next(marks) for c in chars}
 data=D.join(t.translate(str.maketrans(codes)) for t in s.raw.split(D))
 prog=q(data)+''.join('.split('+q(codes[c])+').join('+q(ditem(c))+')' for c in reversed(chars))
 return 'log('+q(dothead+dsay(st.prefix))+'+'+prog+'+'+q(dsay(st.suffix))+');\n'
wrap={'noc62':noc,'dot362':dots}
host={'liyad':liyad,'escript':escript}
def table(d,k):
 fn={'noc62':nitem,'dot362':ditem}[k]
 return d.translate({ord(c):fn(c) for c in A})
labels={'noc62':['NoComment','Byte stack, wrapping tape and relative skips / C WASI'],'dot362':['...','Two-symbol cell action interpreter / C WASI']}
tests={'noc62':[('i'*65+'nrfio','B'),('iinosiio','\2\2'),('iinciiidbo','\0')],'dot362':[('.:'*68+':.::','C'),('.:'*32+'. '+'.:'*66+':: .::','B '),('.:'*65+'....::','A')]}
bad={'noc62':'f','dot362':'  '}
def register(reg):
 for k,id in zip(wrap,[103548,200692]):
  reg(k,'sky58062a',[k],tests[k],'esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+str(id))
