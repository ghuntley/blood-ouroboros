import json
def renpy(s):
 return 'label start:\n    call pass_text('+json.dumps(s,ensure_ascii=False)+')\n    $ print(_return, end="")\n    return\nlabel pass_text(value):\n    return value\n'
wrap={'renpy':renpy}
labels={'renpy':["Ren'Py","Original Ren'Py label, call and return subset / CPython WASI"]}
controls=[('label start:\n    call twice(21)\n    $ print(_return)\n    return\nlabel twice(n):\n    return n * 2\n','42\n'),('label start:\n    $ x = 3\n    jump done\n    $ print(999)\nlabel done:\n    $ print(x + 4)\n    return\n','7\n'),('label start:\n    call outer("X")\n    $ print(_return)\n    return\nlabel outer(a):\n    call inner(a)\n    return _return + a\nlabel inner(a):\n    return a + "B"\n','XBX\n'),(renpy('A"q\\n\nB'),'A"q\\n\nB')]
def register(reg):
 reg('renpy','python',['-B','/tools/orbit53b.py'],controls,'github.com/renpy/renpy')
