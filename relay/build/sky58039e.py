# SPDX-License-Identifier: 0BSD
import sky58039d as su
D=su.D
deltas=['-'*(-x)+'+'*x+'#' for x in range(-127,128)]
def table(t):
 s=t.encode('ascii')
 return ''.join(deltas[b-a+127] for a,b in zip(b'\0'+s,s))+'-'*(s[-1] if s else 0)
def emit(t):
 p=su.Program('/'+D.join(table(x) for x in t.split(D))+'\n&\n')
 p.src=t;return p
def translate(x):
 k=8 if x>0 else 10
 return ('i'*k+'O'*abs(x)+'d'*k if x else '')+'O'
lut=[translate(x) for x in range(-127,128)]
def supercode(s):
 return 'i'*35+''.join(lut[b-a+127] for a,b in zip(b'\0'+s,s))+'i'*10+'O'*(s[-1] if s else 0)+'d'*45
left,right=su.table('/'),su.table('\n&\n')+'h'
def incoming(t):
 p=su.Program(left+D.join(supercode(x.encode()) for x in t.src.split(D))+right+'\n')
 p.src=t.src;return p
def host(t):
 a,b=t.src.split(D)
 return ('tp Py as out.py\n'
  "lut [('i'*k+'O'*abs(x)+'d'*k if x else '')+'O' for x in range(-127,128) for k in [8 if x>0 else 10]]\n"
  "encode lambda s: 'i'*35+''.join(lut[b-a+127] for a,b in zip(bytes([0])+s,s))+'i'*10+'O'*(s[-1] if s else 0)+'d'*45\n"
  'left '+repr(a.encode())+'\n'
  'right '+repr(b.encode())+'\n'
  "field b'"+D+"'\n"
  'echo '+repr(left)+'+encode(left)+encode(field)+encode(right)+'+repr(right)+'\n')
hosts={'suichsky39':incoming,'aul':host}
wrap={'newtsky39':emit}
labels={'newtsky39':['Newton','Apple trajectories, mirrors, ASCII output and counters / C WASI']}
cases={'newtsky39':[('/'+'+'*65+'#+#\n&\n','AB'),('/+++-#\n&','\x02'),('/++++\\\n&    #','\x04')]}
negative={'newtsky39':'/Q\n&'}
def register(reg):
 reg('newtsky39','sky58039e',['newtsky39'],cases['newtsky39'],'esolangs.org/w/index.php?title=Newton&oldid=96888')
