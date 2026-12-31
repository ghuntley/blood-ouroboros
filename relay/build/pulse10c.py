import json
def encode(s):
    assert s.endswith('\n') and s.isascii()
    return 'print('+json.dumps(s[:-1]).replace(chr(39),r"\u0027")+')\n'
wrap={'multiline':encode}
labels={'multiline':['Multiline','Independent cursor, loop and stack interpreter / CPython WASI']}
negative='cursor(-70)\nprintcount()'
def register(reg):
    reg('multiline','python',['-B','/tools/pulse10c/main.py'],[
        ('count(65)\npushstack()\ncount(1)\npushstack()\nreadstack()','AB\n'),
        ('count(2)\n[Loop] 1\nprint("x")\ncount(-1)\n[Loop] 1','x\nx\n'),
        ('count(70)\ncursor(1)\ncount(65)\nprintcount()\ncursor(-1)\nprintcount()','A\nF\n'),
        (encode('say "hello"\n'),'say "hello"\n')
    ],'github.com/zenenbee/Multiline/tree/13038d12efbcaaa90b920fb380c7cccda37f2136')
