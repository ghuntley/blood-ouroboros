D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Program(str):pass
def literal(n):
 return '11-'+'1-'*n+'11-/-'
def token(n):
 # k=52. Form a signed multiple from zero, then subtract 1 repeatedly.
 q,r=divmod(n,52)
 a='11-'+'v-'*q+'1-'*r+'11-/-'
 hi='v' if q==0 else '11-'+'v-'*q+'v/-'
 return min(a,hi+'1-'*(52-r),key=len)+'}'
table={i:token(i) for i in range(256)}
start=literal(52)+'^'
def emit(t):return t.encode().decode('latin1').translate(table)
def pig(s):
 t=Program(start+D.join(map(emit,s.split(D))));t.raw=s;return t
def dyn(d,k):return emit(d)
def asm(data,code):
 return '.data\n'+data+'\n.text\n.globl _start\n_start:\n'+code+'\nr0=#0\nr6=#93\ntrap0(#1)\n'
def quote(t):return '.ascii "'+''.join(chr(c) if 32<=c<=126 and chr(c) not in '"\\`' else '\\'+format(c,'03o') for c in t.encode())+'"'
def write(k,n):return 'r0=#1\nr1=##'+k+'\nr2=#'+str(n)+'\nr6=#64\ntrap0(#1)'
def hexasm(t):
 s=t.raw
 assert '\0' not in s
 data=['init:',quote(start),'body:',quote(s),'.byte 0','dispatch:']
 for i in range(max(s.encode()+alpha.encode())+1):
  if i not in s.encode()+alpha.encode():data.append('.space 128');continue
  seq=table[i];assert len(seq)<128
  data.extend(['.byte '+str(len(seq)),quote(seq),'.space '+str(127-len(seq))])
 code=write('init',len(start))+'''
r4=##body
r8=##dispatch
again:
r5=memub(r4++#1)
p0=cmp.eq(r5,#0)
if(p0) jump done
r5=asl(r5,#7)
r1=add(r8,r5)
r2=memub(r1++#1)
r0=#1
trap0(#1)
jump again
done:'''
 return asm('\n'.join(data),code)
labels={'hex501':['Qualcomm Hexagon','Scalar assembly and Linux output subset / WASI C'],'pig501':['MiniPig','Subtraction machine, two stacks, register, flags / CPython WASI']}
wrap={'hex501':hexasm,'pig501':pig}
bridges={}
bad={'hex501':asm('.byte 0','bad'),'pig501':'-'}
def register(reg):
 reg('hex501','sun56001b',[],[
 (asm('msg:\n'+quote('Yes'),'r0=#1\nr1=##msg\nr2=#1\nr2=add(r2,#2)\nr6=#64\ntrap0(#1)'),'Yes'),
 (asm('foo:\n.byte 1\n'+quote('ab'),'r1=##foo\nr2=memub(r1++#1)\nr0=#1\nr6=#64\ntrap0(#1)'),'a'),
 (asm('s:\n'+quote('x'),'r3=#5\np0=cmp.eq(r3,#5)\nif(p0) jump ok\n'+write('s',1)+'\nok:\n'+write('s',1)),'x')],'github.com/torvalds/linux/blob/v6.9/arch/hexagon/kernel/traps.c')
 reg('pig501','python',['-B','/tools/sun56001b_pig.py'],[('11-1-]','-1'),('1^;vv-]','0'),('1>1*1]','1'),(literal(65)+'}','A')],'esolangs.org/w/index.php?oldid=73601')
