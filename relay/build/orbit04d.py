def encode(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '::=' not in s
    assert s[:-1].rstrip()==s[:-1] and '@_first_@' not in s
    return '@_first_@::='+s[0]+'\n;;=@_first_@'+s[1:]
wrap={'twoee':encode}
labels={'twoee':['Twoee','Deterministic string rewriting and output subset / CPython WASI']}
controls=[
    ('a::=Hello\nb::= World\n;;=ab','Hello World\n'),
    ('a::=b~~~stage 1\nb::=c~~~stage 2\n;;=aa','stage 1\nstage 1\nstage 2\nstage 2\ncc\n'),
    ('ab::=x\na::=y\n;;=aab','yx\n'),
    ('a::=b\na::=x\ncomment\n;;=aba','xbx\n'),
    (encode('say "Hello"\n'),'say "Hello"\n')]
def register(reg):
    reg('twoee','python',['-B','/tools/orbit04d/interpreter.py'],controls,'github.com/MHCooke/twoee/tree/4f77c83a6cd8ecf3b94083f45cecd926b62a450c')
