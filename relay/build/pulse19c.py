import json
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return 'print '+json.dumps(s[:-1])+';\n'
wrap={'glish19':encode}
labels={'glish19':['Glish','Array expressions and indexing interpreter / CPython WASI']}
controls=[
 ('a := 1:6; b := a * 2; print sum(b);','42\n'),
 ('x := [4,6,8]; print x[2], length(x);','6 3\n'),
 ('x := 5:1; print sum(x[[2,4]]);','6\n'),
 (encode('Hi "there"\\example\n'),'Hi "there"\\example\n')]
reject='x := [1,2]; print x[0];'
def register(reg):reg('glish19','python',['-B','/tools/pulse19c/glish.py'],controls,'casa.nrao.edu/aips2_docs/reference/HowTos/node11.html')
