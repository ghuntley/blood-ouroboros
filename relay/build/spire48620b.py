def encode(s):
    assert s.endswith('\n')
    return '0$'+s[:-1]
wrap={'rotten':encode}
labels={'rotten':['Rotten','Rotten rotation and sequence semantics / CPython WASI']}
controls=[('Uryyb','Hello\n'),('1$Zebra!','Afcsb!\n'),('28$abcd','cdef\n'),('1,2,3,5','1, 2, 3, 5\n'),(encode("A\\n\nY\n"),"A\\n\nY\n")]
bad='13$Hello'
not_output='Hello\n'
def register(reg):
    reg('rotten','python',['-B','/tools/spire48620b.py'],controls,'esolangs.org/w/index.php?title=Rotten&oldid=81135')
