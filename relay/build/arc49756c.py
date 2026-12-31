def encode(s):
    assert '(' not in s and ')' not in s
    return '('+s+')P'
controls=[('(H)NP','L'),('(L)NNP','L'),('(one)(two)PP','twoone'),('(ok)(P)D','ok'),('H','Hello, World!')]
negative='(x'
labels={'uncomputable':['(Un)computable','Original (Un)computable subset / CPython WASI']}
wrap={'uncomputable':encode}
def register(reg):
    reg('uncomputable','python',['-B','/tools/arc49756c/uncomputable.py'],controls,'esolangs.org/w/index.php?title=%28Un%29computable&oldid=194477')
