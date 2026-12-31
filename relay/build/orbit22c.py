def emit(s):
    assert '\r' not in s
    parts=s.split('"')
    return '"'+parts[0]+'"' + ''.join(' + ""q". + "'+part+'".' for part in parts[1:])+' Print.\n'
wrap={'qdbp':emit}
labels={'qdbp':['qdbp','Independent message/closure evaluator / CPython WASI']}
tests=[
('a: 6\nb: 7\na * b. Print.','42'),
('o: { Greeting["Hello"] Echo[x| x] }\n(o Echo (o Greeting)) + " world". Print.','Hello world'),
('sum: {a b | a + b.}\nsum! 40 b: 2. Print.','42'),
('mul: 7\nf: {x | x * mul.}\nmul: 8\nf! 6. Print.','42'),
(emit('raw\nnew line\\backslash\n'),'raw\nnew line\\backslash\n')]
def register(reg):
    reg('qdbp','python',['-B','/tools/orbit22c/qdbp.py'],tests,'github.com/dghosef/qdbp/tree/cd157d1185bc46bb127fc590b163d1fdcef0545c')
