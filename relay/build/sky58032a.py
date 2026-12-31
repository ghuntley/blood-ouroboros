import collections,json,string
import sun56017a as ir
D=ir.D;abc=ir.A;q=json.dumps
class Src(str):pass
def annotate(x,raw):
 t=Src(x);t.raw=raw;return t
def convert(x,codes):
 return D.join(part.translate(codes) for part in x.split(D))
# Match the first bit with the counted body of a queue loop.
def qoob(s):
 assert s.startswith('010101') and set(s.replace(D,''))==set('01')
 return annotate('10[0]'+s[1:],s.raw)
grid=[']1011','10101','[0110','10101','11010']
first='+/+/v>^v-'
last='<^v^v^v^+-+\n'+'\n'.join(' '.join(row) for row in grid)
def corner(s):return ir.convert(s.raw,ir.path,first,last)
def qmake(s):
 body,rules=ir.compress(s.raw,ir.path)
 return 'msg = "'+body+'"\n'+''.join('msg = $$replace(msg,"'+a+'","'+b+'")\n' for a,b in rules)+'log("'+first+'$$'+'{msg}'+last.translate(ir.atlas26c.table)+'")\n'
def arithmetic():
 best={1:'#',0:'##^-'}
 for n in range(2,128):
  opts=[]
  for i in range(1,n):
   for op,k in [('+',n-i),('*',n//i if i>1 and n%i==0 else 0)]:
    if not k:continue
    opts.append(best[i]+('^V' if i==k else best[k])+'^'+op)
  best[n]=min(opts,key=len)
 return {i:v+'^U' for i,v in best.items()}
ak=arithmetic()
def akdr(s):
 assert s.isascii()
 return annotate(convert(s,ak)+'\n',s)
def encode(s,codes,avoid=''):
 freq=collections.Counter(s.replace(D,'')+abc)
 pool=[c for c in string.ascii_letters+'!#%&()*+,-./:;<=>?@^_~' if c not in abc+avoid+''.join(codes.values())]
 assert len(pool)>14
 keys=pool[:-7]+[a+b for a in pool[-7:] for b in pool[:-7]]
 mapping=dict(zip((c for c,n in freq.most_common()),keys));assert len(mapping)==len(freq)
 trans={ord(c):k for c,k in mapping.items() if c not in abc}
 steps=[(c,mapping[c]) for c in abc]+[(k,codes[ord(c)]) for c,k in reversed(mapping.items())]
 return convert(s,trans),steps
def gurindam(s):
 body,pairs=encode(s.raw,ak)
 return "cakap('"+body+"'"+''.join(".ganti('"+k+"','"+v+"')" for k,v in pairs)+")\n"
def var(i):return str(abc.index(chr(i))) if chr(i) in abc else 'v'+str(i)
def selection(i):return "Let's talk about "+var(i)+'. See? '
foodcodes={i:selection(i) for i in [*range(1,128),ord('⌡')]}
def airline(s):
 assert set(map(ord,s))<=foodcodes.keys()
 header=''
 for i in foodcodes:
  header+="What's the deal with "+var(i)+"? "
  if i==ord('⌡'):
   for bit in bin(i)[3:]:
    header+="It's kinda like "+var(i)+". "
    if bit=='1':header+="It's kinda like "+var(1)+". "
  elif i>1:header+="It's kinda like "+var(i-1)+". "
 t=annotate(header+convert(s,foodcodes),s);t.start=header
 return t
def santa(s):
 f=s.raw
 body,pairs=encode(f.raw,foodcodes)
 expr=q(body)
 for a,b in pairs:expr='replace('+q(a)+','+q(spaced(b) if b.endswith('See? ') else b)+','+expr+')'
 return 'puts('+q('">[.]#@> '+spaced(f.start))+' + '+expr+' + '+q('#"')+');\n'
def grasp(s):
 # DOT representation of the labeled multidigraph.
 assert s.isascii()
 return 'digraph G{p[label="puts"];m[label="grasp:main"];x[label='+q(s)+'];z[label=0];p->m[label="name"];p->x[label="in"];p->z[label="nl"];}\n'
def spaced(d):return d.replace('', ' ')[1:]
def lingu(s):
 assert not set(s).intersection('>#@<^')
 return annotate('">[.]#@> '+D.join(map(spaced,s.split(D)))+'#"\n',s)
wrap={'qoob32':qoob,'ak32':akdr,'food32':airline,'grasp32':grasp,'lingu32':lingu}
hosts={'corner56017':corner,'qmake':qmake,'gurindam':gurindam,'santalang':santa}
dynamic=set(wrap)
def table(d,k):
 if k=='qoob32':return ir.table(d,'irma56017')
 if k=='lingu32':return d.translate({i:spaced(t) for i,t in foodcodes.items()})
 return d.translate({'ak32':ak,'food32':foodcodes}.get(k,{}))
labels={};bad={};tests={};refs={}
def define(k,name,page,rev,desc,good,neg):
 labels[k]=[name,desc+' / independent C WASI']
 refs[k]='esolangs.org/w/index.php?title='+page+'&oldid='+str(rev)
 tests[k]=good;bad[k]=neg
def register(reg):
 for k in wrap:reg(k,'sky58032a',[k],tests[k],refs[k])
def graph(expr):
 return 'digraph G{m[label="grasp:main"];p->m[label="name"];'+expr+'}'
define('qoob32','Qoob','Qoob',158592,'Bit queue and dequeue loops',[('110[10]','1010'),('0[1]01','01'),('1100[[11]]','11')],['0[','x'])
define('ak32','Akdrfsbathnede knem','Akdrfsbathnede_knem',158279,'Seven stacks and carried arithmetic',[('##^+^V^*^O','4'),('#^<v#^+^>v^O','2'),('##^-^U','\0')],['+','#U'])
define('food32','Airline Food','Airline_Food',177379,'Named variables and stack pointer',[("What's the deal with x? It's kinda like x. Just like x. See?",'\4'),("You ever notice a? What's the deal with b? Not like a. So... See? Moving on... Um, See?",'\1'),("What's the deal with a? You ever notice b? Yeah, It's kinda like a. See?",'\2')],['See?',"What's the deal with x? Not like y."])
define('grasp32','Grasp','Grasp',41518,'DOT graphs and numeric nodes',[(graph('p[label="puts"];p->a[label="in"];a[label="hi"];'),'hi\n'),(graph('p[label="putc"];p->a[label="in"];a[label=65];'),'A'),(graph('p[label="mul"];a[label=8];p->a[label="arg"];p->a[label="arg"];p->x[label="out"];x[label=0];p->b[label="next"];b[label="putc"];b->x[label="in"];'),'@')],['digraph G{}',graph('p[label="putc"];')])
define('lingu32','ʟɐä̯ɴɢʁɥɪɖʐ','%CA%9F%C9%90%C3%A4%CC%AF%C9%B4%C9%A2%CA%81%C9%A5%C9%AA%C9%96%CA%90',120689,'Two pointers and conditional insertion',[('">.>#"','#'),('">[.]#@> a b #"','ab'),('"..."','...')],['x','"@"'])
