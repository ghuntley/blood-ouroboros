from teamrustp import Generated,encoders
from json import dumps as q
def emit(c):
 return f'~{ord(c)} -1\n'
def cheese(s):
 header=''.join(f'+{i}\n'*i for i in range(128))
 return Generated(s,emit,header,'~-1 -1\n')
def dyon(item):
 t=item.target
 assert all(c in '\t\r\n' or 32<=ord(c)<127 for c in t)
 return '''fn main(){
for i 128 {for j i {println("+"+str(i))}}
x:=chars('''+q(''.join(map(chr,range(32,127))))+''')
m:={}
for i len(x){m[x[i]]:="~"+str(i+32)+" -1"}
m["\\n"]:="~10 -1"
m["\\r"]:="~13 -1"
m["\\t"]:="~9 -1"
s:=chars('''+q(t)+''')
for i len(s){println(m[s[i]])}
println("~-1 -1")
}'''
wrap={'cheeseburger':cheese,'dyon':lambda s:dyon(s).replace(chr(96),chr(92)+'u0060').replace('#',chr(92)+'u0023').replace(chr(36),chr(92)+'u0024')}
encoders['cheeseburger']=emit
labels={'cheeseburger':['cheeseburger','Ouroboros Rust']}
def register(reg):
 reg('cheeseburger','teamrustaq',['cheeseburger'],[('+0\n'*65+'~1 -1\n~-1 -1','A'),('+2\n+1\n~2 -1\n~-1 -1',chr(1))],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/cheeseburger')
