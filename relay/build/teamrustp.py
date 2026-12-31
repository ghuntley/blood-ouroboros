from json import dumps as q
D='__INSERT_TABLE__'
def nyb(c):return f'{ord(c):02X}'
def suf(c):
 return ''.join('>'*(i+1)+'<' for i in range(8) if (ord(c)+1)&(1<<i))+'.!'
prefix=''.join(('>'*(i+1)+'!')*(1<<i) for i in range(8))
encoders=dict(nybbleist=nyb,suffolk=suf)
class Generated(str):
 def __new__(cls,s,fn,head='',tail=''):
  assert s.isascii() and s.count(D)==1
  item=str.__new__(cls,head+D.join(''.join(map(fn,part)) for part in s.split(D))+tail)
  item.target=s
  return item
def squirrel(item):
 return 'local s=@"'+item.target.replace('"','""')+'";local h="0123456789ABCDEF";local out="!";foreach(c in s){local i=c/16; local j=c%16;out+=h.slice(i,i+1)+h.slice(j,j+1);if(out.len()>=1024){print(out);out="";}}print(out);'
def awk(item):
 return '''BEGIN{s='''+compact_literal(item.target)+''';p="";for(i=0;i<8;i++){p=p ">";for(j=0;j<2^i;j++)printf "%s!",p}for(i=0;i<128;i++){p="";v="";for(j=0;j<8;j++){p=p ">";if(int((i+1)/2^j)%2)v=v p "<"}a[sprintf("%c",i)]=v ".!"}m=length(s);for(k=1;k<=m;k+=8192){n=split(substr(s,k,8192),b,"");for(i=1;i+31<=n;i+=32)printf "%s",a[b[i+0]] a[b[i+1]] a[b[i+2]] a[b[i+3]] a[b[i+4]] a[b[i+5]] a[b[i+6]] a[b[i+7]] a[b[i+8]] a[b[i+9]] a[b[i+10]] a[b[i+11]] a[b[i+12]] a[b[i+13]] a[b[i+14]] a[b[i+15]] a[b[i+16]] a[b[i+17]] a[b[i+18]] a[b[i+19]] a[b[i+20]] a[b[i+21]] a[b[i+22]] a[b[i+23]] a[b[i+24]] a[b[i+25]] a[b[i+26]] a[b[i+27]] a[b[i+28]] a[b[i+29]] a[b[i+30]] a[b[i+31]];for(;i<=n;i++)printf "%s",a[b[i]]}printf ","}'''
wrap=dict(squirrel=squirrel,awk=awk,nybbleist=lambda s:Generated(s,nyb,'!'),suffolk=lambda s:Generated(s,suf,prefix,','))
rows=[
 ('nybbleist','Nybbleist',('+X4+Y1!XY','A'),('[!42]1#1','BB')),
 ('suffolk','Suffolk',('!'*66+'<.,','A'),(('>!'*17)+('><'*3)+'.,','2')),
]
labels={n:[name,'Ouroboros Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  reg(n,'teamrustp',[n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)

def compact_literal(t):
 import re
 # Build powers of two once in the guest to avoid nesting very long escape sequences.
 pieces=re.split(r'(\\{4,})',t)
 if len(pieces)==1:return q(t)
 n=max(map(len,pieces[1::2])).bit_length()
 setup='bs0=sprintf("%c",92);'+''.join(f'bs{i}=bs{i-1} bs{i-1};' for i in range(1,n))
 parts=[]
 for i,p in enumerate(pieces):
  if i%2:
   parts.extend('bs'+str(j) for j in range(n) if len(p)&(1<<j))
  elif p:parts.append(q(p))
 return '"";'+setup+'s='+' '.join(parts)
