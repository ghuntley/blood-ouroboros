def salad(s):
    assert s.endswith('\n')
    return 'text = '+ascii(s[:-1]).replace('=',r'\x3d')+'\nshow me potato salad text!\n'
labels={'potatosalad':['Potato salad','potAto sAlAd independent interpreter / CPython WASI']}
wrap={'potatosalad':salad}
def register(reg):
    reg('potatosalad','python',['-B','/tools/nova03a/salad.py'],[
    ('x=6\ny=x*(10-3)\nshow me potato salad y!','42\n'),
    ('x="abc" + "def"\ny=x+1-2\nshow me potato salad y!','bcd\n'),
    ('shut up for a sec. Ok x=5\nx=12/3\nshow me potato salad x!','4.0\n'),
    ('a="abc"\na=a-4\nshow me potato salad a!','\n'),
    (salad('a=b!"\\\nZ\n'),'a=b!"\\\nZ\n')],'esolangs.org/w/index.php?title=Potato_salad&oldid=205452')
