from collections import Counter
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def expand(s,f):return s.translate({ord(c):f(c) for c in set(s)})
def ordering(raw):return A+''.join(c for c,n in Counter(raw.replace(D,'')).most_common() if c not in A)
def move(i):return '>'*i+'<'*(-i)
def jb(i):return move(i-8)+'!'+move(8-i)
def lf(s):return ''.join(c+'\n' for c in s)
def init(chars):
 assert all(0<ord(c)<256 for c in chars)
 return ''.join('~'*((int(i>0)-ord(c))%256)+'\\'+'~'*(ord(c)-1)+'>' for i,c in enumerate(chars))+move(8-len(chars))
def formatcode(raw,tab):
 return D.join(x.translate(str.maketrans(tab)) for x in raw.split(D))
def jbf(raw):
 chars=ordering(raw)
 p=Program(lf(init(chars))+formatcode(raw,{c:lf(jb(i)) for i,c in enumerate(chars)}));p.raw=raw
 return p
def sd(i):
 n=i-8
 return '.'*n+'/./--'+'.'*n+'++' if n>=0 else '--'+'.'*(-n)+'++/./'+'.'*(-n)
def start(chars):
 code=['+'*33+'/+/'];last=0
 for c in init(chars)+'>':
    n=ord(c)-last;last=ord(c);code.append('+'*n+'-'*(-n)+'.')
 return ''.join(code)[:-1]
def sdac(s):
 chars=ordering(s.raw)
 p=Program(start(chars)+formatcode(s.raw,{c:sd(i) for i,c in enumerate(chars)})+'\n');p.raw=s.raw
 return p
def urbi(s):
 chars=ordering(s.raw)
 keys='ghijklmnopqrstuvwxyzABCEFHIJLMNOPQRSTUVWZ'
 mp=dict(zip(chars,[p+c for p in ('',':','~') for c in keys]))
 # Two-character symbols must expand before shorter ones.
 text=formatcode(s.raw,mp)
 boot=start(chars)
 rules=[(c,mp[c]) for c in A]+[(mp[c],sd(i)) for i,c in reversed(list(enumerate(chars)))]
 code=['{var text="'+text+'";']
 for c,v in rules:code.append('text=text.replace("'+c+'","'+v+'");')
 for c,t in zip('+-.','PMT'):boot=boot.replace(c*16,t)
 code.append('var boot="'+boot+'";')
 for c,t in zip('+-.','PMT'):code.append('boot=boot.replace("'+t+'","'+c*16+'");')
 return ''.join(code)+'echo(boot+text);};\n'
def dyn(d,k):
 return expand(d,lambda c:lf(jb(A.index(c))) if k=='jbf14' else sd(A.index(c)))
wrap={'sdac14':sdac,'jbf14':jbf}
prior={'urbiscript':urbi}
names={'sdac14':'Sdac2','jbf14':'JBFM7L'}
ids={'sdac14':137858,'jbf14':85633}
labels={k:[n,'Independent '+n+' interpreter / CPython WASI'] for k,n in names.items()}
controls={'sdac14':[('+'*65+'.+.','A\nB\n'),('+'*30+'/+/+++/+.,.','!\n\0\n'),('+'*35+'/+-/++/+.', '%\n')],
 'jbf14':[('~'*191+'\\!','A'),('+/>>!%!', '\x02\x02'),('?~:~\\!','ÿ'),('~#~:\\!', 'þ')]}
bad={'sdac14':'*++','jbf14':'?','urbiscript':'echo("a".replace("b"));'}
def register(reg):
 import orbit26c
 for k,n in names.items():reg(k,'python',['-B','/tools/sun56014a/'+k+'.py'],controls[k],'esolangs.org/wiki/'+n+'?oldid='+str(ids[k]))
 reg('urbiscript','python',['-B','/tools/sun56014a/urbi14.py'],orbit26c.controls+[('echo("XAX".replace("X","9"));','9A9\n')],'urbiforge.github.io/urbi/first-steps.html')
