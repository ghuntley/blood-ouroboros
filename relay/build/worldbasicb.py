import re
def oberon(s):
    assert s.isascii()
    pieces=re.split(r'(["\r\n])',s)
    tokens=['0%XX'%ord(x) if i%2 else '"'+x+'"' for i,x in enumerate(pieces) if x]
    return 'MODULE Relay; IMPORT JS; BEGIN '+';'.join('JS.write('+x+')' for x in tokens)+' END Relay.\n'
wrap={'oberon':oberon}
labels={'oberon':['Oberon','Vladislav Folts / oberonjs (Oberon-07) via QuickJS']}
def register(reg):
    reg('oberon','qjs',['--std','--script','/tools/worldbasicb.js'],[
        ('MODULE Test; IMPORT JS; VAR i: INTEGER; BEGIN FOR i:=1 TO 3 DO JS.write(i*2) END END Test.','246'),
        ('MODULE Test; IMPORT JS; PROCEDURE F(x: INTEGER): INTEGER; RETURN x*7 END F; BEGIN JS.write(F(6)) END Test.','42'),
        (oberon('a"b\nc\\d\n'),'a"b\nc\\d\n')
    ],'github.com/vladfolts/oberonjs/tree/1efcbb1c4c0c83998bfac1b70650d70f2b571455')
