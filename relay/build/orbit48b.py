def encode(s):
    assert s.isascii()
    escape={i:'" + char('+str(i)+') + "' for i in range(32)}
    escape[34]='""'
    return 'message = "'+s.translate(escape)+'"\nprint message, ""\n'
wrap={'miniscriptstrout':encode}
labels={'miniscriptstrout':['MiniScript','Joe Strout MiniScript string expression subset / CPython WASI']}
def register(reg):
    reg('miniscriptstrout','python',['-B','/tools/orbit48b/main.py'],[
        ('s = "Hello"\nprint s.upper, "!"\nprint s.len','HELLO!5\n'),
        ('a = "word"\nprint a[1] + a[0], ""','ow'),
        ('n = "A".code\nprint char(n + 1).lower','b\n')],
        'miniscript.org/files/MiniScript-Manual.pdf')
