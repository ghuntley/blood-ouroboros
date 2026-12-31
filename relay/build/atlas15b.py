import json
def amethyst(s):
    return 'print('+json.dumps(s,ensure_ascii=False)+', end="")\n'
wrap={'amethyst':amethyst}
labels={'amethyst':['Amethyst','PSTF Amethyst control-flow subset / CPython WASI']}
def register(reg):
    reg('amethyst','python',['-B','/tools/atlas15b/main.py'],[
        ('print(2)\nINIT\n print(1)\n\\INIT\nOK\n print(3)\n\\OK','1\n2\n3\n'),
        ('_arr = [38,42]\nunless 0\n print(_arr[-1])\nelse\n print(0)\nend','42\n'),
        ('n=0\nuntil n==3\n print(chr(65+n),end="")\n n=n+1\nend','ABC'),
        (amethyst('say "hi"\\x\n'), 'say "hi"\\x\n')
    ],'esolangs.org/w/index.php?title=Amethyst&oldid=154378')
