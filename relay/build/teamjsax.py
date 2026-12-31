import json
from functools import lru_cache
from teamjsw import packed,lit
D='__INSERT_TABLE__'
@lru_cache(maxsize=128)
def emit(c):return ''.join('1'+b for b in f'{ord(c):08b}'[::-1])
def addr(x):return ''.join('1'+b for b in bin(x+1)[3:][::-1])+'0'
def inst(test,op0,a,op1,b):return addr(test)+op0+addr(a)+op1+addr(b)
def jump(x):return inst(0,'00',0,'00',x)
def asm():
 # Increment the write instruction's encoded address before each emitted bit.
 count=26
 base=6144
 writer=0
 handlers=[0]*count
 for _ in range(30):
  sel='';tail=''
  for i in range(count):
   digit=writer+7+2*i
   sel+=inst(digit,'00',handlers[i],'01',digit)
  start=[]
  for i in range(count):
   digit=writer+7+2*i
   start.append(len(sel)+len(tail))
   tail+=inst(digit-1,'01',digit-1,'01',digit)+jump(writer)
  if writer==len(sel+tail) and start==handlers:break
  writer=len(sel+tail);handlers=start
 else:raise ValueError
 program=sel+tail+inst(0,'00',0,'11',base-1)
 assert len(program)+70<base and program[0]=='1'
 return program.ljust(base,'0')
head=asm()
class Program(str):pass
def btrance(s):
 assert s.isascii()
 x=Program(head+D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def elo(item):
 s=item.target
 chars=set(s.replace(D,'')+'0123456789Xabcdef')
 a,b,t=[c for c in 'QYZ^~@%#!=z?' if c not in chars][:3]
 x=packed(t+s,'elo')
 for c,v in [('0',a),('1',b)]+[(c,emit(c)) for c in sorted(chars-set('01'))]+[(a,emit('0')),(b,emit('1')),(t,head)]:
  x='replaceAll('+x+','+lit(c,'elo')+','+lit(v,'elo')+')'
 return x
def plain(n):
 # Direct output, no counter. Conditional arm zero stays active.
 def write(a):return inst(0,'11',a,'00',0)
 return ''.join(write(1)+write(int(b)) for b in f'{n:08b}'[::-1])+write(0)
def toggled():
 # The first instruction emits a continuation bit. Flip a fresh cell, emit
 # its value, then halt by emitting a zero continuation bit.
 return ''.join(inst(0,op,a,'00',0) for op,a in [('11',1),('01',512),('11',512),('11',0)])
wrap={'btrance':btrance}
rows=[('btrance','Bitwise Trance','Bitwise Trance / Rust','esolangs.org/wiki/Bitwise_Trance',(plain(65),'A'),(toggled(),'\x01'),'1'*62)]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'btrancefast',[],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
