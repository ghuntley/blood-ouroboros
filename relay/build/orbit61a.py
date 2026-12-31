def encode(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not s.startswith(('label ','var '))
 return 'S:\n'+s+'print\nE:\n'
wrap={'borth':encode}
labels={'borth':['Borth','Independent line stack and branch subset / CPython WASI']}
t='1 print "a\\b"\n'
controls=[('S:\nvar score 35\nvar.stk score\n7\nplus\nprint\nE:\n','42\n'),('S:\nvar i 0\nlabel if 0 i z\nbad\nprint\nE:\nlabel.make z 0\nprint\nE:\n','0\n'),('S:\nvar a 2\nvar b 3\nlabel if not var skip a b\nbad\nprint\nlable.make skip\nA\nprint.ll\nB\nprint\nE:\n','AB\n'),(encode(t),t)]
def register(reg):
 reg('borth','python',['-B','/tools/orbit61a/borth.py'],controls,'esolangs.org/w/index.php?title=Borth&oldid=148826')
