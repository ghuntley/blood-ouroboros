from collections import Counter
import heapq,string
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
def routes():
 # Every cell in a straight row decrements or scales the register.
 found={};todo=[(0,'',0)]
 while todo:
  _,code,x=heapq.heappop(todo)
  if x in found:continue
  found[x]='*0'+code+'!'
  for step,v in [(' ',x-1)]+[('*'+str(i),x*i) for i in range(2,10)]:
   heapq.heappush(todo,(len(code+step),code+step,v%256))
 return found
paths=routes()
def table(d):return d.translate(paths)
class Frame(str):pass
def encoded(raw,x):
 p=Frame(x);p.original=getattr(raw,'original',raw);return p
def mash(s):
 assert s.isascii()
 return encoded(s,D.join(map(table,s.split(D))))
def man(s):
 assert not set('()')&set(s)
 return encoded(s,'++-P('+s+')')
def lit(x):return "'"+x.replace("'","''")+"'"
def feniprogram(lines):return 'process Main() private string s; begin '+''.join(lines)+'end\n'
def fenix(t):
 assert t.endswith('\n')
 if D not in t:return feniprogram(['say('+lit(t[:-1])+');'])
 raw=t.original
 prefix,suffix=t[:-1].split(mash(raw))
 counts=Counter(raw.replace(D,'')+abc)
 # Lower-case static keys avoid both table and generated instructions.
 alphabet='ghijklmnopqrstuvwyz'
 keys=dict(zip(abc,'ABCDEFGHIJKLMNOPQ'))
 for c in counts:
  if c not in keys:keys[c]='R'+alphabet[len(keys)//len(alphabet)]+alphabet[len(keys)%len(alphabet)]
 text=D.join(u.translate(str.maketrans(keys)) for u in raw.split(D))
 rules=[(c,keys[c]) for c in abc]+[(key,paths[ord(c)]) for c,key in keys.items()]
 lines=['s='+lit(text)+';']
 for x,y in rules:lines.append('s=regex_replace('+lit(x)+','+lit(y)+',s);')
 lines.append('say('+lit(prefix)+'+s+'+lit(suffix)+');')
 return feniprogram(lines)
def svl(s):
 assert not set("'\\")&set(s)
 return encoded(s,"write['{}', '"+s+"'];\n")
wrap=dict(svl50=svl,fenix50=fenix,manuever50=man,masheen50=mash)
import time
spec={
'masheen50':('Masheen','Grid, directional arithmetic and byte output','esolangs.org/w/index.php?title=Masheen&oldid=172580',[('1\n \n!',chr(1)),(' *9*9*8!',chr(120)),('  *9/3*8*4!',chr(64)),('1\n \n*\n9\n!',chr(9))],'*?'),
'manuever50':('Manuever','Counter, messages and calendar commands','esolangs.org/w/index.php?title=Manuever&oldid=186714',[('++P(countdown)-H','countdownHello, World!'),('P(hello)P( there)','hello there'),('6',str(time.gmtime().tm_year-6))],'P(broken'),
'fenix50':('Fenix Project','Main process with scalar functions, regex replacement and SAY','deb.debian.org/debian/pool/main/f/fenix/fenix_0.92a.dfsg1.orig.tar.gz',[(feniprogram(["s=ucase('abc');","say(substr(s,1,2));"]),'BC\n'),(feniprogram(["say(chr(asc('A')+1));"]),'B\n'),(feniprogram(["say(regex_replace('a','u','banana'));"]),'bunun u\n'.replace(' ',''))],'process Main() begin say(missing); end'),
'svl50':('SVL','Scalar commands, variables, formatting and arithmetic','github.com/exeResearch/code/tree/277b7a72592c909cd9b1bea747dbff3bf1a11d4e/SVLutilities',[("local x; x=8; write['{}',x*7];",'56'),("write['{} and {}', 17-3, 4+1];",'14 and 5'),("write['name: {}\\n','test'];",'name: test\n')],"write['{}'];")}
labels={k:[n,t+' / CPython WASI'] for k,(n,t,*_) in spec.items()}
bad={k:x[-1] for k,x in spec.items()}
def register(reg):
 for k,(name,desc,link,tests,negative) in spec.items():
  trial='test\n' if k=='fenix50' else 'test'
  reg(k,'python',['-B','/tools/sky58050a/'+k+'.py'],tests+[(wrap[k](trial),trial)],link)
