"""XCAS print forms using strings and lists of ASCII character codes."""
import re
def encode(s):
    assert s.isascii() and s.endswith('\n')
    def part(m):
        t=m.group()
        return 'char(['+','.join(str(ord(c)) for c in t)+'])' if t[0] in '"\\' or ord(t[0])<32 else '"'+t+'"'
    return ''.join('print('+('+'.join(part(m) for m in re.finditer(r'["\\\x00-\x1f]+|[^"\\\x00-\x1f]+',row)) or '""')+');\n' for row in s[:-1].split('\n'))
wrap={'xcas':encode}
labels={'xcas':['XCAS','Independent XCAS polynomial and list evaluator on CPython WASI']}
controls=[
('p:=(x+1)^4; print(subst(diff(p,x),x=2));','108\n'),
('v:=[3,7,5]; print(sum(v)*v[0]-3);','42\n'),
('print(char([65,66])+char(asc("cd")));','ABcd\n'),
('print(gcd(48,18)^2+6);','42\n'),
(encode('C"\\test\na+b\n'),'C"\\test\na+b\n')]
def register(reg):
    reg('xcas','python',['-B','/tools/atlas26b/xcas.py'],controls,'www-fourier.univ-grenoble-alpes.fr/~parisse/giac/cascmd_en.pdf')
