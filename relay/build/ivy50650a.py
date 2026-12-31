import json,teamjsaf
def tagged(s,t):
 x=teamjsaf.Program(t)
 if hasattr(s,'target'):x.target=s.target
 return x
D=teamjsaf.D
def digits(s):
 if D not in s:return s,'',''
 a,b=s.split(D)
 x=a.rstrip('01');y=b.lstrip('01')
 d=a[len(x):]+D+b[:len(b)-len(y)]
 i=d.index('1')
 assert i<d.index(D)
 return x+d[:i],d[i:],y
def quote(s):return '"'+s.replace('^','^^').replace('"','^"')+'"'
def method(*cmds):return quote('M'+''.join(c[0]+''.join(':'+quote(x) for x in c[1:])+';' for c in cmds))+'\n'
def thrill(s):
 x,d,y=digits(s)
 def arr(t):return 'L'+','.join(quote('I'+str(ord(c))) for c in t)
 v=[arr(x),'I'+d,arr(y)] if d else [arr(x)]
 t=tagged(s,method(*[('G',item) for item in v]))
 if hasattr(s,'target'):t.target=s.target[1:-1]
 return t
def se(s):
 x,d,y=digits(s)
 def arr(t):return '['+' '.join({' ':'_space','\n':'_enter','_':'_underscore'}.get(c,c) for c in t)+']'
 vals=[arr(x),d,arr(y)] if d else [arr(x)]
 return tagged(s,''.join('do > with '+v+' end\n' for v in vals))
def temp(s):
 x,d,y=digits(s)
 w=[]
 def group(*cmds):
  assert len(cmds)<=15
  w.extend(cmds);w.extend(['.']*(15-len(cmds)))
 def literal(t):
  q=[]
  for c in t:
   n=ord(c)+1
   if n<33 or n>126 or n in (34,35,36,39,92):
    q.append('v'+str(n))
   elif q and q[-1].startswith('*'):q[-1]+=chr(n)
   else:q.append('*'+chr(n))
  for j in range(0,len(q),13):group('o',*q[j:j+13],'v999')
 literal(x)
 if d:
  assert d.endswith('0')
  group('O','v'+d[:-1]+'1','+','+','+')
 literal(y)
 return tagged(s,' '.join(w)+'\n')
def goexpr(x):return 'hello{\nimport go.io.\nmain(_)->\nstdout.outLine('+x+').\n}\n'
def go(s):
 assert s.endswith('\n')
 return tagged(s,goexpr(json.dumps(s[:-1],ensure_ascii=False)))
def lom(s,start=0,cut=0):
 return tagged(s,'module relay\nfn _start() {\nlet text: str = '+json.dumps(s,ensure_ascii=False)+';\nsyscall4(1, 1, str_ptr(text) as u64'+(' + '+str(start) if start else '')+', str_len(text) as u64'+(' - '+str(cut) if cut else '')+');\nsyscall4(60, 0, 0, 0);\n}\n')
wrap=dict(thrill50=thrill,se50=se,temp50=temp,goact50=go,loment50=lom)
labels={k:[n,t+' / CPython WASI'] for k,n,t in [
 ('thrill50','Thrillodendron','Method, integer, list and reference evaluation'),
 ('se50','SE','Variable and array expressions, arithmetic, output'),
 ('temp50','The Temporary Stack','Stack weights, modes, timed resets and duplication'),
 ('goact50','Go!','Go! go.io actions, arithmetic display and concatenation'),
 ('loment50','Loment','Freestanding variables and simulated write and exit')]}
cases={
 'thrill50':[(method(('D','I6','I7','Vx'),('G','Vx')),'42'),(method(('B','I3','I4','Vn'),('G','Vn')),'7'),(method(('C','I1','I6','Vx'),('G','Vx')),'5')],
 'se50':[('number _a is 6 end\ndo > with { do * with [_a 7] end } end','42'),('do > with { do + with [5 4 2] end } end','11'),('array _x is [a b] end\ndo > with [_x _space z] end','ab z')],
 'temp50':[('v1 v3','0'),('v43 + + +','42'),('o *Ij v999','Hi')],
 'goact50':[(goexpr('(6*7).show()'),'42\n'),(goexpr('"total "<>(5+4).show()'),'total 9\n'),(goexpr('"a"<>"b"'),'ab\n')],
 'loment50':[(lom('abcdef',2,2),'cdef'),(lom('12345',1,3),'23'),(lom('hello',0,3),'he')]}
refs=dict(goact50='github.com/fgmccabe/go/tree/ee02ac044c148dba6092cff12bc66beb1fe46774/Tests',loment50='github.com/Loment-Lang/loment/tree/38050361e605ad3fa7af58a9926372d566d1ed8b')
for k,v in zip(wrap,[115789,80089,189714]):refs[k]='esolangs.org/w/index.php?title='+labels[k][0].replace(' ','_')+'&oldid='+str(v)
bad={k:'v?' for k in wrap}
def register(reg):
 for k in wrap:
  reg(k,'python',['-B','/tools/ivy50650a/'+k+'.py'],cases[k]+[(wrap[k]('test\n'),'test\n')],refs[k])
