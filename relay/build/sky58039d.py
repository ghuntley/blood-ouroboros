# SPDX-License-Identifier: 0BSD
D='__INSERT_TABLE__'
class Program(str):pass
def table(t):
 s=t.encode('ascii')
 lut=['d'*(-x)+'i'*x+'O' for x in range(-127,128)]
 return ''.join(lut[b-a+127] for a,b in zip(b'\0'+s,s))+'d'*(s[-1] if s else 0)
def emit(t):
 p=Program(D.join(table(x) for x in t.split(D))+'h\n')
 p.src=t;return p
def host(t):
 a,b=t.src.split(D)
 return ('tp Py as out.py\n'
  "lut ['d'*(-x)+'i'*x+'O' for x in range(-127,128)]\n"
  "encode lambda s: ''.join(lut[b-a+127] for a,b in zip(bytes([0])+s,s))+'d'*(s[-1] if s else 0)\n"
  "left "+repr(a.encode())+"\n"
  "right "+repr(b.encode())+"\n"
  "field b'"+D+"'\n"
  "echo encode(left)+encode(field)+encode(right)+'h'\n")
hosts={'aul':host}
wrap={'suichsky39':emit}
labels={'suichsky39':['Suich','Cyclic row counters with diagonal control flow and Unicode output / C WASI']}
cases={'suichsky39':[('iiOddOh','\x02\0'),('diOh','\0'),('i O  \n i h ','\x01'),('i'*233+'Oh','é')]}
negative={'suichsky39':'dh$'}
def register(reg):
 reg('suichsky39','sky58039d',['suichsky39'],cases['suichsky39'],'esolangs.org/w/index.php?title=Suich&oldid=198727')
