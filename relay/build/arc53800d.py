from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
def emit(s):
 assert s.isascii()
 t=Program(prefix+D.join(map(table,s.split(D)))+suffix);t.raw=s
 return t
def js(s,form,quote):
 a,b=s.raw.split(D)
 reserved=set(''.join(enc(chr(i)) for i in range(128)))
 keys=[k for k in 'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ' if k not in reserved]
 codes={k:k for k in abc if k not in reserved}
 chars=abc+''.join(k for k,_ in Counter(a+b).most_common() if k not in abc)
 missing=[k for k in chars if k not in codes]
 marks=iter(keys+['~'+k for k in keys]+[':'+k for k in keys]+['?'+k for k in keys])
 codes.update({c:next(marks) for c in missing})
 def pack(v):return v.translate(str.maketrans(codes))
 def q(t):return quote+t.replace(chr(92),chr(92)*2).replace(quote,chr(92)+quote).replace('\n',r'\n')+quote
 def repl(k,v):return '.split('+q(k)+').join('+q(v)+')'
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace('HERE',q(prefix)+'+'+body+'+'+q(suffix[:-1]))
import arc53800c as c
prefix=''.join('^'+t+'.' for t in c.prefix)
suffix='\n'
def enc(x):return '^'+c.enc(x)+'.'
def emit(s):
 t=Program(prefix+D.join(map(table,s.raw.split(D)))+suffix);t.raw=s.raw
 return t
def parent(s):return js(s,"log(HERE);\n","'")
cases=[('^5 ^3 + . ;test','8'),('^3[?.^1-]v','321'),('^1^257>^1<.','1'),('^2^6~/.' ,'3')]
bad=[b'v',b'^^1']

wrap={'stakr00':emit}
labels={'stakr00':['Stakr','Integer stack, memory and loops / C WASI']}
def register(reg):
 reg('stakr00','arc53800d',[],cases,'esolangs.org/wiki/Stakr')
