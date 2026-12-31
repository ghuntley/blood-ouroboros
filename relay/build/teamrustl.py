def prexcl(s):
 assert s.endswith('\n')
 return ''.join('3f println '+line+'\n' for line in s[:-1].split('\n'))
def graph(k):
 return 'z=!a=!z>a'+'b=!b>ab%^az>ba=b'*k
wrap={'prexcl':prexcl}
rows=[
 ('eightyone','81','eighty-one','github.com/lostbymidnight/81',('CPY [6] A\nMUL [7] A\nNOU A','42'),('OUT [A]','\n')),
 ('ternlang','Ternlang','ternlang','github.com/KirbyTheBurger/Ternlang',('>a!>b!','ab'),('>20>21*!','*')),
 ('graf','Graf','graf-lang','github.com/beanifier/graf-lang',('a=!b=!b>a)=b','\1'),(graph(66)+')=z*65)=z*66','AB')),
 ('prexcl','Prexcl','prexcl','bitbucket.org/SoniEx2/prexcl',('3f println hi','hi\n'),('3f nop\n2f println yes','yes\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustl',[n],[a,b],url)

import json
D='__INSERT_TABLE__'
DIGITS="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!@#$%^&*+/|\\<>~`?=_"
def ins81(c):
 n=ord(c)
 assert 0<=n<162
 return 'OUT ['+('1' if n>=81 else '')+DIGITS[n%81]+']\n'
def tern(c):
 return '>'+ (str(ord(c)+1162) if c in '012' else c)+'!'
def node(c):
 return ')=z*'+str(ord(c))
encoders={'graf':node,'ternlang':tern,'eightyone':ins81}
def expand(d,n):
 return ''.join(map(encoders[n],d))
class Generated(str):
 def __new__(cls,n,s):
  assert s.count(D)==1 and s.isascii()
  value=D.join(expand(part,n) for part in s.split(D))
  item=str.__new__(cls,(graph(127) if n=='graf' else '')+value)
  item.target=s
  return item

def jq(s):
 return '"z=!a=!z>a"+("b=!b>ab%^az>ba=b"*127)+('+json.dumps(s.target)+'|explode|map(")=z*"+tostring)|join(""))'
def janet(s):
 assert '`' not in s.target
 return '(prin (string/join (map (fn [x] (string ">" (if (<= 48 x 50) (+ x 1162) (string/from-bytes x)) "!")) (string/bytes `'+s.target+'`))))'
def rhai(s):
 return 'let t='+chr(34)+''.join(c if c.isalnum() else chr(92)+'x%02x'%ord(c) for c in DIGITS)+chr(34)+';let f=Fn("to\\x5fint");let out="";for c in '+json.dumps(s.target)+' {let n=f.call(c);out+="OUT [";if n>=81 {out+="1";}out+=t[n%81];out+="]\\n";}out'
for n in encoders:
 wrap[n]=lambda s,n=n:Generated(n,s)
wrap.update(jq=jq,janet=janet,rhai=rhai)
