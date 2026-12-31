def ramdascript(s):
    assert s.endswith('\n')
    text=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\r','\\r')
    return "(console.log '"+text+"')\n"
labels={'ramdascript':['RamdaScript','yosbelms/ramdascript / QuickJS']}
wrap={'ramdascript':ramdascript}
def register(reg):
    reg('ramdascript','qjs',['--std','--script','/tools/orbit17b/run.js'],[
        ('(console.log (multiply 6 7))','42\n'),
        ('(def triple (multiply 3))\n(console.log (triple 5))','15\n'),
        ("(def names ['alice' 'bob'])\n(console.log (join ',' (map toUpper names)))",'ALICE,BOB\n'),
        (ramdascript("a'b\\c\nx\n"),"a'b\\c\nx\n")
    ],'github.com/yosbelms/ramdascript/tree/ba8034a8ddc1b9a67f77ed356d27a1f1624d45eb')
