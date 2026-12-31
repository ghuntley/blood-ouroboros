from collections import Counter
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
labels={'z2d07':['ZeroStack2D','Grid IP and integer stack'],'vroom07':['Vroom','Shortest-path instruction blocks'],'psint07':['Psint','Three rotating registers and loops'],'anni07':['Annihilator','Single-definition calls and bit I/O'],'pacpi07':['PAC-PI','32-bit addressed add computer']}
refs={k:'esolangs.org/w/index.php?title='+n+'&oldid='+str(r) for (k,(n,_)),r in zip(labels.items(),[176622,129294,193049,86250,163767])}
def zero(i):
 if 48<=i<58:return '!'+'+'*(i-48)+'.'
 return min('!'+'+'*i+',',':'+'+'*(i-99)+'-'*(99-i)+',',key=len)
def vr(i):
 return ' '+chr(i)+'p' if 32<=i<127 else ' '+chr(i+32)+'  -p'
def grid(t):return ' |'+' '*(len(t)-2)+'\n |'+'#'*(len(t)-3)+' \n'+' '*len(t)+'\n'+t+'\n'
def vrblock(t,i):
 body='0'*(1+(i!=0))+''.join(vr(k) for k in t.encode())
 return grid(body+[' !  -',' "  -','####'][i])
def turns(n):return ['','with ','help '][n%3]
def plus(k):return 'live '*k+'kinda '*(-k)
bases=(52,99,88)
def ps(i):
 j=min(range(3),key=lambda j:abs(bases[j]-i))
 d=i-bases[j]
 return turns(-j)+plus(d)+'homeless '+plus(-d)+turns(j)
