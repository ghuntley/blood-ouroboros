def moveit52(s):
 assert s.isascii() and '(' not in s and ')' not in s and len(s)>44
 chunks=[s[:19],s[19:-19],s[-19:]]
 return '⏩'*len(chunks)+''.join('('+p+')' for p in chunks[::-1])
wrap={'moveit52':moveit52}
labels={'moveit52':['MoveIt','Mutable instruction sequence, literal groups and byte relocation / CPython WASI']}
controls=[('⏩⏩(right)(left)','leftright'),('hi→','hih'),('⏩ab','ba'),('(foo)»','foofoo')]
negative='(oops'
def register(reg):reg('moveit52','python',['-B','/tools/ivy50652a/run.py'],controls,'esolangs.org/wiki/MoveIt')
