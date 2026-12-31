import json,string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Fr(str):pass
def bind(s,x):
 z=Fr(x);z.payload=getattr(s,'payload',s);return z
def shift(s,n):
 return s.translate({i:i+n for i in range(1,128)})
def hexes(s):return s.encode('ascii').hex()
def solbody(s):return s.translate({ord(c):'>'+k+'\n' for c,k in regs.items()})
regs=dict(zip('0123456789abcdefoutput $',string.ascii_uppercase))
def encode(s,name):
 if name=='ipd25':return shift(s,1)
 if name=='nellephant':return hexes(s)
 if name=='soliloquy':return solbody(hexes(s))
 raise KeyError(name)
def nell(s):
 assert s.isascii()
 return bind(s,'o $'+D.join(map(hexes,s.split(D))))
def sol(s):
 code=['@0000000000000001']
 for c,k in regs.items():
  for bit in bin(ord(c))[3:]:
   code.append(k+'+'+k)
   if bit=='1':code.append('Z+'+k)
 start='\n'.join(code)+'\n'
 z=bind(s,start+D.join(map(solbody,s.split(D))))
 z.start=start+solbody('o $')
 return z
def lines(s):
 return '['+', '.join(".line('"+l+"')" for l in s.splitlines())+']'
def zaddy(s):
 target=s.payload
 chars=sorted(set(target.replace(D,'')+alpha))
 def name(c):return 'C'+str(ord(c))
 src='.signature t\nterm = Program(term* ops) | '+' | '.join(map(name,chars))+'\n.rules\n'
 src+='start @ t.Program(P) ==> '+lines(s.start)+' P ;\n'
 for c in chars:src+='mk'+name(c)+' @ t.'+name(c)+' ==> '+lines(solbody(hexes(c)))+' ;\n'
 src+='.grammar SRC\n'
 for c in chars:src+='class '+name(c)+' = '+str(ord(c))+' ;\ntoken '+name(c)+' = '+name(c)+' ;\n'
 src+='SRC := SQN:p -> t.Program(p) ;\nSQN := OP*:ops -> *ops ;\nOP := '+' / '.join(name(c)+' -> t.'+name(c) for c in chars)+' ;\n'
 return src+'\n'+target
def pt(s):
 # Treat trailing data as initial tape. Map control and punctuation symbols to printable tape bytes.
 chars=sorted(set(s.replace(D,'')+alpha))
 keys={c:c for c in chars if c in alpha}
 allowed=[chr(i) for i in range(2,127) if i not in (9,10,13,32) and chr(i) not in alpha+'!#$[]{}"\\']
 for c in sorted(chars,key=lambda c:(-s.count(c),c)):
  if c not in keys: keys[c]=allowed.pop()
 return 's1:\n'+''.join('    v%d>%dR>s1\n'%(ord(k),ord(c)) for c,k in keys.items())+'    v0>0R>sH\n\n'+D.join(x.translate(str.maketrans(keys)) for x in s.split(D))
def ipd(s):return '=[-@=]\n\n'+D.join(shift(x,1) for x in s.split(D))
def pipe(s):return '[<?(+>)?]\n\n'+D.join(shift(x,-1) for x in s.split(D))
def entrance(s):return 'emit (0, x) = x;\n\nemit (0, '+json.dumps(s)+')'
def hlsl(s):return '[numthreads(1,1,1)] void main(){printf('+json.dumps(s.replace('%','%%'))+');}\n'
wrap={'hlsl25':hlsl,'entrance25':entrance,'pipe25':pipe,'ipd25':ipd,'ptmn25':pt,'zaddy25':zaddy,'soliloquy':sol,'nellephant':nell}
labels={
 'hlsl25':['High Level Shader Language','HLSL compute thread group, integer statements and debug printf / CPython WASI'],
 'entrance25':['Entrance','Ground term unification and deterministic forward proofs / CPython WASI'],
 'pipe25':['Pipe','Scoped pipe, skip, stack and loop byte interpreter / CPython WASI'],
 'ipd25':['+/-','Single-instance accumulator and broadcast subset / CPython WASI'],
 'ptmn25':['Portable Turing Machine Notation','PTMN tape simulation / CPython WASI'],
 'zaddy25':['Zaddy','Flat PEG and disjoint tree-to-lines translation / CPython WASI'],
 'soliloquy':['Soliloquy','Single-thread arithmetic, comparisons and register output / CPython WASI'],
 'nellephant':['Nellephant','Byte-array thread pointer, traps and output subset / CPython WASI']}
