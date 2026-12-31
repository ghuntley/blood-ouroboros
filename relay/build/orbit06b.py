def stuplang(s):
    assert r')\\' not in s and '[newline]' not in s and '\r' not in s
    return '//('+s.replace('\n','[newline]')+')\\\\\n'
wrap={'stuplang':stuplang}
labels={'stuplang':['StupLANG','StupLANG scalar and counted loop subset / CPython WASI']}
controls=[
('n = 6\nz = n $ 7\n//(z)\\\\\n','42'),
('n = 3\nx = 0\n/\\n:\n    x = x @ 1\n    //(x)\\\\\n    //(*)\\\\(x)\n','1*2**3***'),
('a = //@5\nb = a // 20\n//(b)([newline])\\\\\n','100\n'),
(stuplang('x1\ny2\nZ'), 'x1\ny2\nZ')]
def register(reg):
    reg('stuplang','python',['-B','/tools/orbit06b/stuplang.py'],controls,'esolangs.org/w/index.php?title=StupLANG&oldid=202316')
