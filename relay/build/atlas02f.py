import re
def tekst(s):
    assert s.isascii() and s.endswith('\n')
    t=s[:-1].translate(str.maketrans({"'":"\\'","\\":"\\\\","\n":"\\n","\t":"\\t","\r":"\\r"}))
    if any(not re.fullmatch("[a-zA-Z_][a-zA-Z_0-9]*",m[1]) for m in re.finditer(r"{([^}]*)}",s)):return "print('"+t+"')\n"
    return "print('"+re.sub(r"{(?=[a-zA-Z_][a-zA-Z_0-9]*})", "{' + '", t)+"')\n"
wrap={'tekst':tekst}
labels={'tekst':['Tekst','Tekst functions, expressions and interpolation subset / CPython WASI']}
controls=[
    ('fn square(x):\n    return x * x\nn = square(7)\nprint("n={n}")\n','n=49\n'),
    ('fn greet(name, suffix = "!"):\n    return "Hi {name}" + suffix\nprint(greet("Alice"))\nprint(greet("Bob", "."))\n','Hi Alice!\nHi Bob.\n'),
    (tekst('a"b\\c\t\'foo\'\n{name}\n'),'a"b\\c\t\'foo\'\n{name}\n')]
def register(reg):
    reg('tekst','python',['-B','/tools/atlas02f/tekst.py'],controls,'github.com/ayaandh/tekst')
