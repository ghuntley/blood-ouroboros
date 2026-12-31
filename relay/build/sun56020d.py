import string,json,collections,ivy50623d as aleph
A='0123456789abcdefX'
D=aleph.D
class Source(str):pass
def call(x):return 'as '+x+'.'
def expand(d,k):return d.translate({ord(c):call(c) for c in A})
def emit(s):
 p,q=s.split(D)
 assert q.endswith('@')
 def raw(t):
  x=t[3::8]
  assert aleph.table(x)==t
  return x
 x=raw(p[4:])+D+raw(q[:-1])
 pool=[c for c in string.ascii_letters+string.punctuation if c not in A+'.-"\\']
 pool=pool[:-1]+[pool[-1]+c for c in pool[:-1]]
 chars=[c for c,n in collections.Counter(x.replace(D,'')).most_common() if c not in A]
 assert len(chars)<=len(pool)
 key=dict(zip(chars,pool));key.update({c:c for c in A})
 header=''.join('let c%d %d.'%(ord(c),ord(c)) for c in sorted(set(p+q+aleph.table(A))))+'as main.'
 def writes(text):return ''.join('type as c%d.'%ord(c) for c in text)
 for c,v in key.items():header+='module '+v+' where.'+writes(aleph.table(c))+'rec proc.'
 header+='module main where.'+writes(p[:4])
 tail=writes('@')+'hiding -1.'
 text=D.join(t.translate({ord(c):k for c,k in key.items()}) for t in x.split(D))
 z=Source(header+D.join(''.join(map(call,t)) for t in text.split(D))+tail)
 z.parts=header,text,tail
 return z
def bridge(s):
 h,t,b=s.parts
 # Kogut visits one ASCII character at a time. Keep multi-character
 # module names in literal calls and protect the dynamic table.
 a,r=s.split(D)
 return 'Write '+json.dumps(a)+'; Each "'+D+'" ?x {Write "as " x "."}; Write '+json.dumps(r)+'\n'
wrap={'lampa560':emit}
labels={'lampa560':['LAMPA','Module calls, integer variables and conditional transfers / C WASI']}
bad={'lampa560':'as absent.'}
def register(reg):
 reg('lampa560','sun56020d',['lampa'],[('let n 6.let b 7.do: mul n b.type n.','42'),('as main.module hi where.let a 65.type as a.rec proc.module main where.as hi.type a.hiding -1.','A65'),('let a 2.do: dec a.if in a one yes.type null.module yes where.type one.','1')],'github.com/SLNETAIGA/LAMPA/blob/0479fbadbe23fc9cb55a5665ac561c4e6c191c3e/Lampa.php')
