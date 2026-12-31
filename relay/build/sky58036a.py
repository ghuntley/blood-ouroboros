from collections import Counter
import string,json
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
wrap={};dynamic={};parents={};groups={};labels={};tests={};bad={};refs={};extended={}
def machine(group,host,mod,n,name,desc,ref,code,begin,end,samples,negative):
 table={i:code(i) for i in range(128)}
 def emit(s):
  assert s.isascii()
  p=Source(begin+D.join(t.translate(table) for t in s.split(D))+end)
  p.src=s;p.table=table;p.begin=begin;p.end=end
  return p
 wrap[n]=emit
 dynamic[n]=lambda s:s.translate(table)
 groups[n]=group
 labels[n]=[name,desc+' / CPython WASI']
 refs[n]='esolangs.org/w/index.php?oldid='+str(ref) if type(ref)==int else ref
 tests[n]=samples
 bad[n]=negative
 parents[host.__name__]=host
 extended[host.__name__]=(mod,group)
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/sky58036a/run.py',n],tests[n],refs[n])
def extra(reg):
 import importlib
 for key,(mod,g) in extended.items():
  def adapt(n,vm,args,cases,ref):
   if n==key:reg(n,vm,['-B','/tools/sky58036a/'+n+'.py'],cases,ref)
  importlib.import_module(mod).register(adapt)
def parts(p):
 reserved=set(ABC+''.join(p.table.values()))
 pool=[c for c in string.ascii_letters if c not in reserved]
 prefix=[pool.pop() for _ in range(4)]
 codes=pool+[q+c for q in prefix for c in pool]
 count=Counter(p.src.replace(D,'')+ABC)
 tokens={k:t for (k,_),t in zip(count.most_common(),codes)}
 assert len(tokens)==len(count)
 src=D.join(t.translate(str.maketrans(tokens)) for t in p.src.split(D))
 edits=[(k,tokens[k]) for k in ABC]
 edits+=[(tokens[c],p.table[ord(c)]) for c in sorted(tokens,key=lambda c:(-len(tokens[c]),count[c]))]
 return src,edits
def suneido44(p):
 s,edits=parts(p)
 return 's = `'+s+'`\n'+''.join('s = s.Replace(`'+k+'`,`'+v+'`)\n' for k,v in edits)+'Print(`'+p.begin+'` $ s)\n'
# Store a small set of common characters in adjacent cells and restore the
# cursor and cell after each write so the runtime table is position-neutral.
cells=[52,100,56,49,97,88,64,109,44,115,34,121,10,75,128,0]
def stackcode(i):
 j=min(range(len(cells)),key=lambda j:j+abs(cells[j]-i))
 d=i-cells[j]
 return 't'*j+'a'*d+'c'*(-d)+'k'+'c'*d+'a'*(-d)+'s'*j
machine(2,suneido44,'orbit44b','stackbased36','Stack-based language','Bidirectional cell tape with signed increments and ASCII output',206815,stackcode,'t'.join('a'*v for v in cells)+'s'*(len(cells)-1),'\n',[
 ('aaaack',chr(3)),('a'*65+'kt'+'a'*66+'ksak','ABB'),('a'*52+'cckack','22'),('a'*33+'ktk','!\0')],'attq')
def phix(p):
 s,edits=parts(p)
 return 'string text = "'+s+'"\n'+''.join('text = substitute(text,"'+k+'","'+v+'")\n' for k,v in edits)+'puts(1,'+json.dumps(p.begin)+' & text & '+json.dumps(p.end)+')\n'
axis='axis:L zero,one\np0:T zero\np1:T one\n'
def points(n):
 return axis+''.join(f'circle:C p{i-1},p{i-2}\nxs:X circle,axis\np{i}:I xs,one\n' for i in range(2,n+1))
machine(2,phix,'nova39a','calculus36','Calculus Constructio','Euclidean circle and line intersections, lists and Unicode output','github.com/Calculus-Constructio/Calculus-Constructio/tree/ab02bdeea5f49c5428ea0ae311ac17a35e3e5e81',lambda i:'p'+str(i)+',',points(127)+'c:C zero,one\nx:X c,axis\nneg:I x,zero\nvalues:* ','zero\noutput:S values,zero,neg\n',[
 (points(65)+'output:* p65,p10\n','A\n'),('a:NewList one,zero\noutput:Concat a,one\n','\1\0\1'),('p:SwapXY one\noutput:ToList p\n','\0\1'),('p:Line zero,one\nc:Circle one,zero\nh:Intersect c,p\noutput:Transfer h\n','\0\2')],'output:* badvar')
def rascalmpl(p):
 s,edits=parts(p)
 return 'module Relay\nimport IO;\nimport String;\nvoid main() {\nstr text = "'+s+'";\n'+''.join(f'text = replaceAll(text,"{k}","{v}");\n' for i,(k,v) in enumerate(edits))+'println("'+p.begin+'<text>");\n}\n'
def units(n):return '()'*n
def assign(i,x):return '('+units(i)+','+units(x)+')'
def pc(i):return '(,,,('+units(i//10)+')'+units(i%10)+')' if i>=10 else '(,,,'+units(i)+')'
machine(2,rascalmpl,'atlas21c','inparen36','(,)','Nested return-value sums, indexed variables and output expressions',137749,pc,''.join(assign(i,10*i) for i in range(1,13)),'\n',[
 ('(,,()())','2\n'),('((),()()())(,,(())())','4\n'),('(,,(),,,,()()())','1\n'),('(,,,{}'.format(units(65))+')','A')],'(,,,,,,,)')
def mqlfive(p):
 s,edits=parts(p)
 return 'void OnStart() { string v="'+s+'";\n'+''.join('StringReplace(v,"'+k+'",'+json.dumps(v)+');\n' for k,v in edits)+'Print('+json.dumps(p.begin)+'+v); }\n'
def oyacode(i):
 digits=format(i,'07b')
 return '\nO\\'+digits[0]+''.join('Oo'+c for c in digits[1:])+'x'
oyarule='#AoB->A+AA+B'
machine(4,mqlfive,'orbit54a','oya36','Oya','Column-aligned variable arithmetic, custom binary operations and Unicode output',156994,oyacode,oyarule.rjust(22),'\n',[
 ('#S&S->0\n S\\1S+1\n   S*Sx','\x04'),(oyarule+'\n  O\\1Oo1Oo0x','\x06'),('#S&S->0\nS\\1S?1x\n   S?0x','\x01\x00'),('#S&S->0\nS\\1S+1x\nS+1S*Sx','\x02\t')],'S\\1x')
def nemerle(p):
 s,edits=parts(p)
 return 'class MainClass { static Main() : void { def t = "'+s+'"; System.Console.WriteLine("q"+t'+''.join('.Replace("'+k+'",'+json.dumps(v)+')' for k,v in edits)+'); } }\n'
directions='⇖⇓⇐⇒⇘⇙⇗⇑'
def nocode(i):
 n,r=divmod(i,7)
 return 'b'+directions[r]+'b⇑d'*n+'s'
machine(4,nemerle,'atlas54b','nocent36','Nocent','Directional digit stack, negation, addition and ASCII output',169756,nocode,'q','\n',[
 ('qb⇑b⇘dI','11'),('qzb⇗b⇓dI','-5'),('qb⇓‐b⇙ds','\r'),('qb⇑b⇑d‐I','8')],'qds')
