import arc53856a as prior
D=prior.D
def send(n):
 return ''.join(str(i+1)+'>'+',.'[v=='0'] for i,v in enumerate(f'{n:08b}'))+'9>,'
def block(k,body):return k+'['+body+']'+k
# Three symbol blocks service every literal, with composite blocks for common bytes.
base=dict(zip('01\n','abc'))
keys=dict(zip(prior.alpha,'0123456789defXABC'))
def calls(t):return ''.join(base[c]+'&' for c in t)
def enc(n):return keys[chr(n)]+'&' if chr(n) in keys else calls(prior.unit(n,'cort56'))
def tr(s):return s.translate({ord(c):enc(ord(c)) for c in set(s)})
header='0>,'+''.join(block(k,send(ord(c))) for c,k in base.items())+''.join(block(k,calls(prior.unit(ord(c),'cort56'))) for c,k in keys.items())
class Program(str):pass
def alpha(s):
 assert s.lang=='cort56'
 z=Program(header+D.join(tr(t) for t in s.data.split(D))+'\n');z.inp=s;return z
def cobalt(t):
 x=t.inp
 body,rules=prior.packed(x)
 # Reuse the frozen Cobalt substitutions, changing only the output sequences.
 def lit(a):return "'"+a+"'"
 def shortcut(v):
  if '\n' not in v:return v
  n=int(v.split('\n')[0],2)
  return enc(n)
 return "out "+lit('!'+body)+''.join('.replaceAll('+lit(k)+','+lit(shortcut(v))+')' for k,v in rules)+".replaceAll('!',"+lit(header)+")\n"
wrap={'alpha58034':alpha}
labels={'alpha58034':['AlPhAbEt','Single-bit registers, logical operators, tests, loops and named blocks / CPython WASI']}
tests=[('0>,'+send(65),'A'),('0<.2>,8>.8%,9>,8%,9>,','A@'),('0>,'+block('Q',send(67))+'A>,A=,Q&|A*,Q&A>.~','CC')]
def register(reg):
 reg('alpha58034','python',['-B','/tools/sky58034a/run.py','alpha58034'],tests,'esolangs.org/w/index.php?title=AlPhAbEt&oldid=41889')
