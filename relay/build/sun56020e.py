import arc53848a as cad
D,A=cad.D,cad.digits
start='yyyt|34rrt|46r'
def plain(c):return 'rt|'+str(ord(c)+256)+'orr'
def quoted(c):return 'ort|'+str(ord(c)+256)+'oror'
def row(s):return 'UwO '+''.join(c+'wU ' for c in s)+'VwU '
def expand(d,k):
 return d.translate({ord(c):row(quoted(c)) if k=='owo560' else quoted(c)+'\n' for c in A})
class Listing(str):pass
def paren(s):
 assert s.isascii()
 z=Listing(start+'\n'+D.join(t.translate({i:plain(chr(i))+'\n' for i in range(128)}) for t in s.split(D)))
 z.raw=s
 return z
head='^wU '+'^wO '*14+row(start)+'-wO '*5
up='^wO ^wO '
down='-wO -wO '
def emit(s):
 a,b=s.raw.split(D)
 def piece(t):return ''.join(row(plain(c)) for c in t)
 x=head+piece(a)+up+D+down+piece(b)
 z=Listing(x.rstrip(' ')+'\n')
 z.raw=s.raw
 return z
def bridge(s):
 a,b=s.raw.split(D)
 p=cad.tcl
 def mapped(text):
    keys=[chr(i) for i in range(33,127) if chr(i) not in '{}[]\\']
    chars=sorted(set(text))
    assert len(chars)<=len(keys)
    m=dict(zip(chars,keys))
    rules=' '.join('{'+m[c]+'} {'+row(plain(c))+'}' for c in chars)
    return '[string map '+p(rules)+' '+p(''.join(m[c] for c in text))+']'
 dynamic=' '.join(c+' {'+row(quoted(c))+'}' for c in A)
 # Emit the last row separately to terminate the final token with a newline.
 assert b
 segments=[p(head),mapped(a),p(up),'[string map '+p(dynamic)+' [attr get ball.s text]]',p(down),mapped(b[:-1])]
 return cad.sphere+'attr set ball.s text {'+D+'}\n'+''.join('puts -nonewline '+t+'\n' for t in segments)+'puts '+p(row(plain(b[-1])).strip())
wrap={'owo560':emit,'paren560':paren}
labels={'owo560':['OwOlang','Action and motion tape VM with counted string capture / C WASI']}
bad={'owo560':'UwU VwX'}
def register(reg):
 reg('owo560','sun56020e',['owo'],[('^wU UwU AwU VwU','A\n'),('^wU ^wO ^wO UwO BwO CwU VwU','BBC\n'),('^wU TwU -wU UwU ZwU VwU','Z\n'),('^wU ^wO OwO UwQ HwQ VwU','H\n')],'github.com/error-27/owolang/tree/89dea8218b0856a11709e035ae1344348b45f445')
