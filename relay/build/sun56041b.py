from collections import Counter
D='__INSERT_TABLE__'
digits='0123456789abcdefX'
class Source(str):pass
def unit(c):return '"(0x%04X),'%ord(c)
def body(s):
 return s.translate({ord(c):unit(c) for c in set(s)})
def table(d,n):return body(d)
def srin(s):
 assert max(map(ord,s))<65536
 t=Source('κ(x) <- +('+D.join(map(body,s.split(D)))+'x)\n\t> κ(0x0)\n');t.orig=s;return t
def funl(p):
 s=p.orig
 keys='ghijklmnopqrstuvwyzGHIJKLMNOPQRSTUVWYZ!@#&?;:'
 keys=list(keys)+['|'+c for c in keys]+['='+c for c in keys]
 order=digits+''.join(c for c,_ in Counter(s.replace(D,'')).most_common() if c not in digits)
 m=dict(zip(order,keys));assert len(m)==len(order)
 vals="'"+D.join(a.translate({ord(c):c if c in digits else k for c,k in m.items()}) for a in s.split(D))+"'"
 def replace(t,k,v):return "call(stdstr.replace "+t+" '"+k+"' '"+v+"')"
 for c in digits:vals=replace(vals,c,m[c])
 for c in reversed(order):vals=replace(vals,m[c],unit(c).replace('"','~'))
 vals="call(stdstr.replace "+vals+" '~' sprintf('%c' 34))"
 return "ns main\nmain = proc()\n import stdio\n import stdstr\n call(stdio.printline sprintf('κ(x) <- +(%sx)\\n\\t> κ(0x0)' "+vals+"))\nend\nendns\n"
wrap={'srin56041':srin}
def install(w):w['funl']=funl
def sample(expr,x):return 'κ(x) <- '+expr+'\n\t> κ('+x+')\n'
controls={'srin56041':[(sample('#(*(x,0x6))','0x7'),'42'),(sample('"(+(x,0x1))','0x40'),'A'),(sample('#(?(x,0xC,0x1))','0x0'),'12')]}
bad={'srin56041':sample('#(missing)','0x0')}
labels={'srin56041':['Srinivasa','Recursive prefix arithmetic / CPython WASI']}
def register(reg):reg('srin56041','python',['-B','/tools/sun56041b/srin.py','srin56041'],controls['srin56041'],'esolangs.org/w/index.php?title=Srinivasa&oldid=170159')
