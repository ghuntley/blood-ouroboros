from teamrustp import D,Generated
from goteamn import safe
from functools import lru_cache
@lru_cache(None)
def part(c):return ''.join('(' if b=='1' else '()' for b in f'{ord(c):08b}')
def expand(s):
 text=''.join(map(part,s))
 return text+'()'+')'*(16*len(s)-len(text))
def literal(s):return '(()'+expand(s)+')'
def cat(a,b):return '((()(()))'+a+b[1:]
def ph(s):
 a,b=s.split(D)
 item=str.__new__(Generated,cat(literal(a),cat('(()'+D+')',literal(b))))
 item.target=s
 return item
def jsonata(item):
 a,b=item.target.split(D)
 assert all(9<=ord(c)<127 for c in a+b)
 d='$d'
 for c in '0123456789abcdefX':
  d="$replace("+d+",'"+c+"','"+part(c)+"')"
 chars=chr(39)+"".join(chr(92)+"u%04x"%i for i in range(9,127))+chr(39)
 return ("($d:='"+D+"';$f:=function($s){$join($map($split($s,''),function($c){$replace($replace($pad($formatBase(9+$length($substringBefore("+chars+",$c)),2),-8,'0'),'0','()'),'1','(')}),'')};"
 "$q:=function($s,$n){'(()' & $s & '()' & $pad('',16*$n-$length($s),')') & ')'};"
 "'((()(()))' & $q($f("+safe(a)+"),"+str(len(a))+") & '(()(()))' & $q("+d+",$length($d)) & $substring($q($f("+safe(b)+"),"+str(len(b))+"),1))\n")
wrap={'ph':ph,'jsonata':jsonata}
labels={'ph':['Parenthesis Hell','Ouroboros Rust']}
def register(reg):
 reg('ph','teamrustbe',['ph'],[(literal('A'),'A'),(cat(literal('C'),literal('D')),'CD')],'github.com/qpliu/esolang/tree/master/ph')
