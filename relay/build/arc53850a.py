import json,string
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
bases=[48,52,56,88,97,101]
def push(i):return '7'*(i//7)+str(i%7)+'+'*(i//7)
def op(i):
 for j,b in enumerate(bases):
  if b<=i<b+7:return str(j)+'@'+('' if i==b else str(i-b)+'+')+'!'
 return push(i)+'!'
start=''.join(push(b) for b in reversed(bases))
def stackowey(s):
 assert s.isascii()
 p=Program(start+D.join(''.join(map(op,x.encode())) for x in s.split(D))+'9')
 p.origin=s
 return p
import string
def key(i):
 return string.ascii_lowercase[abc.index(chr(i))] if chr(i) in abc else 'm'+str(i)
def call(i):return key(i)+'[0];'
pre='![STDIO]=V,IN,OUT\n!!put{OUT.V=!1;do*@OUT;}\n'
def superpar(s):
 if not hasattr(s,'origin'):return pre+'{'+''.join('put['+str(i)+'];' for i in s.encode())+'~*~;}\n'
 q=s.origin
 def raw(t):return ''.join('put['+str(i)+'];' for i in t.encode())
 macros=''.join('!!'+key(i)+'{'+raw(op(i))+'}\n' for i in sorted(set((q.replace(D,'')+abc).encode())))
 return pre+macros+'{'+raw(start)+D.join(''.join(map(call,x.encode())) for x in q.split(D))+raw('9')+'~*~;}\n'
def aimms(s):
 assert s.endswith('\n')
 q=json.dumps
 items=[]
 for line in s[:-1].split('\n'):
  if D not in line:items.append(q(line))
  else:
   a,b=line.split(D)
   expr=q(D)
   for c in abc[10:]+abc[:10]:
    expr='FindReplaceStrings('+expr+','+q(c)+','+q(key(ord(c)).upper()+'[R];')+')'
   expr='FindReplaceStrings(StringToLower('+expr+'),"r","0")'
   items.extend([q(a),expr,q(b)])
  items.append('/')
 return 'PUT '+', '.join(items)+';\n'
def table(d,k):
 if k=='aimms50':return d
 return d.translate({ord(c):(call if k=='superpar50' else op)(ord(c)) for c in abc})
wrap=dict(aimms50=aimms,superpar50=superpar,stackowey50=stackowey)
labels={'aimms50':['AIMMS','Stream PUT and string expressions / CPython WASI'],'superpar50':['SuperPar','STDIO, numeric expressions and words / CPython WASI'],'stackowey50':['Stackowey','Single-row stack arithmetic subset / QuickJS WASI']}
tests={
'aimms50':[('PUT "abc":>4:2, /;','  ab\n'),('PUT StringToLower("HELLO"), /;','hello\n'),('PUT FindReplaceStrings("27-27","27","42"), /;','42-42\n')],
'superpar50':[(pre+'{put[60:5];~*~;}','A'),(pre+'{OUT.V=70.4;do*@OUT;~*~;}','B'),(pre+'!!twice{put[!1];put[!1];}\n{twice[67];~*~;}','CC')],
'stackowey50':[('34+!9',chr(7)),('41^0@!!9',chr(5)*2),('122=!9',chr(3))]}
bad=dict(aimms50='PUT f("hello");',superpar50=pre+'{missing[123];~*~;}',stackowey50='!9')
refs=dict(aimms50='documentation.aimms.com/language-reference/data-communication-components/text-reports-and-output-listing/the-put-statement.html',superpar50='esolangs.org/w/index.php?title=SuperPar&oldid=43463',stackowey50='esolangs.org/w/index.php?title=Stackowey&oldid=207422')
def register(reg):
 for k,f in wrap.items():
  vm='qjs' if k=='stackowey50' else 'python'
  args=['--std','--script','/tools/arc53850a/'+k+'.js'] if vm=='qjs' else ['-B','/tools/arc53850a/'+k+'.py']
  reg(k,vm,args,tests[k]+[(f('test\n'),'test\n')],refs[k])
def lat(p):
 import spr52050a as v,collections
 if not hasattr(p,'payload') or len(p.payload)<2000:return v.lat(p)
 x=p.payload
 counts=collections.Counter(x.replace(D,'')+abc)
 fixed={c:c for c in abc}
 pool=iter(c for c in string.ascii_letters+'_'+string.punctuation+'\n' if c not in abc+'Z' and c!='_')
 for c,n in counts.most_common():
  if c not in fixed:fixed[c]=next(pool)
 raw=D.join(z.translate(str.maketrans(fixed)) for z in x.split(D))
 assert raw.count(D)==1 and 'Z' not in raw
 rows=['if c == '+json.dumps(fixed[c])+' { io.print('+json.dumps(v.cmd(ord(c)))+') }' for c in sorted(fixed)]
 prog=v.latcode('io.print('+json.dumps(v.prefix)+')','let text: str = '+json.dumps(raw.replace(D,'Z'+D)),'for c in text {',*rows,'}','io.println("")')
 t=v.Program(prog);t.lead='Z'
 return t
