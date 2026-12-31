import json
def encode(s):
    assert s.endswith('\n')
    return 'new function(show)\nprint(/argument)\nend\nshow('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'nscript':encode}
labels={'nscript':['NScript','variable and function subset / CPython WASI']}
controls=[
('new function("twice")\nprint(/argument)\nprint(/argument)\nend\ntwice("Hi")\n','Hi\nHi\n'),
('new function(copy)\nreturn(/argument)\nprint("after")\nend\ncopy("arg")\nprint(/ret)\n','after\narg\n'),
('new num(value, 7)\nmath(\\(value), /(value) * 6)\nprint(/(value))\n','42\n'),
('new string("hello 123","ok");## inline\nprint(/(hello 123))\n','ok\n')]
def register(reg):
    reg('nscript','python',['-B','/tools/pulse56c/nscript.py'],controls,'esolangs.org/w/index.php?title=NScript&oldid=104346')
