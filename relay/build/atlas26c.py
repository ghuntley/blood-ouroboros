"""qmake console output and escape expansions."""
table={ord(c):'\\'+c for c in '\\"'}
table.update({ord('#'):'$${LITERAL_HASH}',ord('$'):'$${LITERAL_DOLLAR}'})
table.update({ord(c):r'$$escape_expand(\\'+name+')' for c,name in zip('\t\r\n','trn')})
def encode(s):
    assert s.isascii()
    return 'log("'+s.translate(table)+'")\n'
wrap={'qmake':encode}
labels={'qmake':['QMake','Independent qmake list and function evaluator on CPython WASI']}
controls=[
('N = 49\nM = 7\nlog($$num_add($$N, -$$M))\n','42'),
('ITEMS = apple pear\nITEMS += lime\nITEMS -= pear\nlog($$join(ITEMS, "+"))\n','apple+lime'),
('L = A B C\nL *= B D\nlog("$$lower($$first(L)):$$last(L):$$size(L)")\n','a:D:4'),
('A = one two three\nlog($$upper($$member(A,1)))\n','TWO'),
(encode('Cost $3 #1: "A"\n \\Z\tX\r\n'),'Cost $3 #1: "A"\n \\Z\tX\r\n')]
def register(reg):
    reg('qmake','python',['-B','/tools/atlas26c/qmake.py'],controls,'doc.qt.io/qt-6/qmake-language.html')
