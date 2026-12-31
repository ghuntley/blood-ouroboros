def encode(s):
    assert s.isascii() and s.endswith('\n')
    return 'let text = "'+s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t'})+'"; print(text);'
wrap={'dongiovanni':encode}
labels={'dongiovanni':['Don Giovanni','Local recursive function, control flow and expression subset / CPython WASI']}
controls=[
    ('fn fact(n) { if n <= 1 { return 1; } else { return n * fact(n-1); } } print(fact(6));','720\n'),
    ('let x = [8, 9, 10]; let i = 0; while i < len(x) { print(x[i]*2); i=i+1; }','16\n18\n20\n'),
    ('fn eq(a,b) {return a == b;} print(eq(2*3,4+2));','true\n'),
    (encode('a"b\\c\n\t\n'),'a"b\\c\n\t\n')]
def register(reg):
    reg('dongiovanni','python',['-B','/tools/atlas04c/giovanni.py'],controls,'esolangs.org/wiki/Don_Giovanni')