refs={'hlsl25':'learn.microsoft.com/en-us/windows/win32/direct3dhlsl/printf','entrance25':'Entrance&oldid=93307','pipe25':'Pipe&oldid=120770','ipd25':'%2B/-&oldid=120154','ptmn25':'Portable_Turing_Machine_Notation&oldid=207143','zaddy25':'Zaddy&oldid=174166','soliloquy':'Soliloquy&oldid=195795','nellephant':'Nellephant&oldid=59047'}
def register(reg):
 for n in labels:
  ref=refs[n]
  reg(n,'python',['-B','/tools/spr52025a/'+n+'.py'],tests[n],('esolangs.org/w/index.php?title=' if 'oldid' in ref else '')+ref)
g='.signature t\nnode = Seq(node* body) | A | B\n.rules\nstart @ t.Seq(P) ==> [] P ;\na @ t.A ==> [.line(\'ab\')] ;\nb @ t.B ==> [.line(\'z\'), .line(\'zz\')] ;\n.grammar WORD\nclass Red = 97 ;\ntoken Red = Red ;\nclass Blue = 98 ;\ntoken Blue = Blue ;\nWORD := LIST:p -> t.Seq(p) ;\nLIST := ITEM*:items -> *items ;\nITEM := Blue -> t.B / Red -> t.A ;\n\n'
addr='@0000000000000001\n'
tests={
'hlsl25':[('[numthreads(1,1,1)] void main(){int x=6; printf("%d",x*7);}','42'),('[numthreads(2,1,1)] void main(){printf("hi");}','hihi'),('[numthreads(1,1,1)] void main(){uint a=47; printf("%d",a&15);}','15')],
'entrance25':[('f x = (x, x);\n\nf 3','(3, 3)'),('sw (x,y) = (y,x);\n\nsw (1,2)','(2, 1)'),('eq (x,x) = 1; eq (x,y) = 0;\n\neq (2,3)','0')],
'pipe25':[('<+#-^>\n\nA','B'),('<#-(~^>)\n\nZ','Z'),('[<?(++>)?]\n\nAB','CD')],
'ipd25':[('=+@#=@\n\nC','DD'),('=[--@=]\n\nBCD','@AB'),('++[--]'+'+'*65+'@','A')],
'ptmn25':[('s1:\nv0>65R>sH','A'),('s1:\nv0>65R>s2\ns2:\nv0>66L>s3\ns3:\nv65>67R>sH','CB'),('s1:\nv97>98R>s1\nv0>0R>sH\n\naaa','bbb')],
'zaddy25':[(g+'aba','ab\nz\nzz\nab\n'),(g.replace('97 ;','99 ;')+'cb','ab\nz\nzz\n'),(g.replace('[] P',"[.line('hello')] P")+'a','hello\nab\n')],
'soliloquy':[(addr+'A+A\n'*6+'B+A\n>A','A'),(addr+'A+A\n'*6+'A=B\nA@0000000000000001\n>A',''),(addr+'A+A\n'*5+'A=A\nA@0000000000000001\n>A',' ')],
'nellephant':[("o '01000001\noutput $42",'AB'),('q 0\no $43\n\n128','C'),('a 0 0\no $41\nh 1\no $42','B'),('r 0 1\na 0 1\nq 1\no $44','D')]}
bad={'hlsl25':'[numthreads(1,1,1)] void main(){printf("%d",y);}','entrance25':'f (x,x) = x;\n\nf (0,1)','pipe25':'(+','ipd25':'[+','ptmn25':'s1:\nv0>65R>s2','zaddy25':g+'x','soliloquy':addr+'a+B','nellephant':'q 4'}
