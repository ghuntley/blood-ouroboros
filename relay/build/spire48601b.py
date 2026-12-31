def emit(s):
    assert s.isascii() and '\t' not in s
    return '\t'+s+'\t\n'
wrap={'unicoding':emit}
labels={'unicoding':['Unicoding','Independent prefix values and output subset / CPython WASI']}
controls=[('j24Ve','42'),('j:Yej;Ye','31'),('j%VVe','100'),(' x\tABC\tjYe','ABC2'),(emit('abc\nxyz'),'abc\nxyz')]
def register(reg):reg('unicoding','python',['-B','/tools/spire48601b.py'],controls,'esolangs.org/w/index.php?oldid=191875')
