import json
D='__INSERT_TABLE__'
def talk(s):return 'O is '+s+', x in O say!x for nothing.\n'
def svm(s):
 assert '\n' not in s
 return 'DD $'+s+',=FFFFFFFF\nEP'
def catcode(s):
 assert not set(s)&set(':/$.' )
 return s.translate({i:chr(i)+'.' for i in range(128)})
def cat(s):return D.join(map(catcode,s.split(D)))
class Generated(str):pass
def addprog(t,op=''):
 return 'A:H t (-1); B:H (-1); '+op+'inc A; inc B; clr:dec t go; Z Z clr; go:Z Z A; . inc:1 dec:-1 Z:0 dot:46 t:0 H:'+json.dumps(t+'\0').replace(';',r'\u003b')
def add(s):
 if D not in s:return addprog(s)
 t=D.join(v[::2] for v in s.split(D))
 assert cat(t)==s
 return addprog(t,'dot (-1); ')
def fcode(s):return s.translate({i:'{'+str(i)+'}.' for i in range(128)})
def func(s):
 assert s.isascii()
 t=Generated(D.join(map(fcode,s.split(D))))
 t.raw=s
 return t
def tag(r,q,s):return 'rules = '+json.dumps(r)+'\ninitial_queue = '+json.dumps(q)+'\ninput = '+json.dumps(s)+'\n'
def astro(s):
 if not hasattr(s,'raw'):return tag({},''.join('!'+c for c in s),'')
 q='?I';chars=sorted(set(s.raw+'0123456789abcdefX'))
 spare=iter(chr(n) for n in range(1,128) if chr(n) not in chars and chr(n) not in '!?')
 subst={c:next(spare) if c in '!?' else c for c in chars}
 end=next(spare)
 rules={subst[c]:''.join('!'+v for v in fcode(c))+q for c in chars}
 rules[end]=''
 return tag(rules,q,s.raw.translate(str.maketrans(subst))+end)
def dyn(d,k):return fcode(d) if k=='funcinton01' else catcode(d)
wrap=dict(talk01=talk,svm01=svm,addleq01=add,catat01=cat,astro01=astro,funcinton01=func)
labels={k:[n,v] for k,n,v in zip(wrap,['Talk','SVM','Addleq','C@','Astroscript','Funcinton'],['Imperative list iteration / CPython WASI','Virtual machine with arithmetic and display / CPython WASI','Self-modifying OISC assembler / QuickJS','Character stack / CPython WASI','Deletion-two I/O tag system / CPython WASI','Integer-function stack / QuickJS'])}
def register(reg):
 tests=[
 [(talk('Hello, world!'),'Hello, world!'),('n is 1, if n just say!Z for 3.','ZZZ'),('x is cat, i in x say!i for 2.','ca')],
 [(svm('AB'),'AB'),('M* =00000006,=00000007,!00\nDI !00\nEP','42'),('M+ =00000001,=00000003,^\nDI ^\nEP','4')],
 [(addprog('AZ'),'AZ'),('i x; x (-1); z z (-1); . i:1 x:65 z:0','B'),('i x out; i z; out:z (-1); n n (-1); . i:-1 x:1 z:65 n:0','A')],
 [('a:..','aa'),('ab/..','ab'),('ab$.','a')],
 [(tag({'A':'!aBv','B':'!b'},'Ax',''),'ab'),(tag({'X':'!z'},'?I','X'),'z'),(tag({'A':'!y'},'Ax!x',''),'xy')],
 [('{60}5+.','A'),('{66}0@..','BB'),('{65}{46}^','A')]]
 for k,rev,suf,t in zip(wrap,[62253,94829,47264,103170,161186,108707],['talk','svm','add','cat','astro','func'],tests):
  js=suf in ('add','func')
  reg(k,'qjs' if js else 'python',(['--std','--script'] if js else ['-B'])+['/tools/ivy50601a_'+suf+('.js' if js else '.py')],t,'esolangs.org/w/index.php?oldid='+str(rev))
