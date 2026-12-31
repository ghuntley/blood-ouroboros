import re
def encode(t):
    assert t.isascii() and '\x00' not in t
    parts=re.findall(r'[A-Za-z0-9_]+|[^A-Za-z0-9_]',t)
    return '[printf (" %s) (" '+' '.join(item if item.isalnum() or '_' in item else '(# '+str(ord(item))+')' for item in parts)+')]\n'
wrap={'l2':encode}
labels={'l2':['l2','Independent l2 functional subset with string and number macros / CPython WASI']}
controls=[
 ('(let (n #6) [printf (" %i) [* n #7]])','42'),
 ('[putchar [(function sub (a b) [- a b]) #70 #5]]','A'),
 ('(do [putchar (if #0 #65 #66)] [putchar (char C)])','BC'),
 ('(let (sq (function square (x) [* x x])) [putchar [+ [sq #8] #1]])','A'),
 ('[printf (" hi (# 10) there)]','hi\nthere'),
 (encode('a.b!\n []"\\hi'),'a.b!\n []"\\hi')]
def register(reg):reg('l2','python',['-B','/tools/nova16a/l2.py'],controls,'github.com/murisi/L2/tree/8c576a498b0466e975a3d55a7aa36efdf5df8929')
