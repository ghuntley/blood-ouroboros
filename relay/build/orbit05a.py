import json
def program(body):
    return 'def main() { '+body+' }\n'
def encode(s):
    assert s.isascii()
    return program('System.puts('+json.dumps(s)+');')
wrap={'virgil':encode}
labels={'virgil':['Virgil','Virgil III locals and induction loops / CPython WASI']}
controls=[
 (program('var x = 1; for (i < 5) { x = x * (i+1); } System.puti(x);'),'120'),
 (program('def n = 3; for (i < n) { for (j < i) { System.puti(j); } System.puts("-"); }'),'-0-01-'),
 (program('var x = 2147483647; x = x+1; System.puti(x);'),'-2147483648'),
 (encode('a "\\$x \t\n'),'a "\\$x \t\n')]
def register(reg):
    reg('virgil','python',['-B','/tools/orbit05a/virgil.py'],controls,'github.com/titzer/virgil/tree/master/doc/tutorial')
