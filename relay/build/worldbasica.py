import re
def applesoft(s):
    assert s.isascii()
    parts=re.split(r'(["\r\n])',s)
    return '10 PRINT '+';'.join('CHR$('+str(ord(x))+')' if i%2 else '"'+x+'"' for i,x in enumerate(parts) if x)+';\n'
wrap={'applesoft':applesoft}
labels={'applesoft':['Applesoft BASIC','Joshua Bell / jsbasic via QuickJS (BASIC dialect)']}
def register(reg):
    reg('applesoft','qjs',['--std','--script','/tools/worldbasica.js'],[
        ('10 FOR I=1 TO 3: PRINT I*2;: NEXT I','246'),
        ('10 DEF FN F(X)=X*7\n20 PRINT FN F(6);','42'),
        (applesoft('a"b\n'),'a"b\n'),
        ('10 DATA 8,3\n20 READ A,B: IF A>B THEN PRINT A-B;','5')
    ],'github.com/inexorabletash/jsbasic/tree/bff32795f65d19527b8d96f60e22734d119262dd')
