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
 marks=iter(keys+['!'+k for k in keys]+[':'+k for k in keys]+['%'+k for k in keys])
 codes.update({c:next(marks) for c in missing})
 def pack(v):return v.translate(str.maketrans(codes))
 def q(t):return quote+t.replace(chr(92),chr(92)*2).replace(quote,chr(92)+quote).replace('\n',r'\n')+quote
 def repl(k,v):return '.split('+q(k)+').join('+q(v)+')'
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace('HERE',q(prefix)+'+'+body+'+'+q(suffix[:-1]))
chars=abc+' abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"\\()\n'.replace(' ',' ') + ''.join(map(chr,range(128)))
chars=''.join(dict.fromkeys(chars))
def ptr(c):return 'p'+'o'*(1+chars.index(c))+'int\n'
def enc(c):return ptr(c)+'charprint\n'
prefix=''.join(ptr(c)+'ass'+'i'*(ord(c)+1)+'gn\n' for c in chars)
suffix='\n'
def parent(s):
 return js(s,'yo fam\nspill HERE\npeace out\n','"')
cases=[('point\nassiiign\ncharprint\n','\2'),('gooooto\ncharprint\npoint\ncharprint','\0'),('point\nassiign\npooint\nassiiign\npoint\ncharprint\n','\1'),(emit('Hi!'),'Hi!')]
bad=[b'point\ngotooooo',b'assgn']

wrap={'vowels11':emit}
labels={'vowels11':['Vowels','Repeated vowel operands and variable bank / C WASI']}
def register(reg):
 reg('vowels11','arc53800f',[],cases,'esolangs.org/wiki/Vowels')
