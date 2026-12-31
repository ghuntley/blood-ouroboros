def encode(s):
    assert '\r' not in s
    return '\noutc 10\n'.join('prtstr '+x if x else '' for x in s.split('\n')).rstrip('\n')+'\n'
wrap={'meownone':encode}
labels={'meownone':['Meow (None1)','Meow arithmetic, function, queue and output VM / CPython WASI']}
def register(reg):
    reg('meownone','python',['-B','/tools/atlas20a/meow.py'],[
      ('add 1 2 n\ndo\nout n\nsub n 1 n\nwhile big n 0\n','321'),
      ('func diff\npoparg a\npoparg b\nsub a b r\naddret r\nendf\naddarg 50\naddarg 8\nrun diff\npopret result\nout result','42'),
      ('equal 2 3\nout 9\nend\nmul 13 5 a\noutc a\n','A'),
      (encode('hello! "wo rld"\n\nnext\n'),'hello! "wo rld"\n\nnext\n')
    ],'esolangs.org/w/index.php?title=Meow_(None1)&oldid=188365')
