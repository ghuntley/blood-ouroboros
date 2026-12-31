import re
def kerbo(s):
    assert s.endswith('\n') and s.isascii()
    # Keep user data markers intact even in generated source.
    def piece(t):
        if len(t)==1 and (ord(t)<32 or t in '"\\' or ord(t)==127):
            return f'CHAR({ord(t)})'
        return '"'+t+'"'
    parts=[piece(v) for v in re.findall(r'[^"\\\x00-\x1f\x7f]+|.',s[:-1],re.S)]
    # Use a shallow parse tree even for sources with many embedded quotes.
    while len(parts)>1:
        parts=['('+parts[i]+'+'+parts[i+1]+')' for i in range(0,len(parts)-1,2)]+(parts[-1:] if len(parts)%2 else [])
    return 'PRINT '+(parts[0] if parts else '""')+'.\n'
wrap={'kerboscript':kerbo}
labels={'kerboscript':['KerboScript','Independent kOS scalar and flow subset / CPython WASI']}
controls=[
 ('SET x TO 1. LOCK y TO x + 2. PRINT Y. SET X TO 4. PRINT y.','3\n6\n'),
 ('SET n TO 3. UNTIL n = 0 { PRINT n. SET n TO n - 1. }','3\n2\n1\n'),
 ('SET S TO "flight". IF s:LENGTH = 6 { PRINT 6*7. }','42\n'),
 ('PRINT CHAR(34)+"Apples"+CHAR(34).','"Apples"\n'),
 (kerbo('a"b\\c\nX\n'),'a"b\\c\nX\n')]
def register(reg):
    reg('kerboscript','python',['-B','/tools/orbit21a/kerbo.py'],controls,'github.com/KSP-KOS/KOS/tree/8f281a459b6ea0ba917c91bbbc117e68bb948199')
