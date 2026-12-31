import string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
ops=['←'+'↓'*(i//16)+'→'*(i%16)+'[' for i in range(256)]
def encode(t):return ''.join(ops[i] for i in t.encode())
def table(d,k):return encode(d) if k=='varrow06' else d
class Program(str):pass
def emit(s):
 t=Program(D.join(encode(x) for x in s.split(D))+'\n')
 t.raw=s;return t
def bridge(s):
 chars=list(A)+[c for c,_ in collections.Counter(s.raw.replace(D,'')).most_common() if c not in A]
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPRSTUVWYZ'
 enc={c:c for c in A}
 for j,c in enumerate(chars[len(A):]):
  enc[c]=keys[j] if j<len(keys) else 'Q'+keys[(j-len(keys))//len(keys)]+keys[(j-len(keys))%len(keys)]
 raw=D.join(t.translate(str.maketrans(enc)) for t in s.raw.split(D))
 rules=sorted([(v,encode(c)) for c,v in enc.items()],key=lambda z:(-len(z[0]),z[0] in A))
 import json
 code='laz board = '+json.dumps(raw)+'\n'
 for a,b in rules:code+='board = remplace(board,'+json.dumps(a)+','+json.dumps(b,ensure_ascii=False)+')\n'
 return code+'vox(board)\n'
wrap={'varrow06':emit}
labels={'varrow06':['V→↓','16 by 16 byte grid, coordinate moves, conditional jumps and cell swaps / QuickJS']}
def register(reg):
 reg('varrow06','qjs',['--std','--script','/tools/sun56006e.js'],[
 ('↓↓↓↓→[→[','AB'),('↓[←→[','\x10\x01'),('↑⁰→↑⁰↑0[←[','\x00\x01'),('→,←+[','\x00')
 ],'esolangs.org/wiki/V%E2%86%92%E2%86%93')
bad={'varrow06':['→+','↑0','x']}
