def say(s):
 n=len(s)
 return f'{n}>{s}{n}.' if n else ''
def emit(s):
 assert s.isascii()
 D='__INSERT_TABLE__'
 if D not in s:return say(s)+'\n'
 a,b=s.split(D)
 c='Z'+say(a)
 return D+c+'999999999<'+str(len(c))+'*999999999.'+say(b)+'\n'
wrap={'quiner':emit}
labels={'quiner':['Quiner','Quiner two-deque machine except runtime input / CPython WASI']}
bad=[b',',b'2,']
def register(reg):
 reg('quiner','python',['-B','/tools/spire48600b/main.py'],[
 ('2>4.','2>4.'),
 ('8<8.8<8.8<8.','8<8.8<8.8<8.'),
 ('2> !+.','A'),
 ('3//foo2>ok2.','ok'),
 (emit('x"y\\z\n'),'x"y\\z\n')],'esolangs.org/wiki/Quiner')
