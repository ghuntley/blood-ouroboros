import sun56035a as n
import json
pre='A+++B++++C++++++'
post='A---,\n'
def unit(i):return n.num(i).translate(str.maketrans({'3':'A,','4':'B,','6':'C,'}))
def source(v):
 s=v.raw
 a=n.Program(pre+n.D.join(p.translate({ord(c):unit(ord(c)) for c in set(p)}) for p in s.split(n.D))+post)
 a.raw=s;a.fn=unit
 return a
def dynamic(d):return n.encode(d,unit)
def incoming(v):
 body,rules=n.pack(v,'YZ')
 rules.extend([('Y',pre),('Z',post[:-1])])
 q=json.dumps
 x='jagah('*len(rules)+q('Y'+body+'Z')+''.join(','+q(a)+','+q(b)+')' for a,b in rules)
 return 'ka ho bhaiya\nbol ho '+x+';\nchalat bani bhaiya\n'
hosts={'bhojpuri':incoming,'numsun35':lambda s:n.stage(s,n.num,'','0')}
wrap={'mins58056':source}
labels={'mins58056':['Minscode','Three counters, conditional and until blocks / C WASI']}
tests={'mins58056':[('A, B+, C++,','012'),('++-{B+A-}B,','2'),('-(+++),!(+),','33'),('+'*42+', | answer','42')]}
bad={'mins58056':'(-}'}
def register(reg):
 reg('mins58056','sky58056a',[],tests['mins58056'],'esolangs.org/w/index.php?title=Minscode&oldid=200622')
