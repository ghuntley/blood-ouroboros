def rapidbatch(s):
    assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
    return "print '"+s[:-1]+"'\n"
wrap={'rapidbatch':rapidbatch}
labels={'rapidbatch':['RapidBatch','RapidBATCH 6 expression subset / CPython WASI']}
controls=[
("[a] = 'Hello World'\nprint [a]\n",'Hello World\n'),
("[x] = 18\n[y] = 5\nprint [x]~[y], [x]+[y]*3\n",'3\n33\n'),
("[s] = trimvar('   Hello  ')\nprint [s] # ':' # getlen([s]), getlen('甲乙')\n",'Hello:5\n2\n'),
(rapidbatch('x"b\\c\n'),'x"b\\c\n')]
def register(reg):
    reg('rapidbatch','python',['-B','/tools/atlas06d/rb6.py'],controls,'github.com/phorward/rapidbatch/tree/306e0455a3fd607b12b60b0ac80bab20f6db72ea')
