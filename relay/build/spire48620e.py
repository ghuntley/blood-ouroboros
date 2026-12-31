import json
def encode(s):
    assert s.endswith('\n') and s.isascii()
    return 'Print '+json.dumps(s[:-1])+'\n'
wrap={'xprofan':encode}
labels={'xprofan':['XProfan','XProfan typed variables and string library subset / CPython WASI']}
controls=[('Var string t = "hello"\nPrint Left$(t,2)+"!"','he!\n'),('var long p = InStr("x","abxc",1)\nPrint Str$(p+2)','5\n'),('var string foo = "abc"\nfoo = Right$(foo,2)\nPrint Len(foo)','2\n'),(encode('a"b\nc\\d\n'),'a"b\nc\\d\n')]
bad='Print Missing'
def register(reg):
    reg('xprofan','python',['-B','/tools/spire48620e.py'],controls,'rosettacode.org/wiki/Category:XProfan')
