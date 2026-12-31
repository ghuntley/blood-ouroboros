def emit(s):
    assert '\n' not in s and '\r' not in s and s.isascii()
    return 'init:'+s+'\nCGT(GA,GC):::|CGT(GA,GC):::|CGGA:::'
labels={'cellbrain':['Cellbrain','Acyclic row evaluator / CPython WASI']}
wrap={'cellbrain':emit}
tests=[
('init:d#e#\nCGT(GA,GA):::','AB'),
('init:11Y22Z\nCGA(T(GA,GA),GA,GA):::','YZ'),
('init:BA\nCGT(GA,GC):::|CGGA:::','\0\0'),
('init:10d!\nCGA(T(GA,GA),T(GA,GA),T(GA,GA)):::','C')]
def register(reg):
    reg('cellbrain','python',['-B','/tools/ivy50615b.py'],tests,'esolangs.org/w/index.php?title=Cellbrain&oldid=89907')
