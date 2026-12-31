import json
def encode(s):
    assert s.endswith('\n')
    return 'print('+json.dumps(s[:-1])+')\n'
wrap={'xscript':encode}
labels={'xscript':['X-script','typed bindings, parallel assignment and lambda subset / CPython WASI']}
controls=[('var int x = parseInt("2a", base = 16)\nprint(x)\n','42\n'),
          ('x = 6\ny = 9\nx, y = y, x\nprint(x*10+y)\n','96\n'),
          ('var f = lambda a, b: (a + b)\nprint(f(3,4))\n','7\n'),
          ('var int code = 65\nprint(char(code))\n','A\n')]
def register(reg):
    reg('xscript','python',['-B','/tools/orbit00d/xscript.py'],controls,'esolangs.org/w/index.php?title=X-script&oldid=151131')
