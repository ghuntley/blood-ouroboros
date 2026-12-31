def emit(s):
    assert s.endswith('\n') and s.startswith('process.') and s.count('\n')==1
    return '0:'+s[:-1].replace('$','$$')+'\nP:0\nT:\nS:\n'
wrap={'ewaduzitdo':emit}
labels={'ewaduzitdo':['EWaduzitdo','Ouroboros EWaduzitdo VAcc subset / CPython WASI']}
controls=[('0:5\n0*:8\nI:0\nI:0\nM0:42\nYP:0\nNT:miss\nS:\nT:no','42'),('1:price $$\n2:USD\n1+:$2\nP:1\nT:10\n','price $USD10\n'),('3:9\nD:3\n3-:2\nM3:4\nNT:ok\n','ok\n')]
def register(reg):
    reg('ewaduzitdo','python',['-B','/tools/nova44a/main.py'],controls,'github.com/JP20221069/EWaduzitdo-PY/tree/b3e3b09ae9a5bf7a869c35e60607c9edad072757')
