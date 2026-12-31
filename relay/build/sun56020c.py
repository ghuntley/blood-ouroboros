import json,string,collections
import arc53820c as add
import arc53820b as bits
A,D=add.A,add.D
def encode(s):
 assert set(s)<=set('to')
 return s.replace('o','.').replace('t','+++++.-----')
prefix='_'+'+'*111
class Code(str):pass
def second(s):
 t=Code(prefix+D.join(encode(x) for x in s.split(D)))
 t.plain=s.plain
 return t
def cell(c):return 200+100*A.index(c)
def seq(c):return encode(bits.bits(ord(c)))
def dyn(c):return add.output(cell(c),seq(c))
def expand(d,k):return d.translate({ord(c):dyn(c) if k=='addfuck20' else seq(c) for c in A})
def assemble(s):
 x=s.plain
 data=add.store(2,prefix)+''.join(add.store(cell(c),seq(c)) for c in A)
 chars=[c for c,n in collections.Counter(x.replace(D,'')).most_common()]
 mapping={}
 for i,c in enumerate(chars):
    addr=2100+100*i
    data+=add.store(addr,seq(c))
    mapping[c]=add.output(addr,seq(c))
 setup=data+add.output(2,prefix)
 t=Code(setup+D.join(x.translate({ord(c):mapping[c] for c in chars}) for x in x.split(D)))
 t.setup=setup,chars,x,mapping
 return t
def kernel(t):
 header,chars,x,lookup=t.setup
 temps='ABCDEFGHIJKLMNPQR'
 pool=[c for c in string.ascii_letters+string.punctuation if c not in temps+A+'O']
 pool=pool[:-1]+[pool[-1]+c for c in pool[:-1]]
 assert len(chars)<=len(pool)
 rename=dict(zip(chars,pool))
 text=json.dumps(D.join(t.translate({ord(c):rename[c] for c in chars}) for t in x.split(D)))
 rules=list(zip(A,temps))+[(k,dyn(c)) for c,k in zip(A,temps)]+[(rename[c],lookup[c]) for c in reversed(chars)]
 for a,b in rules:text+='.replaceAll('+json.dumps(a)+','+json.dumps(b)+')'
 return 'def data := '+text+'; print.run('+json.dumps(header)+', data)'
wrap={'second560':second}
dynamic={'addfuck20'}
labels={'second560':['$3COND','Real-time loops and unsigned stack interpreter / C WASI']}
bad={'second560':'[(1)(++?)(2)]'}
def register(reg):
 reg('second560','sun56020c',['second'],[('_'+'+'*65+'.+.', 'AB'),('_'+'+'*65+'_'+('+'*66)+'_+~.', 'A'),('_'+'+'*65+'[(0)(---)(0)].','A'),('_---_?|'+'+'*35+'.','#')],'esolangs.org/w/index.php?title=%243COND&oldid=150087')
