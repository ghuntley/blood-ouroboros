import teamesozw
def skiylia_no_lf(s):
    return teamesozw.skiylia(s).removesuffix('\n')
def thisthat(s):
    assert '\n' not in s
    return 'x='+s+'\nx=\\o\n'
wrap={'thisthat':thisthat,'skiylia':skiylia_no_lf}
labels={'thisthat':['~This=That','Named block interpreter / CPython WASI']}
def register(reg):
    reg('thisthat','python',['-B','/tools/orbit16a/thisthat.py'],[
        ('a=3\nx=a>0:\na=\\o\na=a-1\nx=&','321'),
        ('a=6\nb=7\nc=a*b\nif=~c<40?\nc=\\o\nif=&','42'),
        ('f=n\np=o\ns=f + p\ns=\\o','no'),
        (thisthat('Hello, world!'),'Hello, world!')
    ],'esolangs.org/w/index.php?title=~This%3DThat&oldid=97024')
