import json,atlas09a
D='__INSERT_TABLE__'
A='0123456789abcdefX'
def ascii8(x):return 'ascii '+' '.join(f'{x:08b}')+'\n'
codes={i:ascii8(i) for i in range(128)}
def table(s):return s.translate(codes)
class Frame(str):pass
def jump(s):
 assert s.isascii()
 t=Frame(D.join(table(x) for x in s.split(D)))
 t.o=s
 return t
def moo(s):
 if not hasattr(s,'o'):return atlas09a.moo(s)
 chars=sorted(set(s.o.replace(D,'')+A))
 alphabet=A+''.join(chr(i) for i in range(33,127) if chr(i) not in A+'"\\')
 keys=alphabet[:len(chars)]
 assert len(keys)==len(chars)
 mapping=dict(zip(list(A)+[c for c in chars if c not in A],keys))
 value=D.join(t.translate(str.maketrans(mapping)) for t in s.o.split(D))
 rows=','.join(json.dumps(codes[ord(c)][:-1]) for c in mapping)
 return 'v="'+value+'"; k="'+keys+'"; t={'+rows+'}; for i in [1..length(v)] notify(player,t[index(k,v[i],1)]); endfor\n'
wrap={'jumptrue22':jump}
labels={'jumptrue22':['Jumping True','Boolean slots, one-shot jumps, truth, pointer and ASCII / WASI SDK 35']}
tests=[('jump go\n'+ascii8(65)+'mark go\n'+ascii8(66),'B'),('change a\ntruth a\n'+ascii8(65)+'change a\nreturn','AA'),('incptr\nchange ptd\ntruth b\n'+ascii8(67)+'change b\nreturn','CC')]
bad={'jumptrue22':'ascii 1 0 2 1 1 1 1 0'}
def register(reg):
 def extend(k,v,args,t,r):
  reg(k,v,['-B','/tools/arc53822c/moo.py'],t+[('notify(player,tostr(index("Aa","a",1)));','2\n')],r)
 atlas09a.register(extend)
 reg('jumptrue22','arc53822c',[],tests,'esolangs.org/wiki/Jumping_True')
