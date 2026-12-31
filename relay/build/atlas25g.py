def emit(s):
    assert '"' not in s and '{N}' not in s and '\r' not in s
    return 'PRINT "'+s.replace('\n','{N}')+'"\n'
wrap={'bal':emit}
labels={'bal':['BAL','Basic Assembled Language subset / CPython WASI']}
def register(reg):
    reg('bal','python',['-B','/tools/atlas25g/run.py'],[
        ('SET i TO "0"\nIF i="0" THEN DO:PRINT 0 > END\nPRINT 1','0'),
        ('SET x TO 1\nWHILE x=1:PRINT "ok" > SET x TO 0\nPRINT x','ok0'),
        ('SET x TO "yes"\nIF x="no" THEN DO:PRINT "bad"\nPRINT x','yes'),
        ('NOTE ignore\nPRINT "hello{N}"\nPRINT 42','hello\n42'),
        (emit("hi\\\n\t'"),"hi\\\n\t'")],'esolangs.org/wiki/BAL')
