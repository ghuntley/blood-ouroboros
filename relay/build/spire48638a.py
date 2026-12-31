import orbit37a
D='__INSERT_TABLE__'
def layer(fn):
 def emit(s):
  v=fn(s)
  if hasattr(s,'target'):
   v=orbit37a.Program(v);v.target=s.target
  return v
 return emit
def roulette(s):
 assert not set('[],\n').intersection(s)
 return 'dial = 123, ['+s+']\nprint(dial)'
def irw(s):
 assert '"' not in s
 return 'prnt "'+s+'"\n'
def aark(s):
 assert s.endswith('\n') and not any(t in s for t in ('  ','\r','\t'))
 return ''.join(f'poke {i}\neqr 0 {t}\npeek\n' for i,t in enumerate(s[:-1].split('\n')))
def bol(s):
 return s.translate({c:'>'+str(c)+'@' for c in range(128)})
def printable(s):
 assert '`' not in s
 return s.translate({c:'0'+chr(c) for c in range(128)})
def pair(s):return printable(bol(s))
def qrtz(s):
 if not hasattr(s,'target'):
  assert "'" not in s
  return "data '"+s+"'\ndone\n"
 raw=orbit37a.fourteen(s.target)
 l,r=map(pair,aark(irw(roulette("debug = '"+D+"'"))).split(D))
 assert s==l+D.join(pair(x) for x in raw.split(D))+r
 alphabet=':o14-><'
 assert set(raw.replace(D,''))<=set(alphabet)
 rows=["data '"+raw+"'"]
 for a,b in zip(alphabet,'ABCDEFG'):rows.append("repl '"+a+"' '"+b+"'")
 for a,b in zip(alphabet,'ABCDEFG'):rows.append("repl '"+b+"' '"+pair(a)+"'")
 rows+=["fuse '"+l+"' 0","fuse '"+r+"'","done"]
 return '\n'.join(rows)+'\n'
def dyn(d,n):
 s=orbit37a.encode(d)
 return pair(s) if n=='printable38' else bol(s) if n=='bolaga' else s
wrap=dict(roulette38=layer(roulette),irw38=layer(irw),aark38=layer(aark),bolaga=layer(lambda s:D.join(bol(x) for x in s.split(D))),printable38=layer(lambda s:D.join(printable(x) for x in s.split(D))),hybrix38=layer(qrtz))
def ref(n,r):return 'esolangs.org/w/index.php?title='+n+'&oldid='+str(r)
records={
 'roulette38':('Roulette','Seeded symbolic wheels',159603,[('x = 123, [a,b,c]\nprint(x)\nspin(x)\nprint(x)','ab'),('x = 3656, [0,1,2,3,4,5,6,7,8,9]\nspin(x)\nprint(x)','1'),('x = 123, [a,b,c]\nspin(x)\nx.reseed(123)\nspin(x)\nprint(x)','a')],'spin(x)'),
 'irw38':('Irw','Scalar variables and arithmetic',208542,[('set x = 6\nmul x 7\nget x','42'),('set y = 8\ndec y\nmod y 4\nget y','3'),('set n = "test"\nget n\nstop\nget n','test')],'get x'),
 'aark38':('Aarkinitio','Text tape and branching',142884,[('eqr 0 tea\neqr tea coffee\npeek','coffee\n'),('poke 1\neqr 0 six\npoke 2\npeek\npoke 1\npeek','0\nsix\n'),('bne 1 yes\neqr 0 miss\n:yes\npeek','0\n')],'poke -1'),
 'bolaga':('Bolaga','Numeric stack and loops',201675,[('>2>40+%','42'),('>66>65$@@','BA'),('>3:=%>1$-;','321')],'@'),
 'printable38':('Printable','Literal pairs and stack opcodes',160329,[('0`z0`¶0`¶','zz'),('0`a0`b0`¡0`¶','a'),('0A0B','AB')],'wrong'),
 'hybrix38':('Hybrix','qrtz dataflow',0,[("data 'Hello dog!'\ndrop -4\nrepl ' ' ' world!'\ndone",'Hello world!'),("data 'abc'\ncase upper\nfuse 'X' 1 1\ndone",'AXC'),("data 'math'\nhead 2\ndone",'ma')],"bogus 'arg'")}
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in records.items()}
def register(reg):
 for k,(n,_,r,tests,_) in records.items():
  reg(k,'python',['-B','/tools/spire48638a/main.py',k],tests,ref(n,r) if r else 'api.hybrix.io/help/qrtz')
