from pulse08a import frame
def emit(s):
    assert s and not set(' \t\n()').intersection(s)
    return frame(s,'rule first (!P (a b)) -> a (!P ('+s+' stop))')
labels={'etl17':['Etl','Outside-in binary expression rewrite interpreter / CPython WASI']}
wrap={'etl17':emit}
controls=[('rule swap (!S (a b)) -> (b a)\n(!S ((!S (a b)) c))','(c (b a))'),('rule I (!I y) -> y (!I (!I green))','green'),('rule self (!D x) -> (x x) (!D !A)','(!A !A)'),('rule first (!K (a b)) -> a (!K ((!K (one two)) three))','one'),(emit('123.456.'),'123.456.')]
bad=['(a b','(a b c)','rule X (!X a) -> b (!X c)']
def register(reg):
    reg('etl17','python',['-B','/tools/spire48617e/etl.py'],controls,'esolangs.org/w/index.php?title=Etl&oldid=107992')
