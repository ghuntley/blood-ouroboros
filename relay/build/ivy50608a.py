import json,re
import arc49716a,arc49762a,atlas10c,atlas10g
D='__INSERT_TABLE__'
def store(s):
 return s.translate({i:'~'+chr(i)+'=' for i in range(128)})
def g2(s):return s.translate({i:str(i)+'s46s ' for i in range(128)})
def encode(d,name):
 if name in ('ivygeom','ivymark','ivybeads'):return arc49716a.enc(d,'usera')
 if name=='ivytilde':return store(arc49762a.enc(d))
 if name=='ivyvm':return ''.join(str(ord(c))+'.' for c in d)
 if name in ('ivyxj','functionxy'):return g2(d)
 raise ValueError(name)
class Program(str):pass
def vm(s):
 assert not any(c.isspace() for c in s)
 p=Program('= '+s)
 p.payload=s.target
 return p
def xj(s):
 assert s.startswith('= ') and s.payload.isascii()
 p=Program('61s 32s '+D.join(g2(t) for t in s.payload.split(D)))
 p.payload=s.payload
 return p
def golfer(s):
 prefix='function relay()\n`"61s 32s '
 def literal(t):return atlas10c.nogolfersland(t)[:-1].replace(chr(96),chr(34)+'86*2*'+chr(34))
 body=atlas10c.nogolfersland(s.ael.payload)
 assert body.endswith('r{,}\n')
 return literal(prefix)+body[:-5]+'r{." s64s",,,,,}'+atlas10c.nogolfersland('"\n')
def geom(s):
 assert ')' not in s and '(' not in s
 return '('+s+')'
def mark(s):
 return 'Mark(down)\nGolf(up, '+json.dumps(s)+')\nEnd\n'
def beads(s):
 assert s.endswith('\n')
 return 'beads 1 program Relay\ncalc main_init\n'+''.join('    log '+json.dumps(line)+'\n' for line in s.splitlines())
def cf(s):
 def emit(t):
  return ''.join(('printf("%c",'+str(ord(x))+'); ' if x in ('"','\n','\\') else 'printf("%s","'+x+'"); ') for x in re.findall(r'[^"\n\\]+|.',t,re.S))
 p,q=s.split(D)
 body=arc49716a.cfa(D)
 return body.replace('printf("%s",""); ',emit(p),1).replace('printf("%s",""); ',emit(q),1)
def tilde(s):
 p=Program(D.join(store(t) for t in s.split(D)));p.target=s;return p
def unasm(s):
 code=arc49762a.unasm(s.target)
 return code.replace('MOV R1, #a','MOV R6, #126\nMOV R7, #61\nMOV R1, #a').replace('WRITE R','WRITE R6\nWRITE R').replace('WRITE R2\n','WRITE R2\nWRITE R7\n').replace('WRITE R3\n','WRITE R3\nWRITE R7\n').replace('WRITE R4\n','WRITE R4\nWRITE R7\n').replace('WRITE R5\n','WRITE R5\nWRITE R7\n')
wrap={'ivyvm':vm,'ivyxj':xj,'ivygeom':geom,'ivymark':mark,'ivybeads':beads,'ivytilde':tilde}
overrides={'nogolfersland':golfer,'cforall':cf,'unasm62':unasm}
windows={2:'nogolfersland functionxy ivyxj ivyvm ael',17:'cforall ivybeads ivymark ivygeom usera',21:'unasm62 ivytilde stonck62'}
labels={
 'ivyxj':['Xjansk','Stack arithmetic, skip and text output subset / CPython WASI'],
 'ivyvm':['V--','Token print, variables and arithmetic subset / CPython WASI'],
 'ivybeads':['Beads','Calculation and logging subset / CPython WASI'],
 'ivymark':['Mark','Simple Mark board, tape and console subset / CPython WASI'],
 'ivygeom':['Geometry','Point coordinates, distance and annotation subset / CPython WASI'],
 'ivytilde':['~-=+','ASCII stack arithmetic / CPython WASI']}
refs={k:'esolangs.org/w/index.php?title='+title+'&oldid='+rev for k,title,rev in [
 ('ivyxj','Xjansk','93731'),('ivyvm','V--','46067'),('ivymark','Mark','152564'),('ivygeom','Geometry','154312'),('ivytilde','~-%3D%2B','182769')]}
refs['ivybeads']='rosettacode.org/wiki/Factorial?oldid=423621#Beads'
def dist(a,b,x,y):
 return f'●<sub>{a}</sub><{x}|{y}>●<sub>{b}</sub>o[<sup>●<sub>{a}</sub></sup><sub>●<sub>{b}</sub></sub>|]'
h='beads 1 program Relay\ncalc main_init\n'
tests={
 'ivyxj':[('72s 105s ','Hi'),('6a7nnn s','42'),('4a3n s','7'),('0xs65s ','A')],
 'ivyvm':[('= Hello,World!','Hello,World!'),('& . &a 12\n= &a','12'),('# + 3 5','{ 3 + 5 $ 8 }'),('& . &b 7\n# * &b 6','{ 7 * 6 $ 42 }')],
 'ivybeads':[(h+'    log "hello"','hello\n'),(h+'    log to_str(5, base:2)','101\n'),(h+'    var total = 1\n    loop from:2 to:5 index:ix\n        total = ix * total\n    log to_str(total)','120\n')],
 'ivymark':[(mark('hello'),'hello'),('Mark(right) Tape(up) Tape(up) Console(right) End','2'),('Mark(right) Constant(up, 64) Tape(up) Turn(down)\ne e e Console(up)\ne e e End','A'),('Mark(right) Tape(up) Conditional End Console(right) End','1')],
 'ivygeom':[('(Hello, World!)','Hello, World!'),(dist('a','b',3,4),'5'),('(d=)'+dist('x','y',-5,12),'d=13')],
 'ivytilde':[('~H=~i=','Hi'),('~ ~!+=','A'),('~C~\x02-+=','A'),('~a==','aa')]}
negative={'ivyxj':('s','IndexError'),'ivyvm':('= two words','single token'),'ivybeads':(h+'    nonsense','statement'),'ivymark':('End','missing Mark'),'ivygeom':('(oops','geometry token'),'ivytilde':('~','missing literal')}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50608a/run.py',k],tests[k],refs[k])
