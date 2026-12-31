# SPDX-License-Identifier: 0BSD
import json
start='First! or second?;'
stop='Nothing Else....;'
def emit(t):
 import spr52055g as bi
 a,b=t.split(bi.D)
 def q(s):return "'"+s[:-1]+"'"+'+chr(8215)'
 lut=','.join(str(ord(c))+':'+q(bi.dynamic(c)) for c in '0123456789abcdefX')
 return start+"Why? Does this page has no another one? Why?;m={"+lut+"};print("+q(a)+"+''.join(m[ord(c)*one] for c in '"+bi.D+"')+"+q(b)+",end='');"+stop+'\n'
wrap={'usermade55':emit}
labels={'usermade55':['User made (finalized)','Numeric declarations, labels, jumps and Python builtin expressions / CPython WASI']}
negative='Never mind... No another absent;'
def register(reg):reg('usermade55','python',['-B','/tools/spr52055f/main.py'],[(start+'Why? Does this page has no another user? Why?;Never mind... No another user;'+stop,'1'),('a = 7 * 6; print(a,end="");','42'),('print("".join(chr(ord(c)+1) for c in "abc"),end="");','bcd'),('q=1;Fling to 0 unless q is 0;print(0);Label;print(3);','3\n')],'esolangs.org/wiki/User_made_(finalized)')
