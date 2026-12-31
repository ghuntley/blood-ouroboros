def encode(s):
 assert '#' not in s
 return 'func main\n pr '+s.replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+'\n return\n'
wrap={'bluebell':encode}
labels={'bluebell':['BlueBell','Independent local cells and branches subset / CPython WASI']}
def program(s):return 'func main\n cells 6\n'+s+'\n return\n'
t='abc\\d\ne\t\n'
controls=[(program('set &0 7\nlabel loop\nadd &1 6\nsub &0 1\nbgr &0 0 loop\nout &1'),'42'),(program('istore &1 65 66 67\nset &0 1\nlabel again\ncout &(&0)\nadd &0 1\nbleq &0 3 again'),'ABC'),(program('set &0 2147483647\nadd &0 1\nout &0'),'-2147483648'),(encode(t),t)]
def register(reg):
 reg('bluebell','python',['-B','/tools/orbit61e/bluebell.py'],controls,'esolangs.org/w/index.php?title=BlueBell&oldid=194926')
