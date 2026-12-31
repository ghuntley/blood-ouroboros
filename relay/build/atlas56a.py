import re
def stbf(s):
    parts=re.findall(r'[ !#-~]+|[^ !#-~]',s)
    lines=[]
    for p in parts:
        if p=='\n':lines.append('nl')
        elif p=='"' or not p.isprintable() or not p.isascii():
            lines.extend('output# '+str(n) for n in p.encode())
        else:lines.append('phrase '+p)
    return '\n'.join(lines)+'\n'
labels={'stbf':['STBF','S-CODE high-level byte-cell interpreter / CPython WASI']}
wrap={'stbf':stbf}
controls=[
('int a\nint b\nset a 6\nset b 7\nmath a * b\noutvardec a\nnl\n','42\n'),
('int z\nint i\nint n\nset i 1\nset n 3\nloop n > z\noutvardec n\nmath n - i\nif n ≠ z loop\n','321'),
('function emit\nlsetvar x 1 c\noutvar c\nendfunc\nint c\nlint x 3\nlset x 1 65\nfunc emit\n','A'),
('int a\nint b\nset a 255\nset b 1\nmath a + b\ndo if a < b\nphrase wrap\nstopdo\n','wrap'),
(stbf('a"b\nπ\n'),'a"b\nπ\n')]
def register(reg):
    reg('stbf','python',['-B','/tools/atlas56a/run.py'],controls,'esolangs.org/w/index.php?title=STBF&oldid=133282')
