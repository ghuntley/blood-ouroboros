def oxon(s):
    assert s.endswith('\n') and '\r' not in s
    lines=s[:-1].split('\n')
    assert not any(line.isdecimal() for line in lines)
    return ''.join('P*%d*\n'%(len(lines)+2+j) for j in range(len(lines)))+'E\n'+s
wrap={'oxon':oxon}
labels={'oxon':['Oxon','Independent Oxon source-memory interpreter / CPython WASI']}
def register(reg):
    reg('oxon','python',['-B','/tools/comet03b/oxon.py'],[
        ('W(65)(6)\nP*6*\nWA*6*(1)(6)\nF*6*(68)(5)\nE\n[value]','A\n'),
        ('W(65)(7)\nP*7*\nWA*7*(1)(7)\nF*7*(68)(6)\nF(1)(1)(2)\nE\n[value]','A\nB\nC\n'),
        ('W"E"(3)\nPA"he""llo"\nP"ignored"','hello\n'),
        ('PS(A(60)(8))(1)','C\n'),
        (oxon('x"y\n\nZ\n'),'x"y\n\nZ\n')],'esolangs.org/w/index.php?title=Oxon&oldid=123350')
