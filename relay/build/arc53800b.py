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
prefix=''
suffix='\n'
def enc(c):return 'A='+str(ord(c))+' A= '
cases=[('6≤7≤*≥','42'),('A=72 B=105 A= B=','Hi'),('65≤√=X X= ≥','A65'),('{abc}42≤5≤÷≥≠','8'),(emit('Ab\n'),'Ab\n')]
bad=[b'A=199 A=',b'+']
def parent(s):
 a,b=s.raw.split(D)
 keys='ghijklmnopqrstuvwxyzBCDEFGHIJKLMNOPRSTUVWYZ'
 m=dict(zip((k for k,_ in Counter(a+b).most_common()),list(keys)+[':'+k for k in keys]+['?'+k for k in keys]))
 def lit(z):
  out='"'+z.translate(str.maketrans(m))+'"'
  return out+''.join('.split("'+v+'").join("'+enc(k)+'")' for k,v in reversed(m.items()) if k in z)
 d='"'+D+'"'
 for x,y in list(zip(abc,keys))+[(v,enc(c)) for c,v in zip(abc,keys)]:d+='.split("'+x+'").join("'+y+'")'
 return 'gool('+lit(a)+'+'+d+'+'+lit(b)+');\n'
cases=[('6≤7≤*≥','42'),('A=72 B=105 A= B=','Hi'),('65≤√=X X= ≥','A65'),('{abc}42≤5≤÷≥≠','8'),(emit('Ab\n'),'Ab\n')]
bad=[b'A=199 A=',b'+']

wrap={'mathlang00':emit}
labels={'mathlang00':['Mathlang','Integer postfix stack and character variables / C WASI']}
def register(reg):
 reg('mathlang00','arc53800b',[],cases,'esolangs.org/wiki/Mathlang')
