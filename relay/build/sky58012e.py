# SPDX-License-Identifier: MIT
import sky58012a as machine
from collections import Counter
import json
D=machine.D
# Start with @. Store r and b in neighboring registers and always
# return to r between groups of seven queue writes.
pre='>*'*6+'<<'*31+'^'+'>*'+'<<'*8+'j\\'+'>*'*6+'<<'*14+'/'
end='<<'*39+'^'+'<<'*13+'^'
def write(bits):
 p='r';v=''
 for bit in bits:
  if bit!=p:v+='/' if bit=='r' else '\\'
  v+='^';p=bit
 return v+('/' if p=='b' else '')
rules={n:write(bits) for n,bits in machine.rules.items()}
def dyn(d,k):return d.translate(rules)
class Program(str):pass
def emit(s):
 assert s.startswith('@') and s.endswith('$\n')
 v=Program(pre+D.join(dyn(x,None) for x in s.raw.split(D))+end+'\n')
 v.raw=s.raw;return v
def host(s):
 letters='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(letters)+['_'+x+y for x in letters for y in letters]
 ids={c:c for c in machine.alpha}
 counts=Counter(s.raw.replace(D,''))
 for c,_ in counts.most_common():
  if c not in ids:ids[c]=pool.pop(0)
 text=D.join(x.translate(str.maketrans(ids)) for x in s.raw.split(D))
 pairs=[(ids[c],rules[ord(c)]) for c in sorted(ids,key=lambda c:(-len(ids[c]),counts[c]))]
 return '打印('+json.dumps(pre)+'+'+json.dumps(text)+''.join('.替换("'+a+'",'+json.dumps(b)+')' for a,b in pairs)+'+'+json.dumps(end)+')\n'
wrap={'jj12':emit}
bridges={'zhongyu':host}
labels={'jj12':['›*&«&^Jj','Register allocation, adjacent subtraction and loops / C WASI']}
def register(reg):
 reg('jj12','sky58012e',[],[('>*>*>*<<>*>*<<^','4'),('j\\'+'>*'*5+'/&&^','>'),('>*'*5+'[<<]^','\0'),(emit(machine.emit('AB')),machine.emit('AB'))],'esolangs.org/w/index.php?oldid=139539')
