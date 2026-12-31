import json
def crush(s):
    assert s.endswith('\n')
    return 'echo --raw '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'crush':crush}
labels={'crush':['crush','Independent Crush command and expression subset / CPython WASI']}
controls=[('$i := 0\nwhile {lt $i 3} {\n echo $i\n $i = ($i + 1)\n}\n','0\n1\n2\n'),('$x := 6\necho ($x * 7)\n','42\n'),('echo "a\\nb"\necho --raw "a\\nb"\n','a\\nb\na\nb\n'),('echo hello world\n','hello world\n')]
def register(reg):
    reg('crush','python',['-B','/tools/atlas21a/crush.py'],controls,'github.com/liljencrantz/crush/tree/33763be769ec97f22acdacff160508b227a6de2c')
