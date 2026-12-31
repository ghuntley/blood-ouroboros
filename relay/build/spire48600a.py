from json import dumps
def emit(s):
 return 'print('+dumps(s)+')\n'
wrap={'disfunction':emit}
labels={'disfunction':['Disfunction','Disfunction function and loop subset / CPython WASI']}
bad=[b'print(nope())',b'func x = print(arg2)\nx("x")']
def register(reg):
 reg('disfunction','python',['-B','/tools/spire48600a/main.py'],[
 ('func swap = run(print(arg2),print(arg1))\nswap("A","B")','BA'),
 ('func f = print("X")\nfunc g =\nwhile(|f|,|g|):\n f()\n func f =','X'),
 ('func pass = arg1(arg2)\nfunc out = print(arg1)\npass(out,42)','42'),
 (emit('x"y\\z\n'),'x"y\\z\n')],'esolangs.org/wiki/Disfunction')
