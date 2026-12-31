def tofunction(s):
    assert s.endswith('\n') and '@put@' not in s
    esc={'\\':r'\\',"'":r"\'",'\n':r'\n',';':r'\x3b'}
    body=s[:-1].translate(str.maketrans(esc)).replace('//',r'\x2f\x2f')
    return "define '@put@' => '\\n'; input '"+body+"@put@';\n"
wrap={'tofunction':tofunction}
labels={'tofunction':['ToFunction','Ordered string rewriting / CPython WASI']}
def register(reg):
    reg('tofunction','python',['-B','/tools/orbit16c/tofunction.py'],[
        ('define "En" => "E"; input "Ennn";','E'),
        ('define "x" => "xx"; limit "xxxx"; input "x";','xxxx'),
        ('define "b" => "a"; define "a" => "c"; input "babb";','cccc'),
        (tofunction("println test;\\x27\n"),"println test;\\x27\n")
    ],'esolangs.org/w/index.php?title=ToFunction&oldid=179951')
