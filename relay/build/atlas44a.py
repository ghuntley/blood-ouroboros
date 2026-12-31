def encode(s):
    return '`"' + s.replace('"','",34,`"') + '",\n'

wrap={'falsish':encode}
labels={'falsish':['Falsish','Falsish stack and variable subset / Python WASI']}
controls=[
    ('5 a: 7 8 2( + a; * ) . a; .', '1055'),
    ('2 3 4 ® . . . 42 A: 0( A; 2 * , )','234T'),
    ('`"cba"`®, 65 $ , 1 + ,','abcAB'),
    (encode('Hello "test"\n\\\n'),'Hello "test"\n\\\n')]
def register(reg):
    reg('falsish','python',['-B','/tools/atlas44a/run.py'],controls,'esolangs.org/wiki/Falsish')
