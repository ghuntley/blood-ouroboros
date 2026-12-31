from json import dumps
def hexiscript(s):
    assert s.endswith('\n') and s.isascii()
    return 'println '+dumps(s[:-1])+'\n'
wrap={'hexiscript':hexiscript}
labels={'hexiscript':['Hexiscript','Independent Hexiscript statements and expressions / CPython WASI']}
controls=[
('let n 3\nwhile n > 0\nprint n\nlet n n - 1\nendwhile','321'),
('let a "abcdef"\nif len a = 6\nprintln "n=" + len a\nelse\nprint 0\nendif','n=6\n'),
('println 6 * (4 + 3)','42\n'),
(hexiscript('a\\"b\nc\n'),'a\\"b\nc\n')]
def register(reg):
    reg('hexiscript','python',['-B','/tools/pulse04a/main.py'],controls,'github.com/Rion96/hexiscript/tree/7d1858b5d4d38dce424c61e61d7d87e996d4ac47')
