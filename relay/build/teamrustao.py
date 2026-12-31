from pathlib import Path
from json import dumps as q
D='__INSERT_TABLE__'
head='i:\n1 PRINT>=1\nPRINT:\n1 PRINT<=0\n-1 PRINT>=1\nOUT:\n-256 PRINT>=1\n'
def program(s):
 prev=0
 lines=[]
 for i,c in enumerate(s):
  lines.append(f'{ord(c)-prev} i>={i}\n')
  prev=ord(c)
 return head+''.join(lines)+f'EXIT=1:\n-1 i>={len(s)-1}\n'
def expand(d):
 from blocks import order,wrap
 group=next(g for _,g in order(True) if 'container' in g.split())
 *names,anchor=group.split()
 s=(Path(__file__).parent/'anchors'/(anchor+'.in')).read_text()
 for name in reversed(names):
  if name=='container':return program(s.replace(D,d))
  s=wrap[name](s)
 raise ValueError(group)
class Container(str):
 def __new__(cls,s):
  assert s.isascii() and s.count(D)==1
  item=str.__new__(cls,D)
  item.target=s
  return item
def magpie(item):
 return 'let s='+q(item.target)+';print('+q(head)+');let x=0;for i,c in s{let k=ord(c);println(k-x," i>=",i);x=k;}println("EXIT=1:\\n-1 i>=",len(s)-1)'
wrap={'container':Container,'magpie':magpie}
labels={'container':['Container','Ouroboros Rust']}
def register(reg):
 reg('container','teamrustao',['container'],[('EXIT=1:\n-1 2>=-1\nOUT=45:\n20 4>=0\nPRINT:\n3 OUT>=0','A'),(program('Hello'),'Hello')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/container')
