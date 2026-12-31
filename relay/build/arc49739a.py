import json,re
from urllib.parse import quote
from pulse08a import frame
def l512(s):
 assert s.endswith('\n')
 lines=s[:-1].split('\n')
 assert not set(lines)&{'%1','%2','%m','%a'}
 return frame(s,''.join('p'+v+'\n' for v in lines))
def arima(s):
 return frame(s,'(b9) <- (HW) <- ('+json.dumps(s)+') החוצה\n[HW] <- החוצה')
def omega(s):
 return frame(s,'"'+s.replace('"','"o@"o"')+'"o')
def boxed(s):
 # Push bytes followed by reverse and a loop. Jump peeks; explicitly drop its target.
 lines=['"'+v+'"' if 32<=ord(v[0])<=126 and v[0]!='"' else str(ord(v)) for v in re.findall('[ -!#-~]+|[^ -!#-~]',s.encode().decode('latin1'))]
 return frame(s,'\n'.join(lines+['████','0','█■■■','█■',str(len(lines)+2),'■██']))
wrap=dict(l512=l512,arima39=arima,omega39=omega,boxed39=boxed)
labels=dict(l512=['512','Integer addition and line commands'],arima39=['ערימה','Right-to-left deterministic register and stack operations'],omega39=['~Ω₁','Finite stack, arithmetic and strings'],boxed39=['Boxed','Stack, box, arithmetic and zero-based peek jumps'])
for pair in labels.values():pair[1]+=' subset / CPython WASI'
cases={
'l512':[('153\n247\nm\np%m','100\n'),('1-6\n211\nm\np%1\np%m','-6\n5\n'),(l512('A\nB\n'),'A\nB\n')],
'arima39':[('(a0)<-(B)<-(3) המניה\nB+4\n[B] <- החוצה','7'),('(a1)<-(C)<-(11) המניה\n(b3)<-(Y)<-(C+10) המניה\n[Y] <- החוצה','21'),(arima('say "hi"'),'say "hi"')],
'omega39':[('67×o','42'),('"Apple"r¶','elppA\n'),('5!o','120'),(omega('"hello"'),'"hello"')],
'boxed39':[('6\n7\n■█■█\n██','42'),('5\n■█\n9\n■■\n█■■█\n██','4'),(boxed('ABC'),'ABC')]}
bad=dict(l512='m',arima39='[X] <- החוצה',omega39='+',boxed39='■■')
def register(reg):
 for k,(name,_) in labels.items():
  if k in ('qed39','acs39'):
   ref='qed-lang.org/tutorial/syntax/' if k=='qed39' else 'github.com/ZDoom/acc/blob/bdb9bc4d2c5aee7ca3ff8da985d73aaf83af0557/parse.c'
   reg(k,'python',['-B','/tools/arc49739a/'+k+'.py'],cases[k],ref)
   continue
  pin=dict(l512=201293,arima39=74796,omega39=140105,boxed39=208554)[k]
  reg(k,'python',['-B','/tools/arc49739a/'+k+'.py'],cases[k],'esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(pin))
def qed(s):
 assert s.endswith('\n')
 return frame(s,'println('+json.dumps(s[:-1])+')\n')
def acs(s):
 return frame(s,'script 1 OPEN { Print('+', c:34, '.join('s:'+json.dumps(v) for v in s.split('"'))+'); }')
wrap.update(qed39=qed,acs39=acs)
labels.update(qed39=['qed-lang','QED typed console expressions subset / CPython WASI'],acs39=['Action Code Script','ACS OPEN script message interpreter subset / CPython WASI'])
cases.update(qed39=[('var n = 6\nn = n * 7\nprintln(n)','42\n'),('int i\nprintln("text " + (i + 3))','text 3\n'),(qed('Hi\nthere\n'),'Hi\nthere\n')],acs39=[('script 2 OPEN {int x=6; x=x*7; Print(d:x);}','42'),('script 1 open {Print(c:65, i:1+2, s:"!");}','A3!'),(acs('"test"'),'"test"')])
bad.update(qed39='String x = 5',acs39='script 1 open {print(d:missing);}')
