D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def delta(n):return '+'*n+'-'*(-n)
start=delta(52)+'$'+delta(99)+'$'
def emit(c):
 n=ord(c)
 alt=n>76
 d=n-(99 if alt else 52)
 op='$' if alt else ''
 return op+delta(d)+'\n'+delta(-d)+op
def table(s):return s.translate({ord(c):emit(c) for c in set(s)})
def make(s):
 assert s.isascii() and not s.endswith(D)
 y=Program(start+D.join(table(t) for t in s[:-1].split(D))+emit(s[-1]).split('\n')[0]+'\n')
 y.raw=s
 return y
def talon(y):
 import sun56017a,json
 body,pairs=sun56017a.compress(y.raw[:-1],emit)
 q=lambda t:repr(t).replace(chr(92)+'n',"' + chr(10) + '")
 x=q(body);prefix=''
 for i,(a,b) in enumerate(pairs):
  if i and i%20==0:
   prefix+='this x'+str(i)+'='+x+';'
   x='x'+str(i)
  x='replace('+x+','+q(a)+','+q(b)+')'
 return prefix+'print('+q(start)+' + '+x+' + '+q(emit(y.raw[-1]).split('\n')[0])+')\n'
labels={'dollarpm28':['$+-?','Two-register machine, label jumps and Unicode / C WASI']}
bad={'dollarpm28':'z'}
wrap={'dollarpm28':make}
def register(reg):
 reg('dollarpm28','sky58028c',[],[('$+++++++++A?b$++++++++$-aB$','H'),('$++++++++++A?b$+++++$-aB$++','4'),('++?+\n-\n','\x02\x01'),('+'*65+'$'+'+'*66+'\n$','BA')],'esolangs.org/w/index.php?title=$%2B-%3F&oldid=134208')
