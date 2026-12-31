from json import dumps as q
from teamrustx import Generated,encoders,D
alpha='0123456789abcdefX'
def name(c):return 'r'+c if c in alpha else 's'+str(ord(c))
def emit(c):return 'OUT '+name(c)+'\n'
def aequil(s):
 chars=sorted(set(s.replace(D,'')+alpha))
 head='BAL '+''.join(name(c)+' '+str(ord(c))+' ' for c in chars)+'_ -'+str(sum(map(ord,chars)))+'\n'
 return Generated(s,emit,head)
def lichen_ae(x):
 left,right=x.target.split(D)
 prefix=x.split('\n',1)[0]+'\n'
 chars=sorted(set(left+right))
 def key(c):return chr(0xe000+ord(c)) if c in alpha+'OUTrs \n' else c
 def compact(s):
  t=''.join(key(c) for c in s)
  tail=''
  for n in [4096,256,16,2]:
   old=key(chr(92))*n
   if old not in t:continue
   marker='~BS'+str(n)+'~'
   t=t.replace(old,marker)
   tail+='.replace('+q(marker)+',bs'+str(n)+')'
  return q(t,ensure_ascii=False)+tail
 binds='bs1 = '+q(emit(chr(92)))+'\n'
 for i in range(1,13):
  n=2**i
  binds+=f'bs{n} = bs{n//2} + bs{n//2}\n'
 table=q(D)+''.join('.replace('+q(c)+','+q(emit(c))+')' for c in alpha)
 binds+='s = '+compact(left)+' + "✴" + '+compact(right)+'\n'
 for c in chars:
  binds+='s = s.replace('+q(key(c),ensure_ascii=False)+','+q(emit(c))+')\n'
 return binds+'print('+q(prefix)+' + s.replace("✴",'+table+')[:-1])\n'
encoders['aequil']=emit
wrap={'aequil':aequil}
labels={'aequil':['ÆQUIL','Maxmilian5/aequil']}
def register(reg):
 reg('aequil','python',['-B','/tools/pyild/run.py'],[('BAL n 6 _ -6\nMUL n 7\nOUT_NUM n','42'),('BAL x 65 _ -65\nOUT x\nBAL x 1 _ -1\nOUT x','AB')],'github.com/Maxmilian5/aequil')
