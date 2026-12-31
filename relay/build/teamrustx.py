from json import dumps as q
D='__INSERT_TABLE__'
def qr(c):
 return '>'.join('+' if b=='1' else '++-' for b in f'{ord(c):08b}')+'.<'*7+'.'
def nand(c):
 return ''.join('^\\^' if b=='1' else '\\' for b in f'{ord(c):08b}'[::-1])
encoders=dict(qrain=qr,nandypants=nand)
class Generated(str):
 def __new__(cls,s,fn,prefix=''):
  assert s.isascii() and s.count(D)==1
  item=str.__new__(cls,prefix+D.join(''.join(map(fn,part)) for part in s.split(D)))
  item.target=s
  return item
def wlambda(item):
 return '!a=map { !n=_;std:str:join "" $[(std:str:join ">" ~ map { (((n >> (7 - _)) & 1) == 1) {"+"} {"++-"} } 0 => 8),".<.<.<.<.<.<.<." ] } 0 => 128; std:str:join "" ~ map { a.(int[_]) } '+q(item.target)
def grol(item):
 assert '`' not in item.target
 return r'''a:=[];for i:=128{x:="";for j:=8{if ((i>>j)&1)==1 {x+="^\\^"} else {x+="\\"}};a+=[x]};s:=`'''+item.target+'''`;r:="v";for i:=len(s){r+=a[s[i]];if i%32==31 {print(r);r=""}};print(r)'''
wrap=dict(grol=grol,wlambda=wlambda,qrain=lambda s:Generated(s,qr),nandypants=lambda s:Generated(s,nand,'v'))
rows=[
 ('qrain','Qrain',(qr('A'),'A'),('[+.]'+qr('Q'),'Q')),
 ('nandypants','Nandypants',('v'+nand('A'),'A'),('3^03v'+nand('!'),'!')),
]
labels={n:[name,'Ouroboros Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  reg(n,'teamrustx',[n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)
