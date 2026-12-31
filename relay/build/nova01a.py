import json
def datafun(s):
    assert s.isascii() and s.endswith('\n')
    return 'val payload = '+json.dumps(s[:-1])+'\nval output = puts payload\n'
wrap={'datafun':datafun}
labels={'datafun':['datafun','Independent datafun v0 value and set subset / CPython WASI']}
controls=[
('val s = {1,2,2,3} val answer = print (size s)\n','3\n'),
('val x = 4 - 8 val y = print (x + 6 * 7)\n','42\n'),
('val x = "test" val result = puts ((substr x 1 3) ++ "!")\n','es!\n'),
('val s = {1,2,3} val t = {n - 2 | n in s} val out = print (size t)\n','2\n'),
(datafun('abra"cadabra\\foo\nabc\n'),'abra"cadabra\\foo\nabc\n')]
def register(reg):
    reg('datafun','python',['-B','/tools/nova01a.py'],controls,'github.com/rntz/datafun/tree/4effe54102134ecc9100293f017733f7dc283418/v0')
