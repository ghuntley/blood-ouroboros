import arc49724a as base
from json import dumps as q
group=17
D='__INSERT_TABLE__'
class Src(str):pass
def digits(i):
 a,b=divmod(i,10)
 return f'add(mul({a:x}(),a()),{b:x}())'
def name(i):return 'V'+format(i,'x')
codes={i:'add('+name(i)+'(),' for i in range(128)}
def part(d):return d.translate(codes)+'0()'+')'*len(d)
def bruh(s):
 assert s.isascii()
 keys=sorted(set(map(ord,s+'0123456789abcdefX')))
 pre=''.join(name(i)+'():outc('+digits(i)+')\n' for i in keys)+'bruh():add('
 a,b=s.split(D)
 p=Src(pre+part(a)+',add('+D+','+part(b)+'))\n')
 p.keys=keys;p.pre=pre;p.left=a;p.right=b;return p
wrap={'bruh58024':bruh}
hosts={}
table={'bruh58024':part}
labels={'bruh58024':['Bruh():bruh()','Ordered function evaluation, checked naturals, ASCII and decimal output / C WASI']}
tests={'bruh58024':[('bruh():out(mul(7(),6()))','42\n'),('double(x):add(x,x)\nbruh():out(sub(double(2()),b()))','0\n'),('A():outc(add(mul(8(),8()),1()))\nbruh():add(A(),out(mod(f(),4())))','A3\n'),('bruh():out(div(c(),3())) ; comment','4\n')]}
bad={'bruh58024':'bruh():X()\nX():out(3())','lml24':base.bad['lml24']}
refs={'bruh58024':'esolangs.org/w/index.php?title=Bruh():bruh()&oldid=176348'}
def register(reg):
 for k,v in tests.items():
  if k=='atl58024':reg(k,'python',['-B','/tools/sky58024atlas.py',k],v,refs[k])
  else:reg(k,'sky58024b',[k],v,refs[k])
 def extend(k,vm,args,v,ref):
  if k=='lml24':reg(k,vm,['-B','/tools/sky58024b.py',k],v+[('let f c = if ord c = 97 then "A" else "" in let g c = "!" in let h s = concmap f s @ "_" @ concmap g s in h "aba"','AA_!!!')],ref)
 base.register(extend)
def atlasmain(code,decl=''):
 return "000100 BEGIN, ATLAS PROGRAM 'RELAY' $\n"+decl+'E'+code+"999999 TERMINATE, ATLAS PROGRAM $\n"
def output(s):
 assert "'" not in s and '\\' not in s and '$' not in s
 return "C'"+s.replace('\n',"',C'\\LF\\',C'")+"'"
def atlas(s):
 assert s.endswith('\n')
 p=Src(atlasmain('500100 OUTPUT, '+output(s[:-1])+",C'\\LF\\' $\n"))
 p.keys=s.keys;p.left=s.left;p.right=s.right
 p.pre,rem=p.split(part(s.left),1)
 p.end=rem.split(part(s.right),1)[1]
 return p
def produce(p):
 from collections import Counter
 freq=Counter(p.left+p.right)
 safe=[chr(i) for i in range(32,127) if chr(i) not in '0123456789abcdefX "\\\'$`']
 slots=sorted(safe,key=lambda c:(freq[c],c))
 alphabet=sorted(set(map(chr,p.keys)))
 # Leave dynamic characters fixed. Give rarely used characters the most expensive strings.
 reserved=set(alphabet)-set(safe)-set('0123456789abcdefX')
 order=sorted(alphabet,key=lambda c:(freq[c],c))
 order=[c for c in order if c not in '0123456789abcdefX']
 mapping=dict(zip(order,sorted(reserved)+slots))
 for c in set(alphabet)-set(order):mapping[c]=c
 assert set(mapping)==set(alphabet) and len(set(mapping.values()))==len(mapping)
 def packed(s):return q(s.translate(str.maketrans(mapping)))
 cases=''.join('if ord c = '+str(ord(mapping[c]))+' then '+q(codes[ord(c)])+' else ' for c in alphabet)
 assert '@' not in p.pre
 pre='let u c = if ord c = 64 then '+q(chr(92))+' else [c] in '
 return pre+'let f c = '+cases+'"" in let g c = ")" in let h s = concmap f s @ "0()" @ concmap g s in concmap u '+q(p.pre.replace(chr(92),'@'))+' @ h '+packed(p.left)+' @ ",add(" @ h "'+D+'" @ "," @ h '+packed(p.right)+' @ '+q(p.end)+'\n'
def branch(expr,op):
 return atlasmain("500100 CALCULATE, 'A' = "+expr+" $\n500110 IF, 'A' "+op+" 42, THEN $\n500120 OUTPUT, C'YES' $\n500130 ELSE $\n500140 OUTPUT, C'NO' $\n500150 END, IF $\n","000110 DECLARE, VARIABLE, 'A' IS INTEGER $\n")
wrap['atl58024']=atlas
hosts['lml24']=produce
table['atl58024']=part
labels['atl58024']=['Abbreviated Test Language for All Systems','ATLAS scalar arithmetic, conditionals, character records / CPython WASI']
refs['atl58024']='pllab.cs.nthu.edu.tw/~cwchen/pub/atlas-jss.pdf#page=5'
tests['atl58024']=[(branch('7 * 6','EQ'),'YES'),(branch('( 30 + 20 ) - 5','LT'),'NO'),(atlasmain("500100 OUTPUT, C'OK',C'\\LF\\' $\n"),'OK\n')]
bad['atl58024']=branch("'B'",'EQ')
