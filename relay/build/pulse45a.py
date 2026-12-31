def lines(s):
    assert s.isascii() and s.endswith('\n') and '\r' not in s
    return s[:-1].split('\n')
def pic(s):
    chunks=lines(s)
    assert all(not t.endswith('\\') for t in chunks)
    return '.PS\n'+''.join('print "'+t.replace('"',r'\"')+'"\n' for t in chunks)+'.PE\n'
def erre(s):
    return 'PROGRAM RELAY\nBEGIN\n'+''.join('PRINT("'+t.replace('"','";CHR$(34);"')+'")\n' for t in lines(s))+'END PROGRAM\n'
def ops5(s):
    body=''.join('(WRITE |'+t.replace('|','||')+'| (CRLF))\n' for t in lines(s))
    return '(LITERALIZE START FLAG)\n(STARTUP (MAKE START ^FLAG YES))\n(P SEND (START ^FLAG YES) -->\n'+body+'(HALT))\n'
def earth(t):
    return 'VERSION 0.8\nFROM busybox:1.36\nmain:\n'+t
def earthly(s):
    return earth(''.join("    RUN printf '%s\\n' '"+t.replace("'","'\\''")+"'\n" for t in lines(s)))
wrap={'earthly':earthly,'ops5':ops5,'erre':erre,'pic':pic}
labels={'earthly':['Earthly','Local Earthfile evaluator with in-memory RUN primitives'],'ops5':['OPS5','Local OPS5 production engine'],'erre':['ERRE','Local ERRE counted block and scalar subset'],'pic':['PIC','Local GNU PIC diagnostic output subset']}
def register(reg):
    cases={
    'ops5':('bitsavers.org/pdf/dec/vax/lang/ops5/AA-EZ19C-TE_VAX_OPS5_3.0_Reference_Manual_198905.pdf',[
    ('(LITERALIZE DATA X) (STARTUP (MAKE DATA ^X 42)) (P SHOW (DATA ^X <V>) --> (WRITE <V> (CRLF)))','42\n'),
    ('(LITERALIZE A X) (LITERALIZE B X) (STARTUP (MAKE A ^X |alpha|)) (P MOVE (A ^X <V>) --> (MAKE B ^X <V>)) (P SHOW (B ^X <V>) --> (WRITE <V>))','alpha'),
    (ops5('x|y\n'),'x|y\n')]),
    'erre':('rosettacode.org/wiki/Category:ERRE',[
    ('PROGRAM COUNT\nBEGIN\nFOR I=1 TO 3 DO\nPRINT("*";)\nEND FOR\nPRINT\nEND PROGRAM\n','***\n'),
    ('PROGRAM CHARS\nBEGIN\nA$="abc"\nPRINT(CHR$(ASC(MID$(A$,2,1))+1);A$)\nEND PROGRAM\n','cabc\n'),
    (erre('a"z\n'),'a"z\n')]),
    'pic':('www.gnu.org/software/groff/manual/groff.html',[
    ('.PS\nx = 3\nfor i = 1 to 3 do {\nprint "v=",i*x\n}\n.PE\n','v=3\nv=6\nv=9\n'),
    ('.PS\na=10\nprint (a-4)*7\n.PE\n','42\n'),
    (pic('x"y\n'),'x"y\n')]),
    'earthly':('github.com/earthly/earthly/blob/main/Earthfile',[
    (earth('    BUILD +say --MSG=there\nsay:\n    ARG MSG=default\n    RUN echo Hi "$MSG"\n'),'Hi there\n'),
    (earth('    LET V=one\n    SET V=two\n    RUN echo "$V"\n'),'two\n'),
    (earthly("it's fine\n"),"it's fine\n")])}
    for n,(ref,tests) in cases.items():
        reg(n,'python',['-B','/tools/pulse45a/'+n+'.py'],tests,ref)
