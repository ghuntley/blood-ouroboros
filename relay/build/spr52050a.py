import json
D='__INSERT_TABLE__'
class Program(str):pass
def fbf(s):
 assert s.isascii()
 out=['#LINEMODE LINUX']
 for line in s.splitlines(True):
  x=line.removesuffix('\n')
  assert x==x.rstrip() and '\r' not in x
  if x:out.append('MSG '+x)
  if line.endswith('\n'):out.append('LINE')
 return '\n'.join(out)+'\n'
def adj(n):return ('[' if n>=0 else ']')*abs(n)
def cmd(i):
 side='T' if i<73 else ''
 n=i-(51 if side else 99)
 return side+adj(n)+'!'+adj(-n)+side
prefix='1'*51+'l'+'1'*48+'l'
mapping={i:cmd(i) for i in range(128)}
def vertical(s):
 assert s.isascii()
 p=Program(prefix+D.join(x.translate(mapping) for x in s.split(D))+'\n')
 p.payload=s
 return p
import re
def latcode(*lines):
 return '\n'.join(['module examples.relay','import io','fn main() {',*lines,'}','main()',''])
def lat(p):
 if not hasattr(p,'payload'):return latcode('io.print('+json.dumps(p)+')')
 s=p.payload
 alphabet=set(s.replace(D,'0123456789abcdefX'))
 omitted="Z"
 assert omitted not in alphabet
 code=latcode('io.print('+json.dumps(prefix)+')','let text: str = '+json.dumps(s.replace(D,omitted+D)),'for c in text {',*['if c == '+json.dumps(c)+' { io.print('+json.dumps(cmd(ord(c)))+') }' for c in sorted(alphabet)],'}','io.println("")')
 v=Program(code);v.lead=omitted
 return v
def encoded(s):
 def number(n):
  if n==0:return 'g'
  if n<6:return '1aI'+'h'*n+'E'
  a=int(n**.5);b,k=divmod(n,a)
  p='2abI1aI'+'h'*a+'E1aI'+'h'*b+'EE'
  return '1aI'+p+'h'*k+'E' if k else p
 return ''.join(str(len(v))+v if v.isidentifier() else 'K'+number(ord(v)) for v in re.findall(r'[a-zA-Z_]\w*|.',s,re.S))
def typeid(s):
 if D not in s:return 'N'+encoded(s)+'E\n'
 x,y=s.split(D)
 t=Program('N'+encoded(x[:-1])+D+encoded(y)+'E\n')
 t.lead=s.lead
 return t
def plukcode(*lines):return '\n'.join(['class test.Relay : Application','{','override void Main()','{',*lines,'}','}',''])
def pluk(s):
 if D not in s:return plukcode('Write('+json.dumps(s)+');')
 x,y=s.split(D)
 return plukcode('string data = "'+s.lead+D+'";','Write('+json.dumps(x)+' + data.Length + data + '+json.dumps(y)+');')
def table(d,k):
 if k=='vertical50':return d.translate(mapping)
 if k=='typeid50':return str(len(d)+1)+"Z"+d
 return d
wrap=dict(vertical50=vertical,fbf50=fbf,pluk50=pluk,typeid50=typeid,lat50=lat)
labels={k:[n,t+' / '+('QuickJS' if k=='vertical50' else 'CPython')+' WASI'] for k,n,t in [
 ('vertical50','Vertical','Single register and stack, post-tested loops'),
 ('fbf50','FuckBrainfuck','FBF 1.7.x byte assignment and arithmetic'),
 ('pluk50','Pluk','Application methods, string properties and output'),
 ('typeid50','Typeid','Type expressions, templates and indirect stack evaluation'),
 ('lat50','Lateralus','Variable, iteration and string output subset')]}
examples={
'vertical50':[('111l/1]\\l!',chr(6)),('1'*65+'l[!]!','BA'),('1'*65+'l1lT!I!','AB')],
'fbf50':[('#DIM A\nSET A 65\nINC A 1\nPRINT A','B'),('#DIM A\nMULTI 6 11 A\nDEC A 1\nPRINT A','A'),('#DIM X\nADD 31 2 X\nPRINT X','!')],
'pluk50':[(plukcode('string x = "abc";','WriteLine("size=" + x.Length);'),'size=3\n'),(plukcode('string word = "pluk";','Write(word.SubString(1, 2));'),'lu'),(plukcode('Write("a" + "b");'),'ab')],
'typeid50':[('R1aIhhhhhE','5'),('R2abI1aIhhhE1aIhhhhEE','12'),('NPhPhRiE','2')],
'lat50':[(latcode('let s: str = "abc"','io.println("x" + s)'),'xabc\n'),(latcode('let s: str = "aabb"','for x in s {','if x == "b" { io.print("yes") }','}'),'yesyes'),(latcode('let s: str = "xy"','for x in s {','if x == "x" { io.print("123") }','if x == "y" { io.print("456") }','}'),'123456')]}
refs=dict(vertical50='esolangs.org/w/index.php?title=Vertical&oldid=81468',fbf50='github.com/esovm/FuckBrainFuck/blob/d2b303dc2b355b8f2835c72ca9e45c1f29b5a1fe/FBF%20Documentation.txt',typeid50='esolangs.org/w/index.php?title=Typeid&oldid=189443',pluk50='github.com/bartwe/plukc/tree/be9fd506ab72c6c863b585b51593af23f9733808',lat50='github.com/bad-antics/lateralus-lang/tree/1efa49d8ebf32e6965ca3330d6037d3f5064e594')
bad={k:'?' for k in wrap}
bad['vertical50']='/'
def register(reg):
 for k,f in wrap.items():
  runtime='qjs' if k=='vertical50' else 'python'
  args=['-B','/tools/spr52050a/'+k+'.py'] if runtime=='python' else ['--std','--script','/tools/spr52050a/'+k+'.js']
  reg(k,runtime,args,examples[k]+[(f('test\n'),'test\n')],refs[k])
