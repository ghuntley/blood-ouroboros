import re,json
def pieces(s,pattern,escape,sep):
    assert s.isascii()
    start=0
    out=[]
    for m in re.finditer(pattern,s):
        if start<m.start():out.append('"'+s[start:m.start()]+'"')
        out.append(escape(m[0]))
        start=m.end()
    if start<len(s):out.append('"'+s[start:]+'"')
    return sep.join(out) or '""'
def bb(s):
    return 'PRINT '+pieces(s,r'["\\\x00-\x1f]',lambda c:'CHR('+str(ord(c))+')',';')+';\n'
def pv(s):
    return 'PRINT '+pieces(s,r'["\x00-\x1f]+',lambda c:'$'+c.encode().hex().upper()+'$','+')+',\n'
def nesl(s):
    return 'print_string('+json.dumps(s)+');\n'
wrap={'nesl':nesl,'providex':pv,'bazzbasic':bb}
labels={'nesl':['NESL','NESL integer sequences, apply-to-each and output / CPython WASI'],'providex':['ProvideX','ProvideX string, CVS and output subset / CPython WASI'],'bazzbasic':['BazzBasic','BazzBasic dynamic arrays, expressions and output / CPython WASI']}
edge='x\n"\t\\$;,+%'
controls={
'nesl':[('print_string(@(sum({x*x : x in [1,2,3,4]})));','30'),('print_string(@(sum({sum(v) : v in [[1,2],[3],[4,5]]})));','15'),('print_string("a" ++ "b" ++ @(sum([9,8])));','ab17'),(nesl(edge),edge)],
'providex':[('LET S$="  fOo  "\nPRINT CVS(S$,7),','FOO'),('PRINT CVS("ABCD",8)+$21$,','abcd!'),('PRINT UCS("a")+LCS("B")+$0A$,','Ab\n'),(pv(edge),edge)],
'bazzbasic':[('DIM names$\nnames$("k")="Q"\nPRINT REPEAT(names$("k"),3);','QQQ'),('LET a$=64\nPRINT CHR(a$+1);CHR(a$+2);','AB'),('DIM a$\na$(2)="ab"\na$("x")=2\nPRINT REPEAT(a$(2),a$("x"));','abab'),(bb(edge),edge)]}
negative={'nesl':'print_string(@(sum([1,"x"])));','providex':'PRINT CVS("UP",1024),','bazzbasic':'PRINT missing$("key");'}
refs={'nesl':'www.cs.cmu.edu/~blelloch/papers/Nesl2.6.pdf','providex':'manual.pvxplus.com/PXPLUS/functions/cvs.htm','bazzbasic':'github.com/EkBass/BazzBasic'}
def register(reg):
    for n in wrap:reg(n,'python',['-B','/tools/comet42a.py',n],controls[n],refs[n])
