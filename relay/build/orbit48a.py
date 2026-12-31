def block(body):
    return 'begin\n'+body+'\nend.\n'
def encode(s):
    assert s.isascii()
    escaped=s.translate(str.maketrans({"'":"''",**{chr(i):"' + #"+str(i)+" + '" for i in range(32)}}))
    return block("var fragment: string := '"+escaped+"';\nWrite(fragment);")
wrap={'pascalabcnet':encode}
labels={'pascalabcnet':['PascalABC.NET','PascalABC.NET inline variables and string operators / CPython WASI']}
def register(reg):
    reg('pascalabcnet','python',['-B','/tools/orbit48a/main.py'],[
        (block("var s := 'abc';\nPrintln(s * 3);"),'abcabcabc\n'),
        (block("var x := 'John';\nWrite(x.ToUpper);\nWrite(x[2]);"),'JOHNo'),
        (block("var y := 'Moon';\ny := y + 'light';\nWrite(y.Length);"),'9')],
        'pascalabc.net/examples/strings/')
