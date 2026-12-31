from teamrustp import Generated,encoders,D
from functools import lru_cache
from json import dumps as q
def put(c):return 'CALL IO.WRITEBYTE(B,'+','.join('1' if ord(c)&(1<<j) else '2' for j in range(7))+')\n'
def sub(k,i):
 name=k+str(i)
 return 'SUBROUTINE '+name+'()\nLET B>1\n'+''.join(map(put,{'O':'OUT ','I':'INC '}[k]+str(i)+'\n'))+'END '+name+'\n'
head='USE IO\n'+''.join(sub(k,i) for k in 'IO' for i in range(128))+'PROGRAM P\n'+''.join(('CALL I'+str(i)+'()\n')*i for i in range(128))
tail='END P\n'
@lru_cache(None)
def emit(c):return 'CALL O'+str(ord(c))+'()\n'
def dgol(s):
 from teamrustat import header
 assert s.startswith(header)
 return Generated(s.target,emit,head,tail)
def lil(item):
 def part(k,word):
  return '''("" fuse each i in range 128 ("SUBROUTINE '''+k+'''%i()\nLET B>1\n" format i),("" fuse each c in "'''+word+''' %i\n" format i "CALL IO.WRITEBYTE(B,",("," fuse each j in range 7 "%i" format 2-2%floor ("%a" parse c)/2^j end),")\n" end),("END '''+k+'''%i\n" format i) end)'''
 return '"USE IO\n",'+part('I','INC')+','+part('O','OUT')+''',"PROGRAM P\n",("" fuse each i in range 128 "" fuse i take list "CALL I%i()\n" format i end),("" fuse each c in '''+q(item.target)+''' "CALL O%i()\n" format "%a" parse c end),"END P\n"'''
wrap={'dgol':dgol,'lil':lil}
encoders['dgol']=emit
labels={'dgol':['DGOL','qpliu Go']}
def register(reg):
 reg('dgol','teamrustay',['dgol'],[('USE IO\nPROGRAM A\nLET B>1\n'+put('A')+'END A\n','A'),('USE IO\nSUBROUTINE F(X,Y)\nLET X>Y\nEND F\nPROGRAM A\nCALL F(B,1)\nIF B>1\n'+put('C')+'ENDIF\nEND A\n','C')],'github.com/qpliu/esolang/tree/master/DGOL')
