from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def table(s):return s.translate({i:enc(chr(i)) for i in set(map(ord,s))})
def emit(s):
 assert chr(0) not in s
 t=Program(prefix+D.join(map(table,s.split(D)))+suffix);t.raw=s
 return t
def js(s,form,quote):
 a,b=s.raw.split(D)
 reserved=set(''.join(enc(chr(i)) for i in range(128)))
 keys=[k for k in 'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ' if k not in reserved]
 codes={k:k for k in abc if k not in reserved}
 chars=abc+''.join(k for k,_ in Counter(a+b).most_common() if k not in abc)
 missing=[k for k in chars if k not in codes]
 marks=iter(keys+['_'+k for k in keys]+[':'+k for k in keys]+['?'+k for k in keys])
 codes.update({c:next(marks) for c in missing})
 def pack(v):return v.translate(str.maketrans(codes))
 def q(t):return quote+t.replace(chr(92),chr(92)*2).replace(quote,chr(92)+quote).replace('\n',r'\n')+quote
 def repl(k,v):return '.split('+q(k)+').join('+q(v)+')'
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace('HERE',q(prefix)+'+'+body+'+'+q(suffix[:-1]))
prefix='0'
suffix='\n'
def enc(c):
 return str(ord(c)).replace('1','#1').replace('0','#0')+'!o">'
def parent(s):
 import json
 a,b=s[:-1].split(D)
 d=json.dumps(D)
 for x,y in tags():d+='.split('+json.dumps(x)+').join('+json.dumps(y)+')'
 def lit(z):
  tag='!o">'
  return json.dumps(z.replace(tag,'L'))+'.split("L").join('+json.dumps(tag)+')'
 return 'say '+lit(a)+'+'+d+'+'+lit(b)+'\n'
def tags():return [*zip(abc,'ghijklmnpqrstuvwx')]+[(v,enc(c)) for c,v in zip(abc,'ghijklmnpqrstuvwx')]
cases=[('06!ooooooo/','42'),('065!65~o"','A'),('0#1#0!o>8!oo/<o/','1618'),('02!3~o/',''),(emit('Hi\n'),'Hi\n')]
bad=[b'0#9',b'0<']

wrap={'walls00':emit}
labels={'walls00':['Walls','Single path key maze, tape and doors / C WASI']}
def register(reg):
 reg('walls00','arc53800e',[],cases,'esolangs.org/wiki/Walls')
