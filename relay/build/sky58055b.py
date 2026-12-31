# SPDX-License-Identifier: 0BSD
import collections,json
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def move(x):return 'b '*x if x>0 else 'bb '*-x
def show(x):return move(x)+'ab '+move(-x).rstrip()+'\n' if x else 'ab\n'
def dyn(d):return d.translate({ord(c):show(i-8) for i,c in enumerate(abc)})
def emit(s):
 assert s.isascii()
 others=sorted(set(s.replace(D,''))-set(abc),key=lambda c:(-s.count(c),c))
 # The nine cells at the left and eight at the right of the centre
 # hold the frequently addressed table symbols.
 layout=abc+''.join(others)
 start='b '.join('a '*ord(c) for c in layout)+move(9-len(layout))+'\n'
 mapping={ord(c):show(i-8) for i,c in enumerate(layout)}
 p=Program(start+D.join(t.translate(mapping) for t in s.split(D)))
 p.raw=s;p.init=start;p.mapping=mapping
 return p
def bridge(p):
 # Use only table characters and safe printable indices in the literal.
 chars=list(p.mapping)
 pool=iter([c for c in range(32,127) if chr(c) not in abc+'DGYK"\\']+list(range(1,32)))
 keys={c:c if chr(c) in abc else next(pool) for c in chars}
 tr={c:chr(i) if i>=32 else '"+char(['+str(i)+'])+"' for c,i in keys.items()}
 text=D.join(t.translate(str.maketrans(tr)) for t in p.raw.split(D))
 rows=['']*(max(keys.values())+1)
 for c,i in keys.items():rows[i]=p.mapping[c][:-1]
 return 'print("'+p.init[:-1]+'");\nrows:='+json.dumps(rows,separators=(',',':'))+';\nv:=asc("'+text+'");\nfor k from 0 to size(v)-1 do print(rows[v[k]]); end_for;\n'
wrap={'ababab55':emit,'xcas':bridge}
labels={'ababab55':['Ababab','Tape arithmetic, adjacent multiplication and addition, ASCII output / C WASI']}
negative='aa bb'
controls=[('a b a a bb aaa aaa aaa aaa aaa aaa a a a a a a a a ab','H'),('a '*64+'b a a bb abbb ab','B'),('a '*46+'aa ab a ab','-.')]
xcontrols=[('for k from 2 to 4 do print(k*k); end_for;','4\n9\n16\n'),('v:=[2,1,0];rows:=["a","b","c"]; for i from 0 to size(v)-1 do print(rows[v[i]]); end_for;','c\nb\na\n'),('p:=2; for n from 1 to 4 do p:=p*n; end_for; print(p);','48\n')]
def register(reg):
 import atlas26b
 def upgrade(k,v,args,tests,ref):reg(k,v,['-B','/tools/sky58055b/xcas.py'],tests+xcontrols,ref)
 atlas26b.register(upgrade)
 reg('ababab55','sky58055b',[],controls,'esolangs.org/wiki/Ababab')