def an(i):return chr(65+i//16)+chr(65+i%16)+' '
def pac(i):return '-3 '+str(4+i)+' '
fn={'z2d07':zero,'psint07':ps,'anni07':an,'pacpi07':pac}
def bounds(s,k):
 if k=='psint07':return 'please mommas '+''.join(plus(n)+'help ' for n in bases),'\n'
 if k=='z2d07':return '>!'+'+'*99,'@\n'
 if k=='anni07':
  names=sorted(set((s+ABC).encode()))
  return '0\n1\n'+''.join(an(i).strip()+'\t'+' '.join(f'{i:08b}')+'\n' for i in names)+'main\t','halt\nhalt\n'
 if k=='pacpi07':return 'DATA -1 2 258 0 '+' '.join(map(str,range(256)))+' ','-8 -5\n'
 raise AssertionError(k)
class Code(str):pass
def dyn(d,k):
 if k=='vroom07':return vrblock(d,1)
 t=d.encode().decode('latin1')
 return t.translate({ord(c):fn[k](ord(c)) for c in set(t)})
def make(s,k):
 a,b=s.split(D)
 if k=='vroom07':v=Code(vrblock(a,0)+'\n'+D+'\n'+vrblock(b,2))
 else:
  h,f=bounds(s,k)
  v=Code(h+dyn(a,k)+D+dyn(b,k)+f)
 v.raw=s;v.key=k
 return v
wrap={k:lambda s,k=k:make(s,k) for k in labels}
def pack(x):
 k=x.key
 s=x.raw.encode().decode('latin1')
 a,b=s.split(D)
 freq=Counter(a+b)
 symbols=sorted(set(freq)|set(ABC),key=lambda c:(-freq[c],c))
 chars='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_:=,;!-'
 alphabet=[c for c in chars if c not in ABC and c not in ''.join(fn[k](ord(t)) for t in symbols)]
 direct=alphabet[:-9]
 ids=dict(zip(symbols,direct+[p+c for p in alphabet[-9:] for c in direct]))
 assert len(ids)==len(symbols)
 def chunk(t):return t.translate({ord(c):ids[c] for c in symbols if c not in ABC})
 raw=chunk(a)+D+chunk(b)
 moves=[(c,ids[c]) for c in ABC]
 pairs=[(ids[c],fn[k](ord(c))) for c in symbols[::-1]]
 if k!='pacpi07':
  moves=[]
  pairs=[(c if c in ABC else ids[c],fn[k](ord(c))) for c in symbols]
  pairs.sort(key=lambda kv:(-len(kv[0]),(freq[symbols[0]] if kv[0] in ABC else 0)+len(kv[1])))
 h,f=bounds(x.raw,k)
 return raw,moves+pairs,h,f
def glint(x):
 raw,rules,h,f=pack(x)
 v="'"+raw+"'"
 for k,u in rules:v="join(split("+v+",'"+k+"'),'"+u+"')"
 return "print('"+h+"' + "+v+" + '"+f[:-1]+"')\n"
def slope(x):
 raw,rules,h,f=pack(x)
 v='`'+raw+'`'
 for k,u in rules:v='(string-replace '+v+' `'+k+'` `'+u+'`)'
 return '(display-lines (string-append `'+h+'` '+v+' `'+f[:-1]+'`))\n'
def easl(x):
 raw,rules,h,f=pack(x)
 v='"~'+raw+'@"'
 for k,u in rules+[('~',h),('@',f)]:
  v='(string-replace '+v+' "'+k+'" "'+u+'" "g")'
 return '(display '+v+')\n'
def xpr(x):
 raw,rules,h,f=pack(x)
 v='"'+raw+'"'
 words=[('+','live '),('~','kinda '),('@','homeless '),('{','help '),('}','with ')]
 code=''
 for i,(k,u) in enumerate(rules):
  for char,word in words:u=u.replace(word,char)
  v+='.replace("'+k+'","'+u+'")'
  if i%12==11:
   code+='let x'+str(i)+' = '+v+'; '
   v='x'+str(i)
 for k,u in words:v+='.replace("'+k+'","'+u+'")'
 return code+'"'+h+'" + '+v+'\n'
def mquote(t):
 return '+'.join("'%c'%"+str(ord(c)) if c in '"\\\'' else "'"+c+"'" for c in t) if any(c in t for c in '"\\\'') else "'"+t+"'"
def mzs(x):
 chunks=x.raw.split(D)
 assert x.raw.isascii()
 code='';layers=[]
 for i,t in enumerate([chunks[0],D,chunks[1]]):
  text=ABC if i==1 else t
  freq=Counter(text)
  special=set("~| p-\n\t\r'\\\"")&set(text)
  repeat=[n for n in [256,64,16,4] if chr(92)*n in t]
  pool=sorted('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!_=',key=lambda c:freq[c])
  spare=pool[:len(special)+len(repeat)]
  reserved=sorted(set(spare)&set(text))
  encode={c:'~'*(len(reserved)-j)+'|' for j,c in enumerate(reserved)}
  encode.update(zip(sorted(special),spare))
  raw=t.translate(str.maketrans(encode)) if i!=1 else D
  for n,sym in zip(repeat,spare[len(special):]):
   raw=raw.replace(encode[chr(92)]*n,sym)
  v="'"+raw+"'"
  for c in sorted(set(text)-set(encode)):
   v+=".replace('"+c+"',"+mquote(vr(ord(c)))+")"
  for n,sym in zip(repeat,spare[len(special):]):
   v+=".replace('"+sym+"',("+mquote(vr(92))+")*"+str(n)+")"
  for c in sorted(special)+reserved:
   v+=".replace('"+encode[c]+"',"+mquote(vr(ord(c)))+")"
  name='t'+str(i)
  code+=name+"="+"'"+'0'*(1+(i!=0))+"'+("+v+")+"+mquote([' !  -',' "  -','####'][i])+";\n"
  layers.append("' |'+' '*("+name+".len()-2)+nl+' |'+'#'*("+name+".len()-3)+' '+nl+' '*"+name+".len()+nl+"+name+"+nl")
 return "nl='%c'%10;\n"+code+"+nl+".join(layers)+"\n"
hosts={'mzs':mzs,'easl':easl,'glint':glint,'slope':slope,'xpr':xpr}
tests={
 'z2d07':[('!++:.+.@','23'),('v  \n>!.@'.replace('v  ','v   '),'0'),('!+!++\\..@','12')],
 'psint07':[('live live homeless',chr(2)),('please speed live with please mommas homeless',chr(1)),('kinda need { kinda } homeless',chr(0))],
 'vroom07':[(grid('0 Ap'),'A'),(grid('0 ! !+p'),'B'),(grid('0 X2pp'),'XX')],
 'pacpi07':[('DATA -3 4 -8 -5 77','M'),('DATA -4 6 -3 -4 -8 -5 42','*'),('DATA -1 2 2 0 -3 8 -8 -5 90','Z')],
 'anni07':[('0\n1\nmain\t0 1 0 0 0 0 0 1\n','A'),('0\n1\nmain\tx x\nx\t0 1 0 1\n','U'),('0\n1\nmain\tp q\np\t0 0 1 0\nq\t1 0 1 0\n','*')]}
negative={'psint07':'need { live','z2d07':',@','vroom07':' | \n | \n | ','pacpi07':'DATA -3 101','anni07':'main\tabsent\n'}
def register(reg):
 for k in labels:reg(k,'sky58007a',[k],tests[k],refs[k])

# When taking a subset, set this in the integration copy and omit the
# matching insertion pairs from hook.py. The sealed version takes every id.
exclude=()
for _key in exclude:
 for _registry in (labels,refs,wrap,tests,negative):del _registry[_key]
 del hosts[{'z2d07':'glint','vroom07':'mzs','psint07':'xpr','anni07':'easl','pacpi07':'slope'}[_key]]
