# SPDX-License-Identifier: 0BSD
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Source(str):pass
def cel(i):return ''.join(('FF' if i>>n&1 else '00')+'o' for n in range(8))
def dog(i):
 x=i-72;n=abs(x)
 a='BARK'*((2*n+3)//4)
 return (a[:n] if x>0 else a[:n].lower())+' '+(a[n:2*n] if x<0 else a[n:2*n].lower())+('Rk' if n%2 else '')
spec={'cel44':('0::',cel,'\n'),'pup44':('BARK'*18,dog,'\n')}
def table(d,k):return d.translate({i:spec[k][1](i) for i in map(ord,set(d))})
def build(s,k):
 assert s.isascii()
 l,f,r=spec[k]
 a,b=s.split(D)
 z=Source(l+table(a,k)+D+table(b,k)+r);z.base=s;z.key=k
 return z
wrap={k:(lambda s,k=k:build(s,k)) for k in spec}
def pikt(z):
 # Remap 0 before emitting any other rules using it.
 l,f,r=spec[z.key]
 chars=sorted(set(z.base.replace(D,'')+abc))
 unused=iter(c for c in 'QZKJYMVDG~' if c not in chars)
 rep={c:next(unused) for c in chars if c in 'oF"\n'}
 t=D.join(v.translate(str.maketrans(rep)) for v in z.base.split(D))
 # Emit the label by mapping a leading sentinel.
 sym=next(unused)
 v='"'+sym+t+'"'
 def code(t):return ' . '.join('$char('+str(ord(c))+')' for c in t)
 for a,b in [('0',f(48))]+[(rep.get(c,c),f(ord(c))) for c in chars if c!='0']+[(sym,l)]:
  v='$substitute('+v+','+code(a)+','+code(b)+')'
 return 'Signal begin output '+v+'\n'
def qalam(z):
 from collections import Counter
 l,f,r=spec[z.key]
 raw=z.base.split(D)
 blocks=raw
 rules=[]
 for i,n in enumerate([64]*4+[32]*5+[16]*7+[8]*10):
  freq=Counter(v[j:j+n] for v in blocks for j in range(0,len(v)-n+1,n))
  if not freq:break
  run,num=freq.most_common(1)[0]
  if num<8:continue
  symbol=chr(0x400+i)
  blocks=[v.replace(run,symbol) for v in blocks]
  rules.insert(0,(symbol,run))
 chars=Counter(''.join(blocks)+abc+''.join(a+b for a,b in rules))
 pool='ghijlmnopqstuvwxyzCDEFGHIJLMNOPQSTUVWYZ'
 tags=iter(p+c for p in ('','~',':','@','?','_') for c in pool)
 alias={c:(c if c in abc and c not in 'ab' else next(tags)) for c,n in chars.most_common()}
 trans=str.maketrans(alias)
 t=D.join(x.translate(trans) for x in blocks)
 pairs=[(c,alias[c]) for c in 'ab']
 # Emit dictionary values directly. Keep digraph substitutions first.
 expand={}
 for a,b in reversed(rules):expand[a]=''.join(expand.get(c,c) for c in b)
 pairs.extend((alias[c],table(expand.get(c,c),z.key)) for c in sorted(chars,key=lambda c:(-len(alias[c]),chars[c])))
 v='"'+t+'"'
 pool=l
 for a,b in pairs:
  x=len(pool);pool+=a
  y=len(pool);pool+=b
  v=f'replace({v},substr(u,{x},{len(a)}),substr(u,{y},{len(b)}))'
 return 'rakho u = "'+pool+'"; bolo substr(u,0,'+str(len(l))+') + '+v+';\n'
def pack(ops):
 ops+='0'*(-len(ops)%4)
 return ''.join(chr(int(ops[i:i+4],16)) for i in range(0,len(ops),4))
def crypt(i):
 high=i>=72
 d=i-(92 if high else 52)
 up='1'*d+'2'*(-d)
 down='2'*d+'1'*(-d)
 return pack('5'*high+up+'B'+down+'3'*high)
spec['crypt44']=(pack('1'*52+'5'+'1'*92+'3'),crypt,pack('F')+'\n')
wrap['crypt44']=lambda s:build(s,'crypt44')
labels={
'cel44':['Celum','Elementary cellular automata, label branches and bit output / CPython WASI'],
'pup44':['PUPPY','Signed accumulator and BARK/WOOF token validator / CPython WASI'],
'crypt44':['Crypten','Unicode hexadecimal matrix machine, closed programs / CPython WASI']}
refs={k:'esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+str(n) for k,n in zip(labels,[117815,103445,172281])}
controls={
'cel44':[('0::FFo00oooooFFo00o','A'),('0::}'+chr(10)+'1::o33ooooo33o33o','A'),('0::!Next\n0::oooooooo\n0:next:?FFoo00oooooo','\x03'),('0::FFo00oFFo00oFFo00oFFo00o','U')],
'pup44':[('BARK'*18+' ','H'),('WO OF BArk ','\x02\x04\x04'),('BARK wooF BaRK ','\x04\x02\x04'),('BA rk WOOF ','\x02\0\x04')],
'crypt44':[(pack('111D6C7CF'),'30'),(pack('1115211C3C'),'13'),(pack('1'*65+'B1BF'),'AB'),(pack('91C8CF'),'11')]}
negative={'cel44':'0::}','pup44':'WOO BAARK','crypt44':pack('3')}
def register(reg):
 import rubyrb
 def previous(k,v,args,tests,ref):
  reg(k,v,['--disable-gems','/tools/arc53844a/bytes.rb'],tests+[
   ("use bytes; print pack('H*','4142');",'AB'),
   ("use bytes; my $x = 'aaba'; $x =~ s!\\x61!\\x48\\x69!g; print $x;",'HiHibHi'),
   ("use bytes; my $x = 'ab'; print $x . 'c' . $x;",'abcab')],ref)
 rubyrb.register(previous)
 for k in labels:reg(k,'python',['-B','/tools/arc53844a/main.py',k],controls[k],refs[k])
def perl(z):
 from collections import Counter
 l,f,r=spec[z.key]
 def pack(s):return "pack('H*','"+s.encode().hex()+"')"
 def esc(s):return ''.join('\\x%02x'%x for x in s.encode())
 def replace(a,b):return ' $v =~ s!'+esc(a)+'!'+esc(b)+'!g;'
 t=z.base
 sub=''
 for i,n in enumerate((8192,1024,128,16,4)):
  if chr(92)*n in t:
   token=chr(1+i)
   assert token not in t
   t=t.replace(chr(92)*n,token)
   sub=replace(token,chr(92)*n)+sub
 a,b=t.split(D)
 chars=Counter(z.base.replace(D,'')+abc)
 return "use bytes; my $v = "+pack(a)+" . '"+D+"' . "+pack(b)+";"+sub+''.join(replace(c,f(ord(c))) for c in sorted(chars,key=lambda c:(c in abc,chars[c])))+" print "+pack(l)+" . $v . "+pack(r)+";\n"
prior={'pikt44':pikt,'qalam':qalam,'perl':perl}
