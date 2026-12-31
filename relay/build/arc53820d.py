import json
import arc53820c as add
import string
def emit(s):
 header,chars,x,lookup=s.setup
 A,D=add.A,add.D
 temps='ABCDEFGHIJKLMNPQR'
 pool=[c for c in string.ascii_letters+string.punctuation if c not in temps+A+'O']
 pool=pool[:-1]+[pool[-1]+c for c in pool[:-1]]
 assert len(chars)<=len(pool)
 rename=dict(zip(chars,pool))
 text=json.dumps(D.join(t.translate({ord(c):rename[c] for c in chars}) for t in x.split(D)))
 rules=list(zip(A,temps))+[(k,add.dyn(c)) for c,k in zip(A,temps)]+[(rename[c],lookup[c]) for c in reversed(chars)]
 for a,b in rules:text+='.replaceAll('+json.dumps(a)+','+json.dumps(b)+')'
 return 'def data := '+text+'; print.run('+json.dumps(header)+', data)'
wrap={'kernele20':emit}
def expand(d,k):return d
labels={'kernele20':['kernel-e','Kernel-E bindings, assignment and explicit message sends / CPython WASI']}
bad={'kernele20':'def x := 0; x := 3'}
def register(reg):
 reg('kernele20','python',['-B','/tools/arc53820d.py'],[('def x := 6; print.run(x.multiply(7))','42'),('def var m := 1; m := m.shiftLeft(3); println.run(m.add(3))','11\n'),('print.run("Score ", 9.subtract(4))','Score 5'),('print.run("ABA".replaceAll("A","xy"))','xyBxy')],'github.com/kpreid/e-on-java/blob/a0b3b599cf267b3138eea5f5fb83f27cebd28373/src/esrc/scripts/benchmarks/nsieve-kernel.e')
