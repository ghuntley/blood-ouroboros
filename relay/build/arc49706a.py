D='__INSERT_TABLE__'
def char(c):
 if c.isalnum() and c!='v':return c
 n=ord(c)
 return sumcode(n)
def sumcode(n):
 parts=[]
 if n>=65:
  v=min(n,90);parts.append(chr(v));n-=v
 parts+=['9']*(n//9)+[str(n%9)]
 return '*'+str(len(parts))+''.join('*'+x for x in parts)+'*0++'
def emit(s):
 assert s.isascii()
 return D.join(''.join(map(char,part)) for part in s.split(D))+'*2$|v'
wrap={'interlude':emit}
labels={'interlude':['Interlude','Deterministic single-row queue and act interpreter / QuickJS']}
def register(reg):
 reg('interlude','qjs',['--std','--script','/tools/arc49706a.js'],[
 ('*0*A+*2$|v','A'),('*2*A*1*0++*2$|v','B'),('*3$|no|yes','yes'),('A*2$|B*3$|C','ABC'),('*1?:X*:Y*2$|v','XY')
 ],'esolangs.org/wiki/Interlude')
bad=[b'hello',b'*9$|v',b':|v']
