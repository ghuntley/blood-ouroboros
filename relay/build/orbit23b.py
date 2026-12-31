def encode(s):
    assert '`' not in s and '\r' not in s
    lines=s.split('\n')
    return ''.join('print(`'+v+'`);\n' for v in lines[:-1])+('printn(`'+lines[-1]+'`);\n' if lines[-1] else '')
wrap={'jenl':encode}
labels={'jenl':['Jenl','Independent Jenl directive interpreter / CPython WASI']}
controls=[
 ('def n = 6;\ndef s = 0;\n~repeat n as i\n s += i;\n~quit\nprint(s);\n','15\n'),
 ('def a = 0; def b = 1;\n~repeat 10\ndef t = a; t += b; a = b; b = t;\n~quit\nprintn(a);','55'),
 ('~repeat 2 as i\n~repeat 3 as j\nprintn(i); printn(j);\n~quit\nprint(``);\n~quit\n','000102\n101112\n'),
 ('def s = `v`;\n~repeat 4 as i\ns += i;\n~quit\nprint(s);','v0123\n'),
 (encode('a"b\\n\nxyz'),'a"b\\n\nxyz')]
def register(reg):reg('jenl','python',['-B','/tools/orbit23b/jenl.py'],controls,'github.com/ishidex2/jenl-node/tree/055676b5b62c3a16b97e63019aa1eb73089846a7')
