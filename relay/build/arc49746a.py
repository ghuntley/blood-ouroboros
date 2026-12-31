import re,json
D='__INSERT_TABLE__'
class P(str):pass
def table(x):return x.translate(dict(enumerate('p'+chr(i) for i in range(128))))
def tag(x):
 assert x.isascii() and '\n' not in x and '\r' not in x
 y=P('fill:a2('+D.join(table(t) for t in x.split(D))+'#)\nprint:p2!()')
 y.value=x
 return y
def div(x):
 parts=re.split('(")',x.value)
 calls=['Pair(34)' if p=='"' else 'Pair("'+p+'")' for p in parts if p]
 return 'Put=?@;Pair=?112+?@;(Put("fill:a2(")+'+'+'.join(calls)+'+Put("#)")+?10+Put("print:p2!()"))/0'
def fish(x):return '"'+x.replace('"','"67*8-"')+'"r(o)'
def asm(x):
 return 'main segment\n'+''.join('duc '+str(ord(t))+'\n' if t in ('"','\n','\r') else 'dst "'+t+'"\n' for t in re.split('(["\n\r])',x) if t)+'qt\nmain ends'
def nym(x):return 'import crystal\nfunc example() -> Void {\n    crystal.manifest('+json.dumps(x,ensure_ascii=False)+')\n}\n'
def directory(x):
 # Reconstruct using a computed first character, variable-length middle and last byte.
 assert x.isascii() and D not in x[:1]+x[-1:]
 return json.dumps({'code.dir':'add lhs rhs > first\nchr first\ncat body\ntail one end','lhs':str(ord(x[0])-1),'rhs':'1','body':x[1:-1],'one':'1','end':'X'+x[-1]},separators=(',',':'))
wrap={'tag46':tag,'divzeros':div,'fish1arc':fish,'assembliera':asm,'nymya':nym,'dir46':directory}
labels={};controls={};refs={};bad={}
def add(k,n,r,desc,ts,neg):
 labels[k]=[n,desc+' / CPython WASI']
 refs[k]='esolangs.org/w/index.php?title='+n+'&oldid='+str(r)
 controls[k]=ts;bad[k]=neg
def tagged(s):return 'fill:a2('+s+'#)\nprint:p2!()'
add('tag46','Tag',51383,'Variable deletion Post tag machine',[(tagged('pHpI'),'HI'),('seed:a2(bbbb)\nexpand:b2(pA)\nshow:p2!()','AA'),('init:a2(xABC#)\nshow:x4!()','ABC'),('start:a2(bXX)\nmore:b3(pc#)\nshow:p2!()','c')],'bad:a0()')
add('divzeros','Divzeros',156665,'Expression functions and mapped character parameters',[
 ('?(6*7)/0','*'),('Next=?(@+1);Next("AB")/0','BC'),('Emit=?33+?@;Emit("xy")/0','!x!y'),('Out=?@;(Out("Hi")+?10)/0','Hi\n')],'??')
add('fish1arc','1Fish',182674,'One-dimensional numeric stack and control flow',[
 ('67*n','42'),('1{"A"o}0{"B"o}','A'),('"Well"r(o)','Well'),('86*1+o','1')],'n')
def prog(s):return 'main segment\n'+s+'\nqt\nmain ends'
add('assembliera','Assembliera',192909,'Register arithmetic and output segment',[(prog('mov AX, 6\nmul AX, 7\ndis AX'),'42'),(prog('mov BX, 66\nsub BX, 1\nduc BX'),'A'),(prog('mov AX, 17\nmod AX, 3\ndis AX\ndst "!"'),'2!')],prog('dis BAD'))
def nm(x):return 'import ml\nimport crystal\nfunc example() -> Void {\n'+x+'\n}'
add('nymya','Nymya',170419,'Tensor indexing, variable and manifest expressions',[(nm('var a = ml.classical.Tensor(1, 2)\na.set_value(0, 1, 42)\ncrystal.manifest("Value=" + a.get_value(0, 1))'),'Value=42'),(nm('var x = 6\ncrystal.manifest(x + 7)'),'13'),(nm('var s = "A"\ncrystal.manifest(s + "B")'),'AB')],nm('crystal.manifest(missing)'))
add('dir46','Dir',150456,'In-memory directory commands with JSON transport',[(json.dumps({'code.dir':'mul a b','a':'7','b':'6'}),'42'),(json.dumps({'code.dir':'len a > n\nadd n n','a':'AB'}),'4'),(json.dumps({'code.dir':'head x text > out\ntail x text >> out\ncat out','x':'2','text':'Apple'}),'Aple')],'{"code.dir":"cat missing"}')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc49746a/main.py',k],controls[k],refs[k])
