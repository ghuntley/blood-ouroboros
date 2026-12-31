def texter(s):
    assert s.endswith('\n') and '\r' not in s
    escape={ord(ch):'\\'+ch for ch in '!*/^=-<>()\\'}
    lines=s[:-1].split('\n')
    assert all(lines)
    return ''.join((line[:2][::-1].translate(escape)+'^'+line[2:].translate(escape) if len(line)>2 else '!!'+line.translate(escape))+'\n' for line in lines)
wrap={'texter':texter}
labels={'texter':['Texter','Independent expression interpreter / CPython WASI']}
tests=[('olleH^, World\\!\n','Hello, World!\n'),('ot*(to-ot)*to\not*to-ot*to\n(ot*to)-(ot*to)\n','ottoto\notto\n_\n'),('!(banana/na)\n(a=b)>ok\n(a=a)<yes\n','ab\nok\nyes\n')]
invalid=['(a*b','a*','foo\\']
def register(reg):
 reg('texter','python',['-B','/tools/nova27a/texter.py'],tests,'esolangs.org/w/index.php?title=Texter&oldid=181136')
