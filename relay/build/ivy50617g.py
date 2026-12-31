import ivy50617a as base
from ivy50617a import D,alpha,encode
symbols=dict(zip(alpha,'ABCDEFGHIJKLMNOPQ'))
def decimal(n):
    return str(n) if n<10 else ','+decimal(len(str(n)))+str(n)
def literal(t):
    assert '\\' not in t
    return '"'+decimal(len(t))+t
def sadol(s):
    a,b=s.split(D)
    defs=''.join(':'+symbols[c]+literal(encode(c)) for c in alpha)
    return defs+'!'+literal(a)+D+'!'+literal(b)
def table(d):
    return d.translate({ord(c):'!'+symbols[c] for c in alpha})
def nasl(s):
    # Reuse the same binary string factoring, change the emitted dynamic tokens.
    program=base.nasl(s)
    for c in alpha:
        old='find:"'+c+'",replace:raw_string('+','.join(map(str,encode(c).encode()))+'))'
        assert program.count(old)==1
        program=program.replace(old,'find:"'+c+'",replace:"!'+symbols[c]+'")')
    return program
wrap={'sadolivy':sadol,'naslivy':nasl}
labels={'sadolivy':['SADOL','Prefix calls, counted arguments, dynamic string length and symbols / CPython WASI']}
controls=[('!",212Hello world!','Hello world!'),('!:a*67!+a8','4250'),(':A"2xy!A!A!A','xyxyxy'),('!+(*12:a3a4','7'),('!"*23abcdef','abcdef')]
bad=['!"3ab','!Q','!+2']
def register(reg):
    reg('sadolivy','python',['-B','/tools/ivy50617g/main.py'],controls,'esolangs.org/w/index.php?title=SADOL&oldid=32462')
