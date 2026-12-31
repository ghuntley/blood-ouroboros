import re
def encode(s):
    assert s and '\0' not in s
    parts=[]
    for m in re.finditer(r'[\x20-\x21\x23-\x3b\x3d\x3f-\x5b\x5d-\x7e]+|.',s,re.S):
        v=m.group()
        if ' '<=v[0]<='~' and ord(v[0]) not in (34,60,62,92):parts.append('<'+v+'>')
        else:parts.extend(str(x) for x in v.encode())
    return '(s1v1('+','.join(parts)+')s2v2(<c1p1b1v02>)v02) \n'
wrap={'ozone':encode}
labels={'ozone':['Ozone','Local executable-stack machine / QuickJS WASI']}
tests=[('(s1v1(3,4)*1n1p1n1)','120'),('(s1v1(65)s2v2(<c1u1c1>)e2)','AB'),('(s1v1(<Hello, World!>)s2v2(<c1p1b1v02>)v02)','Hello, World!'),(encode('test >\n'),'test >\n')]
def register(reg):reg('ozone','qjs',['--std','--script','/tools/pulse29d/main.js'],tests,'esolangs.org/w/index.php?title=Ozone&oldid=11175')
