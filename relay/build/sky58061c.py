import orbit41a as old
import collections,string
D='__INSERT_TABLE__';A='0123456789abcdefX'
info={'rm61':('ReMorse',33701,'Operation-pair selection, registers and stack pointer / C WASI')}
labels={'rm61':[info['rm61'][0],info['rm61'][2]]}
checks={'vlang':("print('aba'.replace('a','Q'))",'QbQ')}
tests={'rm61':[('..--..','\x01'),('..-.-.-.'+'..'*64+'--------..','A'),('..-.-.-.'+'..'*65+'------..----.--...','B'),('..-.-.-.'+'..'*67+'.-'+'--------..','C')]}
bad={'rm61':'--..'}
def register(reg):
 def prior(k,v,args,t,r):
  reg(k,v,['-B','/tools/sky58061c/vlang.py'],t+[checks[k]],r)
 old.register(prior)
 reg('rm61','sky58061c',['rm61'],tests['rm61'],'esolangs.org/w/index.php?title=ReMorse&oldid=33701')
class Program(str):pass
def unit(i):
 n=i-8
 a,b=('..','.-') if n>=0 else ('.-','..')
 return a*abs(n)+'-...--'+b*abs(n)
def dyn(d,k):return d.translate({ord(c):unit(i) for i,c in enumerate(A)})
def emit(s):
 raw=s.encode().decode('latin1')
 symbols=A+''.join(c for c,n in collections.Counter(raw.replace(D,'')).most_common() if c not in A)
 # Operation 1 pushes the current register (one). Operation 7 increments by that register.
 lead=''.join('..-.-.-.'+('..'*(ord(c)-1) if ord(c) else '.-')+'------' for c in symbols)+'----'+'.-'*(len(symbols)-9)
 v=Program(lead+D.join(t.translate({ord(c):unit(i) for i,c in enumerate(symbols)}) for t in raw.split(D))+'\n')
 v.raw=raw;v.symbols=symbols;v.lead=lead
 return v
def producer(s):
 abc='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 keys=list(abc[:-8])+[u+v for u in abc[-8:] for v in abc[:-8]]
 lut=dict(zip(s.symbols,keys))
 packed=D.join(t.translate(str.maketrans(lut)) for t in s.raw.split(D))
 rules=[(c,lut[c]) for c in A]+[(lut[c],unit(i)) for i,c in reversed(list(enumerate(s.symbols)))]
 body=s.lead+packed
 for k,v in zip('!%&*?@:|~<>', ['.'*128,'.'*32,'.'*8,'.-'*32,'..'*16,'.-'*8,'-.-.-.','------','-...--']):
  body=body.replace(v,k)
  rules=[(a,b.replace(v,k)) for a,b in rules]+[(k,v)]
 return "println('"+body+"'"+''.join(".replace('"+a+"','"+b+"')" for a,b in rules)+")\n"
wrap={'rm61':emit}
prior={'vlang':producer}
chains={10:['vlang rm61 eror']}
