import spr52061a as m,spr52055c as ic,spr52055d as sy,spr52015d as fr
import json,re,collections
D=m.D
import spr52015f as ex
def iframe(s):
 v=s.raw
 codes=ex.static
 seq=D.join(''.join(fr.st[codes.index(chr(int(n)))] for n in t.split('.') if n) for t in v.payload[:-1].split(D))
 h=''.join(fr.page(k,sy.code(ex.table(c))) for k,c in zip(fr.abc,fr.a))
 h+=''.join(fr.page(k,sy.code(ex.calls(str(ord(c))+'.'))) for k,c in zip(fr.st,codes))
 h+=fr.page('N0',sy.code(v.tail)+'\n')
 keys={c:'T'+str(i) for i,c in enumerate(sorted(set(v.prefix)))}
 h+=''.join(fr.page(k,sy.code(c)) for c,k in keys.items())
 h+='index:'+''.join(' z='+keys[c] for c in v.prefix)
 y=m.Src(h+seq.translate({ord(c):' z='+c for c in fr.st})+' z=N0')
 y.header=h;y.seq=seq
 return y
def lublin(s):
 y=m.lublin(s);y.frame=s;return y
def torch(s):
 y=s.frame
 z='def main() -> None:\n    x = "'+y.seq+'"\n'
 for c,k in zip(fr.a,fr.abc):z+='    x = x.replace("'+c+'", "'+k+'")\n'
 for c in fr.abc+fr.st:z+='    x = x.replace("'+c+'", "'+m.lu(' z='+c)+'")\n'
 parts=re.findall(r' _out->\d+| z=T\d+|.',y.header,re.S)
 keys={v:chr(65+i//26)+chr(97+i%26) for i,v in enumerate(sorted(set(parts)))}
 z+='    y = "'+''.join(keys[k] for k in parts)+'"\n'
 for k,c in keys.items():z+='    y = y.replace("'+c+'", "'+m.lu(k)+'")\n'
 return z+'    print("* 0 " + y + x + "'+m.lu(' z=N')+'0")\n'
def integ(s):return ic.emit(s).translate(str.maketrans('ioq','RST'))
def chunks(s):return re.findall(r'o[A-Za-z]o\(o\)|o.',s)
def func(t):return ';%04d'%(ord(t[1])+(100 if len(t)>2 else 0))
def dc(c):return func(m.how(ic.dynamic(c)))
def drol(s):
 parts=s.split(D);ts=[chunks(p) for p in parts]
 tokens=set(sum(ts,[]))
 for c in m.A:tokens.update(chunks(m.how(ic.dynamic(c))))
 init=''
 for k in sorted(tokens):
  body=''.join(map(m.move,k))
  init+=':%04d'%len(body)+func(k)[1:]+body
 return init+D.join(''.join(map(func,z)) for z in ts)+'x'
def overload(s):
 def raw(t):return ''.join("'"+c+'!' for c in t)
 p=s.index(';');head,s=s[:p],s[p:]
 init="'G[]"+''.join("'"+m.old.mapping(c)+'['+raw(dc(c))+']' for c in m.A)
 common=[k for k,v in collections.Counter(re.findall(r';\d{4}',s)).most_common()]
 keys=dict(zip(common,'rstuvwxyz0123456789ABCDEF+():;'))
 init+=''.join("'"+v+'['+raw(k)+']' for k,v in keys.items())
 def code(t):return ''.join(keys.get(k,raw(k)) for k in re.findall(';....|.',t))
 headkeys=dict(zip(map(m.move,'o0123456789:()]'),'rstuvwxyz0123456789'))
 hinit=''.join("'"+v+'['+raw(k)+']' for k,v in headkeys.items())
 hcode=''.join(headkeys.get(z,raw(z)) for z in re.findall('z[i<]+a|.',head))
 return hinit+hcode+init+D.join(map(code,s.split(D)))
overrides={'lublin61':lublin,'smellivy':m.t2.emit,'exechars':ex.exechars,'torchivy':torch,'iframe':iframe,'integ55':integ,'overload61':overload,'drol61':drol}
def table(d,k):
 if k=='sey55':return sy.code(ex.table(d))
 if k=='exechars':return ex.table(d)
 if k=='lublin61':return m.lu(fr.table(d))
 if k=='learn61':return m.how(ic.dynamic(d))
 if k=='drol61':return d.translate({ord(c):dc(c) for c in m.A})
 raise KeyError
wrap={}
labels={}
def register(reg):pass
