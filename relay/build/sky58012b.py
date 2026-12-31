# SPDX-License-Identifier: MIT
import collections
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def instr(a,cmd):return f'{a}x^2{-a*cmd:+}x+0,'
def put(a):return instr(a,-19)+instr(1,18)
rules={n:put(n) for n in range(1,256)}
def dyn(d,k):return d.translate(rules)
class Program(str):pass
def emit(s):
 raw=s.encode().decode('latin-1')
 assert '\0' not in raw
 v=Program(D.join(dyn(x,None) for x in raw.split(D))+'\n')
 v.raw=raw;return v
def host(s):
 letters='ghijklmnopqrstuvwyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(letters)+['_'+x+y for x in letters for y in letters]
 ids={}
 chars=collections.Counter(s.raw.replace(D,''))
 for c in sorted(set(alpha)|set(chars),key=lambda c:(-chars[c],c)):
  ids[c]=pool.pop(0)
 text=D.join(x.translate(str.maketrans(ids)) for x in s.raw.split(D))
 pairs=[(c,ids[c]) for c in alpha]
 pairs.extend((ids[c],rules[ord(c)]) for c in sorted(ids,key=lambda c:(-len(ids[c]),chars[c])))
 return "v = '"+text+"';print v"+''.join(".replace('"+a+"','"+b+"')" for a,b in pairs)+";\n"
wrap={'segreq12':emit}
bridges={'jpx':host}
labels={'segreq12':['Segreq','14:00 schedule, polynomial VM and cell stack / C WASI']}
def example(a,b,op):
 return instr(a,-19)+instr(1,-13)+instr(b,-19)+instr(1,op)+instr(1,18)
def register(reg):
 reg('segreq12','sky58012b',[],[(example(7,35,-10),'*'),(example(3,68,11),'A'),(example(5,13,3),'A'),(emit('Hi!'),'Hi!')],'esolangs.org/w/index.php?oldid=183871')
