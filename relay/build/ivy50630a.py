import json
from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
def dyn(s,k):
 if k in ('burger30','mathseq30','brook30'):fmt='{}^o'
 elif k=='qiunx30':fmt=':{} pop '
 elif k=='tabbase30':fmt='G7 X1 {} D7 A2 X1 '
 elif k=='queen30':
  return s.translate({i:'#'+''.join(':+#+' if c=='1' else ':+' for c in bin(i)[3:])+'.' for i in range(1,256)})
 return s.translate({i:fmt.format(i) for i in range(256)})
def num(k):
 def wrap(s):
  assert '\0' not in s
  return D.join(dyn(t.encode().decode('latin1'),k) for t in s.split(D))+{'brook30':'','tabbase30':'C7'}.get(k,'')+('' if k=='brook30' else '\n')
 return wrap
def mathseq(s):
 assert '"' not in s and '\n' not in s
 return '005050"'+s+'";'
def burger(s):
 assert '\n' not in s and '?' not in s
 return "orders for 1 to 1\n\tthat would be a "+s+"?\n\ti'll take\nin the kitchen\n\tprepare order\n\tit's ready!\nin the dining room\n\ta customer gets his and eats it\nlunchtime!\n"
def changes(k):
 for a,b in zip(abc,'HIJKLMNOPQRSTUVWX'):yield a,b
 for a,b in zip(abc,'HIJKLMNOPQRSTUVWX'):yield b,dyn(a,k)
def artemis(s):
 assert s.endswith('\n')
 out=[]
 for line in s[:-1].split('\n'):
  if D not in line:
   out.append('(println "'+line+'")')
   continue
  l,r=line.split(D)
  v='"'+D+'"'
  for a,b in changes('queen30'):v='(replaceAll '+v+' "'+a+'" "'+b+'")'
  def lit(t):return '(replaceAll "'+t.replace('"','~')+'" "~" (js "String.fromCharCode(34)"))'
  out.append('(println (concat (concat '+lit(l)+' '+v+') '+lit(r)+'))')
 return '\n'.join(out)+'\n'
wrap={'qiunx30':num('qiunx30')}
def windlang(s):
 l,r=s[:-1].split(D)
 return 'println("'+l+'"+"'+D+'"'+''.join('.replaceAll("'+a+'","'+b+'")' for a,b in changes('qiunx30'))+'+"'+r+'");\n'
def meal(body):
 return "orders for 1 to 1\n a number 4\n i'll take\nfridge of 1\n there's a 3\nin the kitchen\n prepare order\n "+body+"\n it's ready!\nin the dining room\n a customer gets 1 and drinks first\nlunchtime!"
meta={
 'brook30':('Brook',96262,'Queue arithmetic, repetition and deferred subcontinuities',[('30^12^+O','42'),('2(65^o66^o)','ABAB'),('6^C5^C94^c111^c','A'),('8^U+O','16')],'3(1^'),
 'mathseq30':('MathSeq',92842,'Digit sums, pair sums, variables and guarded blocks',[('01914799"x"?12;04111391"x"?42;005050?03849182"x";','42'),('05991991(55:4:7?57);06222222;006040"yes";06222223;','yes'),('05991991(55:4:7?56);06222222;005050"bad";06222223;005050"ok";','ok')],'005040"oops";'),
 'burger30':('Burger Place',91505,'Deterministic orders, fridge boxes, kitchen arithmetic, service and dining room',[(meal('add 1 from the fridge with the dish'),'7'),(meal('add some pepper on the dish'),'5'),(meal('add some salt on the dish'),'3'),(burger('Hi'),'Hi')],'orders for 1 to 1'),
 'qiunx30':('Qiunx',124246,'Integer stack, arithmetic, register moves and byte output',[(':30 :35 add pop','A'),('mov 8 ax mts ax dup mul :2 add pop','B'),(':70 mfs cx mts cx :3 sub pop','C')],'pop')
}
class Encoded(str):pass
def tagged(k):
 def emit(s):
  e=Encoded(num(k)(s));e.raw=s;return e
 return emit
wrap.update({k:tagged(k) for k in ('tabbase30','queen30')})
def encode(s,k):
 out=set(''.join(dyn(chr(i),k) for i in range(128)))
 available=''.join(c for c in 'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcef!#$%&()+,-./;=?@^_|' if c not in set(abc)|out)
 table=list(available)+[':'+c for c in available]+['*'+c for c in available]
 counts=Counter(s.raw.encode().decode('latin1').replace(D,'')+abc)
 codes={c:token for (c,_),token in zip(counts.most_common(),table)}
 assert len(codes)==len(counts)
 source=D.join(t.translate(str.maketrans(codes)) for t in s.raw.encode().decode('latin1').split(D))
 pairs=[(c,codes[c]) for c in abc]
 pairs.extend((codes[c],dyn(c,k)) for c in sorted(codes,key=lambda x:(-len(codes[x]),counts[x])))
 return source,pairs
def bolo(s):
 a,pairs=encode(s,'tabbase30')
 return 'x = '+json.dumps(a)+'\n'+''.join('x = replace(x, '+json.dumps(c)+', '+json.dumps(d)+')\n' for c,d in pairs)+'say(x + "C7")\n'
def dyalect(s):
 a,pairs=encode(s,'brook30')
 l,r=s.split(D)
 left=l[:l.index('005050"')+7]
 right=r[r.index('";'):].removesuffix('\n')
 return 'var x = <['+a+']>\n'+''.join('x = x.Replace(<['+c+']>,<['+d+']>)\n' for c,d in pairs)+'print(<['+left+']> + x + <['+right+']>)\n'
def passraw(fn):
 def generate(s):
  y=Encoded(fn(s));y.raw=s.raw
  return y
 return generate
wrap.update(brook30=tagged('brook30'),mathseq30=passraw(mathseq),burger30=passraw(burger))
meta.update({
 'queen30':('Queen',106694,'Call queue arithmetic, rotation and indexed control',[('#:+:+:+#+:+:+:+.','H'),('#:+:+:+:+:+:+#+.','A'),('#:+:+:+:+:+:+#:+. _.','\x02@')],'.'),
 'tabbase30':('Tablebase',108634,'Coordinate arithmetic, guarded loops and table output',[('G7 A1 6 G7 B1 7 F2 A1 B1 B2 A1 C7','42\n'),('G7 H1 3 G7 H2 1 B3 H1 A7 D7 B2 H1 F1 H1 H2 B7 C7','321'),('G7 X1 65 D7 A2 X1 C7','A')],'G7 X1 1'),
})
labels={k:[v[0],v[2]+' subset / CPython WASI'] for k,v in meta.items()}
def register(reg):
 from urllib.parse import quote
 for k,(lang,rev,desc,cases,bad) in meta.items():
  reg(k,'python',['-B','/tools/ivy50630a.py',k],cases,'esolangs.org/w/index.php?title='+quote(lang.replace(' ','_'))+'&oldid='+str(rev))
